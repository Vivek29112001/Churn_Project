"""Synthetic, temporary fixture ONLY; never used as project data or evidence."""
import sys, tempfile, logging
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import numpy as np
import pandas as pd
from src import analysis as a
logging.basicConfig(level=logging.INFO)
rng=np.random.default_rng(79); n=240; tenure=rng.integers(1,73,n); charges=rng.uniform(20,120,n)
df=pd.DataFrame({'customerID':[f'TEST-{i}' for i in range(n)],'tenure':tenure,'MonthlyCharges':charges,'TotalCharges':(tenure*charges).astype(object),'SeniorCitizen':rng.integers(0,2,n),'Contract':rng.choice(['Month-to-month','One year','Two year'],n),'Churn':rng.choice(['Yes','No'],n),'InternetService':rng.choice(['DSL','Fiber optic','No'],n)})
df.loc[0,'TotalCharges']=' '
with tempfile.TemporaryDirectory() as d:
    out=Path(d); raw=out/'fixture.csv'; df.to_csv(raw,index=False)
    ing=a.ingest(raw,out); clean=a.preprocess(ing,out); result=a.eda(clean,out); model=a.feature_importance(clean,out)
    assert len(clean)==n and clean.isna().sum().sum()==0
    assert pd.read_csv(out/'missing_values.csv').set_index('Unnamed: 0').loc['TotalCharges','before']==1
    norm=pd.read_csv(out/'normalized.csv'); assert norm[a.NUM].min().min()>=0 and norm[a.NUM].max().max()<=1.000001
    assert len(list(out.glob('*.png')))==8 and 0<=result['churn_rate']<=1
    assert abs(sum(pd.read_csv(out/'feature_importance.csv').importance)-1)<1e-8
print('PASS: ingestion, preprocessing, normalization, EDA, encoding, 8 charts, feature importance (synthetic fixture only).')
