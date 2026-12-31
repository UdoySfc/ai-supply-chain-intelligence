"""Run the complete benchmark from the repository root."""
import argparse
import json
import pandas as pd
from pathlib import Path
from .core import generate_panel, evaluate
from .dashboard import write_dashboard

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--seed", type=int, default=42)
    p.add_argument("--shortage", type=float, default=4)
    p.add_argument("--surplus", type=float, default=1)
    p.add_argument("--data-dir", type=Path, default=Path("data"))
    p.add_argument("--output-dir", type=Path, default=Path("outputs"))
    args = p.parse_args()
    args.data_dir.mkdir(parents=True,exist_ok=True)
    args.output_dir.mkdir(parents=True,exist_ok=True)
    panel=generate_panel(args.seed)
    panel.to_csv(args.data_dir/"synthetic_supply_chain.csv",index=False)
    test, metrics, info=evaluate(panel,args.shortage,args.surplus,args.seed)
    test.to_csv(args.output_dir/"test_predictions.csv",index=False,float_format="%.8f")
    metrics.to_csv(args.output_dir/"metrics.csv",index=False,float_format="%.8f")
    (args.output_dir/"run_metadata.json").write_text(json.dumps(info,indent=2)+"\n")
    pd.DataFrame(info["feature_importance"]).to_csv(args.output_dir/"feature_importance.csv",index=False,float_format="%.8f")
    write_dashboard(test,info,args.output_dir/"dashboard.html")
    print(metrics[metrics.group=="all"].to_string(index=False))
    print("Dashboard:",args.output_dir/"dashboard.html")

if __name__=="__main__":
    main()
