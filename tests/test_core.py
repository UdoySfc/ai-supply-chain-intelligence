import tempfile
import unittest
import json
from pathlib import Path
import numpy as np
import pandas as pd
from supplychain.core import generate_panel,features,cost,evaluate,POLICIES,FEATURES
from supplychain.dashboard import write_dashboard

class BenchmarkTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.panel=generate_panel()
        cls.pred,cls.metrics,cls.meta=evaluate(cls.panel)
    def test_dataset_determinism(self):
        pd.testing.assert_frame_equal(self.panel,generate_panel())
        self.assertEqual(len(self.panel),7488)
        self.assertFalse(self.panel.duplicated(["store","sku","week"]).any())
        self.assertFalse(self.panel.isna().any().any())
    def test_lag_is_past_only(self):
        a=features(self.panel)
        changed=self.panel.copy()
        changed.loc[(changed.store==0)&(changed.sku==0)&(changed.week==140),"demand"]+=10000
        b=features(changed)
        match=(a.store==0)&(a.sku==0)&(a.week<=140)
        pd.testing.assert_frame_equal(a.loc[match,FEATURES],b.loc[match,FEATURES])
        self.assertNotEqual(a.loc[(a.store==0)&(a.sku==0)&(a.week==141),"lag1"].iloc[0],
                            b.loc[(b.store==0)&(b.sku==0)&(b.week==141),"lag1"].iloc[0])
    def test_cost(self):
        np.testing.assert_array_equal(cost([10,10,10],[8,13,10]),[8,3,0])
    def test_chronological_split(self):
        self.assertEqual(self.meta["train_rows"],2496)
        self.assertEqual(self.meta["validation_rows"],1248)
        self.assertEqual(self.meta["test_rows"],1248)
        self.assertEqual(self.pred.week.min(),130)
        self.assertEqual(self.pred.week.max(),155)
    def test_predictions_and_metrics(self):
        self.assertTrue((self.pred[POLICIES]>=0).all().all())
        self.assertTrue(self.pred.risk_probability.between(0,1).all())
        self.assertEqual(len(self.metrics),15)
        self.assertTrue(self.metrics.coverage.between(0,1).all())
        self.assertTrue(np.isfinite(self.metrics.select_dtypes("number")).all().all())
        q=self.metrics[(self.metrics.group=="all")&(self.metrics.policy=="quantile_ml")].iloc[0]
        self.assertAlmostEqual(q.mean_cost,float(cost(self.pred.demand,self.pred.quantile_ml).mean()))
    def test_stress_scenario(self):
        self.assertEqual(self.pred[self.pred.stress==1].store.unique().tolist(),[0,1])
        self.assertEqual(len(self.pred[self.pred.stress==1]),416)
    def test_custom_cost_validation(self):
        with self.assertRaises(ValueError):
            evaluate(self.panel,shortage=0)
    def test_dashboard_embeds_data(self):
        with tempfile.TemporaryDirectory() as d:
            path=Path(d)/"dashboard.html"
            write_dashboard(self.pred,self.meta,path)
            html=path.read_text()
            self.assertNotIn("__PAYLOAD__",html)
            payload=html.split('<script id="payload" type="application/json">')[1].split("</script>")[0]
            self.assertEqual(len(json.loads(payload)["rows"]),1248)
            self.assertIn("Reset filters",html)

if __name__=="__main__":
    unittest.main()
