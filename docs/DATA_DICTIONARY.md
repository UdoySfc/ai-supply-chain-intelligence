# Data dictionary

File: data/synthetic_supply_chain.csv. One row per store, product and week. No personal information. All amounts and events are simulated.

| Column | Type / unit | Meaning | Available before target week? |
|---|---|---|---|
| store | integer 0–5 | Store ID | Yes |
| sku | integer 0–7 | Product ID | Yes |
| supplier | integer 0–3 | Supplier assigned by SKU modulo 4 | Yes |
| week | integer 0–155 | Sequential week from start | Yes |
| date | ISO date | Week starting Monday | Yes |
| promo | binary | Scheduled promotion | Assumed yes |
| price | synthetic currency per unit | Planned selling price | Assumed yes |
| demand | nonnegative integer units | Realized demand | No |
| lead_days | positive integer days | Realized lead time | No |
| disruption | binary | Realized disruption event | No |
| stress | binary | Simulation shift annotation | No; evaluation only |

Prediction output adds lagged demand (lag1, lag4, lag52), rolling means (mean4, mean13), prior lead/disruption, sine/cosine week features, five policy quantities, and risk_probability. Metrics include group (all, normal, stress), policy, sample size, MAE, RMSE, mean_cost, coverage, average shortage/surplus units. All CSVs are UTF-8 with headers.
