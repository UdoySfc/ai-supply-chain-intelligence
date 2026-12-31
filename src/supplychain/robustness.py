"""Replicate synthetic experiments across five independent seeds."""
import argparse
from pathlib import Path
import pandas as pd
from .core import generate_panel,evaluate

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--seeds",type=int,nargs="+",default=[42,43,44,45,46])
    p.add_argument("--output-dir",type=Path,default=Path("outputs"))
    a=p.parse_args()
    frames=[]
    for seed in a.seeds:
        _,m,_=evaluate(generate_panel(seed),seed=seed)
        frames.append(m.assign(seed=seed))
    out=pd.concat(frames,ignore_index=True)
    a.output_dir.mkdir(parents=True,exist_ok=True)
    out.to_csv(a.output_dir/"robustness_runs.csv",index=False,float_format="%.8f")
    summary=out.groupby(["group","policy"])[["MAE","mean_cost","coverage"]].agg(["mean","std"])
    summary.columns=["_".join(c) for c in summary.columns]
    summary.reset_index().to_csv(a.output_dir/"robustness_summary.csv",index=False,float_format="%.8f")
    print(summary.loc["all"].round(3).to_string())

if __name__=="__main__":
    main()
