"""Read actual built-in Prefect REST API responses and save evidence, not secrets."""
import json
from pathlib import Path
from urllib.parse import urlparse
import requests
from prefect.settings import PREFECT_API_URL, PREFECT_API_KEY
ROOT=Path(__file__).resolve().parent
OUT=ROOT/'outputs'/'api_evidence'
FLOW='group79-churn-pipeline'; DEPLOY='group79-churn-deployment'

def main():
    base=str(PREFECT_API_URL.value() or '').rstrip('/')
    if not base: raise SystemExit('No Prefect API URL configured. Run prefect cloud login or configure lab server.')
    key=PREFECT_API_KEY.value()
    headers={'Accept':'application/json'}
    if key:
        if urlparse(base).scheme!='https': raise SystemExit('Refusing to send an API key over non-HTTPS; unset the key for local server.')
        headers['Authorization']='Bearer '+str(key)
    OUT.mkdir(parents=True,exist_ok=True)
    def call(label,method,path,body=None):
        r=requests.request(method,base+path,headers=headers,json=body,timeout=30)
        try: payload=r.json()
        except ValueError: payload=r.text
        evidence={'method':method,'url':base+path,'request_body':body,'status_code':r.status_code,'response':payload}
        (OUT/f'{label}.json').write_text(json.dumps(evidence,indent=2),encoding='utf-8')
        print(f'{label}: {method} {path} -> HTTP {r.status_code}')
        r.raise_for_status(); return payload
    flow=call('01_flow','GET',f'/flows/name/{FLOW}')
    dep=call('02_deployment','GET',f'/deployments/name/{FLOW}/{DEPLOY}')
    runs=call('03_flow_runs','POST','/flow_runs/filter',{'flow_runs':{'deployment_id':{'any_':[dep['id']]},'state':{'type':{'any_':['COMPLETED']}}},'sort':'EXPECTED_START_TIME_DESC','limit':10})
    if not runs: raise SystemExit('No completed deployment runs. Keep pipeline.py serve active and wait for scheduled completion, then rerun.')
    run=call('04_flow_run','GET','/flow_runs/'+runs[0]['id'])
    tasks=call('05_task_runs','POST','/task_runs/filter',{'task_runs':{'flow_run_id':{'any_':[run['id']]}},'limit':50})
    if not tasks: raise SystemExit('No tasks returned; inspect run in dashboard.')
    call('06_task_run','GET','/task_runs/'+tasks[0]['id'])
    call('07_logs','POST','/logs/filter',{'logs':{'flow_run_id':{'any_':[run['id']]}},'limit':200,'sort':'TIMESTAMP_ASC'})
    ids={'base_url':base,'flow_id':flow['id'],'deployment_id':dep['id'],'flow_run_id':run['id'],'task_run_id':tasks[0]['id']}
    (OUT/'postman_ids.json').write_text(json.dumps(ids,indent=2),encoding='utf-8')
    print('API evidence and Postman IDs:',OUT)
if __name__=='__main__': main()
