from pathlib import Path
import shutil, sys, tempfile
import pandas as pd
import requests
ROOT=Path(__file__).resolve().parent
DEST=ROOT/'data'/'telco_churn.csv'
URL='https://raw.githubusercontent.com/IBM/telco-customer-churn-on-icp4d/master/data/Telco-Customer-Churn.csv'

def validate(path):
    df=pd.read_csv(path)
    required={'customerID','Churn','TotalCharges','MonthlyCharges','tenure','Contract','SeniorCitizen'}
    if len(df)!=7043 or len(df.columns)!=21 or not required.issubset(df.columns):
        raise ValueError(f'Expected IBM dataset: 7043 rows, 21 columns; received {df.shape}')
    return df.shape

def main():
    DEST.parent.mkdir(exist_ok=True)
    if DEST.exists(): print('Dataset already present:',validate(DEST)); return
    if len(sys.argv)>1:
        path=Path(sys.argv[1]); print('Validated:',validate(path)); shutil.copyfile(path,DEST)
    else:
        try:
            r=requests.get(URL,timeout=45); r.raise_for_status()
            with tempfile.NamedTemporaryFile(dir=DEST.parent,delete=False) as f: f.write(r.content); tmp=Path(f.name)
            try: print('Validated:',validate(tmp)); tmp.replace(DEST)
            finally: tmp.unlink(missing_ok=True)
        except Exception as exc:
            raise SystemExit(f'Download failed: {exc}\nDownload the Kaggle CSV and run: python download_data.py "path/to/WA_Fn-UseC_-Telco-Customer-Churn.csv"')
    print('Saved:',DEST)
if __name__=='__main__': main()
