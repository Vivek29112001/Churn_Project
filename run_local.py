"""Standalone analytics preview; does not satisfy the cloud scheduling requirement."""
import logging, argparse
from pathlib import Path
from src import analysis as a
logging.basicConfig(level=logging.INFO,format='%(levelname)s %(message)s')
p=argparse.ArgumentParser(); p.add_argument('--data',type=Path,default=a.DATA); p.add_argument('--out',type=Path,default=a.ROOT/'outputs'/'local_preview'); args=p.parse_args(); args.out.mkdir(parents=True,exist_ok=True)
df=a.ingest(args.data,args.out); clean=a.preprocess(df,args.out); a.eda(clean,args.out); a.feature_importance(clean,args.out); print('Results:',args.out)
