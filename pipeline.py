"""Group 79 Prefect entry point. Run from project root."""
import argparse, json, time
from datetime import datetime, timezone
from pathlib import Path
from uuid import uuid4
from prefect import flow, task, get_run_logger
from prefect.cache_policies import NO_CACHE
from prefect.artifacts import create_markdown_artifact
from src import analysis as a
FLOW='group79-churn-pipeline'
DEPLOYMENT='group79-churn-deployment'

@task(name='ingest-data',cache_policy=NO_CACHE)
def ingest(path,out): return a.ingest(path,out,get_run_logger())
@task(name='preprocess-data',cache_policy=NO_CACHE)
def preprocess(df,out): return a.preprocess(df,out,get_run_logger())
@task(name='exploratory-data-analysis',cache_policy=NO_CACHE)
def eda(df,out): return a.eda(df,out,get_run_logger())
@task(name='feature-importance',cache_policy=NO_CACHE)
def importance(df,out): return a.feature_importance(df,out,get_run_logger())
@task(name='publish-results',cache_policy=NO_CACHE)
def publish(out,summary,model,elapsed):
    log=get_run_logger(); out=Path(out)
    text=f"# Group 79 – Churn analysis\n\n- Churn rate: {summary['churn_rate']:.2%}\n- Contract Cramér's V: {summary['cramers_v']}\n- Top features: {', '.join(model['top_features'])}\n- Analysis duration: {elapsed:.1f} seconds\n- Output directory on lab machine: `{out.name}`\n\nSee task logs and saved local charts."
    create_markdown_artifact(key='group79-churn-summary',markdown=text,description='Summary of actual pipeline results')
    a.write_json(out/'run_summary.json',{'eda':summary,'model':model,'analysis_seconds':elapsed})
    (a.ROOT/'outputs'/'latest_run.txt').write_text(str(out.relative_to(a.ROOT)),encoding='utf-8')
    log.info('Published artifact and saved results in %s; analysis time %.1fs',out,elapsed)

@flow(name=FLOW,log_prints=True)
def churn_pipeline(dataset_path:str=str(a.DATA)):
    log=get_run_logger(); start=time.monotonic(); out=a.ROOT/'outputs'/('run_'+datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S')+'_'+uuid4().hex[:8]); out.mkdir(parents=True)
    path=Path(dataset_path).expanduser().resolve()
    if not path.is_file(): raise FileNotFoundError('Run python download_data.py first: '+str(path))
    log.info('Group 79 pipeline started; output=%s',out)
    raw=ingest(str(path),str(out)); clean=preprocess(raw,str(out)); summary=eda(clean,str(out)); model=importance(clean,str(out)); publish(str(out),summary,model,time.monotonic()-start)
    log.info('Pipeline completed in %.1f seconds',time.monotonic()-start)

if __name__=='__main__':
    p=argparse.ArgumentParser(); p.add_argument('mode',choices=['once','serve']); args=p.parse_args()
    if args.mode=='once': churn_pipeline()
    else: churn_pipeline.serve(name=DEPLOYMENT,interval=120,tags=['group79','churn'],description='Group 79 automated churn analysis every 120 seconds',limit=1)
