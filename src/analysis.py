"""Pure data science tasks; no cloud dependency for local verification."""
from pathlib import Path
import json, logging
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import seaborn as sns
from scipy.stats import chi2_contingency
from sklearn.preprocessing import MinMaxScaler
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, balanced_accuracy_score

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / 'data' / 'telco_churn.csv'
NUM = ['tenure', 'MonthlyCharges', 'TotalCharges', 'SeniorCitizen']
REQUIRED = {'customerID', 'Churn', 'Contract', *NUM}

def logger(log):
    return log or logging.getLogger('group79')

def write_json(path, obj):
    Path(path).write_text(json.dumps(obj, indent=2, default=str, allow_nan=False), encoding='utf-8')

def ingest(path, out, log=None):
    log = logger(log); out = Path(out)
    df = pd.read_csv(path)
    missing = REQUIRED - set(df.columns)
    if missing: raise ValueError(f'Missing required columns: {sorted(missing)}')
    if not df['Churn'].isin(['Yes','No']).all(): raise ValueError('Churn must contain Yes/No only')
    if df['Churn'].nunique() != 2: raise ValueError('Both churn classes are needed')
    df.head(10).to_csv(out/'raw_preview.csv', index=False)
    write_json(out/'ingestion.json', {'rows':len(df),'columns':len(df.columns),'column_names':list(df.columns),'source_file':str(path)})
    log.info('Ingested %s rows and %s columns from %s', *df.shape, path)
    return df

def preprocess(df, out, log=None):
    log = logger(log); out=Path(out); df=df.copy()
    df.dtypes.astype(str).rename('dtype').to_csv(out/'dtypes_before.csv')
    df.describe(include='all').to_csv(out/'summary_before.csv')
    for col in NUM: df[col] = pd.to_numeric(df[col], errors='coerce')
    before=df.isna().sum(); dup=int(df.duplicated().sum())
    df=df.drop_duplicates().copy(); medians={}
    for col in NUM:
        if df[col].isna().all(): raise ValueError(f'No usable numeric values for {col}')
        median=float(df[col].median()); medians[col]=median
        df[col]=df[col].fillna(median)
    for col in df.select_dtypes(exclude='number').columns:
        if col not in ['customerID','Churn']: df[col]=df[col].fillna('Unknown')
    if df['customerID'].isna().any() or df['customerID'].duplicated().any(): raise ValueError('Customer ID missing or nonunique after exact deduplication')
    after=df.isna().sum(); pd.DataFrame({'before':before,'after':after}).to_csv(out/'missing_values.csv')
    df.dtypes.astype(str).rename('dtype').to_csv(out/'dtypes_after.csv')
    df.describe(include='all').to_csv(out/'summary_after.csv')
    df.to_csv(out/'cleaned.csv',index=False)
    normalized=df.copy(); normalized[NUM]=MinMaxScaler().fit_transform(df[NUM])
    normalized.to_csv(out/'normalized.csv',index=False)
    write_json(out/'preprocessing.json',{'duplicates_removed':dup,'numeric_imputation_medians':medians,'missing_before':int(before.sum()),'missing_after':int(after.sum()),'rows_after':len(df)})
    log.info('Preprocessing: duplicates=%d; missing before=%d after=%d; medians=%s; MinMax scaling completed',dup,before.sum(),after.sum(),medians)
    return df

def saveplot(out, filename, draw, log):
    fig, ax=plt.subplots(figsize=(8,5)); draw(ax); fig.tight_layout(); fig.savefig(Path(out)/filename,dpi=130); plt.close(fig); log.info('Saved %s',filename)

def eda(df, out, log=None):
    log=logger(log); out=Path(out); df=df.copy(); sns.set_theme(style='whitegrid')
    df['ChurnFlag']=df['Churn'].map({'Yes':1,'No':0})
    corr=df[NUM+['ChurnFlag']].corr(); corr.to_csv(out/'pearson_correlation.csv')
    cross=pd.crosstab(df['Contract'],df['Churn']); cross.to_csv(out/'contract_churn_counts.csv')
    chi,p,_,_=chi2_contingency(cross); n=cross.to_numpy().sum(); den=min(cross.shape)-1
    v=float(np.sqrt(chi/(n*den))) if den else None
    df['TenureBand']=pd.cut(df.tenure,[-np.inf,12,24,48,np.inf],labels=['0-12','13-24','25-48','49+'])
    band=df.groupby('TenureBand',observed=False)['ChurnFlag'].agg(['count','mean']); band.to_csv(out/'tenure_bins.csv')
    rates=df.groupby('Contract')['ChurnFlag'].mean(); rates.to_csv(out/'contract_churn_rates.csv')
    encoded=pd.get_dummies(df.drop(columns=['customerID','Churn']),dtype=int); encoded.to_csv(out/'encoded.csv',index=False)
    def plot1(ax): df.Churn.value_counts().reindex(['No','Yes']).plot.bar(ax=ax); ax.set_title('Customer churn distribution')
    def plot2(ax): ax.hist(df.MonthlyCharges,bins=25); ax.set_xlabel('Monthly charges'); ax.set_title('Monthly charges distribution')
    def plot3(ax): ax.hist(df.tenure,bins=24); ax.set_xlabel('Tenure (months)'); ax.set_title('Customer tenure distribution')
    def plot4(ax): sns.heatmap(corr,annot=True,fmt='.2f',vmin=-1,vmax=1,cmap='vlag',ax=ax); ax.set_title('Pearson correlation')
    def plot5(ax): rates.sort_values().plot.bar(ax=ax); ax.set_ylabel('Churn proportion'); ax.set_ylim(0,1); ax.set_title('Churn rate by contract')
    def plot6(ax): ax.boxplot([df.loc[df.Churn==c,'MonthlyCharges'] for c in ['No','Yes']]); ax.set_xticks([1,2],['No','Yes']); ax.set_ylabel('Monthly charges'); ax.set_title('Monthly charges by churn')
    def plot7(ax):
        for c in ['No','Yes']:
            subset=df[df.Churn==c]; ax.scatter(subset.tenure,subset.TotalCharges,alpha=.4,s=15,label=c)
        ax.legend(); ax.set_xlabel('Tenure (months)'); ax.set_ylabel('Total charges'); ax.set_title('Tenure vs total charges')
    for i,fn in enumerate([plot1,plot2,plot3,plot4,plot5,plot6,plot7],1): saveplot(out,f'{i:02d}_eda.png',fn,log)
    summary={'churn_rate':float(df.ChurnFlag.mean()),'contract_churn_rates':rates.to_dict(),'chi_square':float(chi),'p_value':float(p),'cramers_v':v,'tenure_totalcharges_pearson':float(corr.loc['tenure','TotalCharges']) if pd.notna(corr.loc['tenure','TotalCharges']) else None,'encoded_columns':len(encoded.columns)}
    write_json(out/'eda_summary.json',summary); log.info('EDA: churn rate %.2f%%; contract association Cramer V=%s; encoded columns=%d; tenure bins saved',100*summary['churn_rate'],v,len(encoded.columns)); return summary

def feature_importance(df, out, log=None):
    log=logger(log); out=Path(out)
    X=df.drop(columns=['customerID','Churn']); y=df.Churn.map({'Yes':1,'No':0})
    Xtr,Xte,ytr,yte=train_test_split(X,y,test_size=.25,random_state=79,stratify=y)
    # One-hot schema learned from training rows only; unseen test categories ignored.
    Xtr=pd.get_dummies(Xtr,dtype=int); Xte=pd.get_dummies(Xte,dtype=int).reindex(columns=Xtr.columns,fill_value=0)
    model=RandomForestClassifier(n_estimators=80,random_state=79,n_jobs=2,class_weight='balanced_subsample')
    model.fit(Xtr,ytr); pred=model.predict(Xte)
    imp=pd.Series(model.feature_importances_,index=Xtr.columns,name='importance').sort_values(ascending=False); imp.to_csv(out/'feature_importance.csv')
    def plot(ax): imp.head(15).sort_values().plot.barh(ax=ax); ax.set_title('Random Forest feature importance'); ax.set_xlabel('Impurity-based importance')
    saveplot(out,'08_feature_importance.png',plot,log)
    summary={'accuracy':float(accuracy_score(yte,pred)),'balanced_accuracy':float(balanced_accuracy_score(yte,pred)),'top_features':imp.head(10).to_dict(),'note':'Exploratory model: numeric imputation performed before split; not a production or unbiased evaluation. Importance is associative, not causal.'}
    write_json(out/'model_summary.json',summary); log.info('Random Forest top features=%s; illustrative balanced accuracy=%.3f',list(imp.head(5).index),summary['balanced_accuracy']); return summary
