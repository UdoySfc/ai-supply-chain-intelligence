"""Deterministic synthetic panel, leakage-safe rolling features and decision benchmark."""
from __future__ import annotations
import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score, brier_score_loss
from sklearn.inspection import permutation_importance

SEED = 42
TRAIN_END, VALID_END = 104, 130
FEATURES = ["store", "sku", "week_sin", "week_cos", "promo", "price",
            "lag1", "lag4", "lag52", "mean4", "mean13", "lead_lag",
            "disruption_lag"]
POLICIES = ["seasonal", "moving_average", "mean_ml", "buffered_ml", "quantile_ml"]
RISK_FEATURES = ["store", "supplier", "sku", "lead_lag", "disruption_lag", "week_sin", "week_cos"]

def generate_panel(seed=SEED, stores=6, skus=8, weeks=156):
    """Data is synthetic; stress starts in weeks 130+ for stores 0 and 1."""
    rng = np.random.default_rng(seed)
    rows = []
    for store in range(stores):
        for sku in range(skus):
            base = rng.uniform(35, 110)
            price0 = rng.uniform(8, 35)
            lead = rng.uniform(2, 8)
            supplier = sku % 4
            for week in range(weeks):
                promo = int(rng.random() < .17)
                price = round(price0 * (1-.15*promo), 2)
                stress = int(week >= VALID_END and store < 2)
                seasonal = 1 + .2*np.sin(2*np.pi*week/52 + sku*.3)
                disruption = int(rng.random() < .035 + .035*supplier + .18*stress)
                lead_time = max(1, round(lead + rng.normal(0,1.0) + 4*disruption))
                demand = max(0, round(base*seasonal*(1+.0015*week)*(1+.25*promo)
                                      *(1+.32*stress) + rng.normal(0,base*.09)))
                rows.append((store, sku, supplier, week, promo, price, demand,
                             lead_time, disruption, stress))
    df = pd.DataFrame(rows, columns=["store","sku","supplier","week","promo","price",
                      "demand","lead_days","disruption","stress"])
    df["date"] = pd.Timestamp("2023-01-02") + pd.to_timedelta(df.week*7, unit="D")
    return df

def features(panel):
    df = panel.sort_values(["store","sku","week"]).copy()
    g = df.groupby(["store","sku"], sort=False)
    for lag in (1,4,52):
        df[f"lag{lag}"] = g.demand.shift(lag)
    for window in (4,13):
        df[f"mean{window}"] = g.demand.transform(lambda x: x.shift(1).rolling(window).mean())
    df["lead_lag"] = g.lead_days.shift(1)
    df["disruption_lag"] = g.disruption.shift(1)
    df["week_sin"] = np.sin(2*np.pi*df.week/52)
    df["week_cos"] = np.cos(2*np.pi*df.week/52)
    return df.dropna(subset=FEATURES).reset_index(drop=True)

def cost(actual, order, shortage=4., surplus=1.):
    return shortage*np.maximum(np.asarray(actual)-np.asarray(order),0) + surplus*np.maximum(np.asarray(order)-np.asarray(actual),0)

def evaluate(panel, shortage=4., surplus=1., seed=SEED):
    if shortage <= 0 or surplus <= 0:
        raise ValueError("Costs must be positive")
    df = features(panel)
    train = df[df.week < TRAIN_END]
    val = df[(df.week >= TRAIN_END)&(df.week < VALID_END)]
    test = df[df.week >= VALID_END].copy()
    if min(len(train),len(val),len(test)) == 0:
        raise ValueError("Panel must cover all chronological splits")
    q = shortage/(shortage+surplus)
    args = dict(max_iter=160, learning_rate=.07, max_leaf_nodes=24,
                l2_regularization=1., random_state=seed)
    mean = HistGradientBoostingRegressor(**args).fit(train[FEATURES],train.demand)
    quant = HistGradientBoostingRegressor(loss="quantile",quantile=q,**args).fit(train[FEATURES],train.demand)
    buffer = max(0.,float(np.quantile(val.demand-mean.predict(val[FEATURES]),q)))
    test["seasonal"] = test.lag52
    test["moving_average"] = test.mean4
    test["mean_ml"] = mean.predict(test[FEATURES])
    test["buffered_ml"] = test.mean_ml + buffer
    test["quantile_ml"] = quant.predict(test[FEATURES])
    test[POLICIES] = test[POLICIES].clip(lower=0)
    risk = LogisticRegression(max_iter=500,random_state=seed).fit(train[RISK_FEATURES],train.disruption)
    test["risk_probability"] = risk.predict_proba(test[RISK_FEATURES])[:,1]
    metrics = []
    for group, sub in [("all",test),("normal",test[test.stress==0]),("stress",test[test.stress==1])]:
        for policy in POLICIES:
            pred=sub[policy].to_numpy(); y=sub.demand.to_numpy()
            metrics.append(dict(group=group,policy=policy,n=len(sub),
                                MAE=float(np.mean(abs(y-pred))),RMSE=float(np.sqrt(np.mean((y-pred)**2))),
                                mean_cost=float(np.mean(cost(y,pred,shortage,surplus))),
                                coverage=float(np.mean(y<=pred)),
                                shortage_units=float(np.mean(np.maximum(y-pred,0))),
                                surplus_units=float(np.mean(np.maximum(pred-y,0)))))
    risk_metrics = dict(roc_auc=float(roc_auc_score(test.disruption,test.risk_probability)),
                        brier=float(brier_score_loss(test.disruption,test.risk_probability)),
                        event_rate=float(test.disruption.mean()),
                        baseline_brier=float(brier_score_loss(test.disruption,np.full(len(test),train.disruption.mean()))))
    importance = permutation_importance(mean, val[FEATURES], val.demand, scoring="neg_mean_absolute_error",
                                        n_repeats=5, random_state=seed, n_jobs=1)
    feature_importance = sorted([dict(feature=f,mae_increase=float(m),std=float(s)) for f,m,s in
                                 zip(FEATURES,importance.importances_mean,importance.importances_std)],
                                key=lambda row:row["mae_increase"],reverse=True)
    return test, pd.DataFrame(metrics), dict(feature_importance=feature_importance,seed=seed,train_rows=len(train),validation_rows=len(val),
        test_rows=len(test),train_end=TRAIN_END,validation_end=VALID_END,quantile=q,buffer=buffer,
        shortage_cost=shortage,surplus_cost=surplus,risk=risk_metrics)
