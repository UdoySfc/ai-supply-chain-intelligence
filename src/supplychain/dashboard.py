"""Export a self-contained, offline interactive research dashboard."""
import json
from pathlib import Path
from .core import POLICIES

def write_dashboard(test, info, path):
    cols=["week","store","sku","supplier","demand","stress","lead_days","disruption","risk_probability"]+POLICIES
    payload=json.dumps({"rows":test[cols].round(6).to_dict("records"),"meta":info},separators=(",",":"))
    template=Path(__file__).with_name("dashboard.html").read_text()
    Path(path).write_text(template.replace("__PAYLOAD__",payload))
