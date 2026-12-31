# Research methodology

## Question
Does minimizing forecast error lead to the lowest inventory decision cost? How do prediction and order policies behave under an unannounced demand regime shift?

## Data and design
All observations are algorithmically generated. Each store/product has base demand, price, seasonality, promotion, lead time and supplier assignment. Demand has a gradual trend and independent noise. Weeks 130 onward add a 32% demand multiplier and an 18 percentage-point disruption-probability increase for stores 0 and 1. Lead time depends on simulated disruptions. The two shock components are correlated by design; this is not a causal analysis. No customer, business or proprietary data is included.

The experiment assumes weekly actual demand, lead time and disruption events become available after each period. Price and promotion for the target week are assumed known before ordering. The 52-week lag removes the first 52 weeks as warm-up. Chronological training is weeks 52–103 (2,496 rows), validation 104–129 (1,248), and test 130–155 (1,248). Models and the validation buffer are frozen before the test period; past observed test-week outcomes are allowed as inputs for subsequent forecasts. This is rolling one-step forecasting, not a 26-week forecast at the start of the test period. The stress flag, current demand, current lead time and current disruption are excluded from predictors.

## Policy definitions
1. Seasonal naive: same SKU/store demand 52 weeks ago.
2. Moving average: mean demand of the previous 4 observed weeks.
3. Mean ML: histogram gradient boosting with squared error.
4. Buffered ML: mean model plus the nonnegative validation residual quantile (q).
5. Quantile ML: gradient boosting trained directly on pinball loss at q.

For positive shortage and surplus costs (Cs, Co), q = Cs / (Cs + Co). Each nonnegative continuous recommendation is treated as a standalone one-period order quantity. Loss = Cs × max(actual − order, 0) + Co × max(order − actual, 0). Default costs are 4:1. Coverage is the fraction of orders greater than or equal to actual demand. MAE and RMSE measure deviation from actual demand; for buffered or quantile orders they are order-error diagnostics rather than unbiased forecast accuracy. We report shortages and surpluses separately.

This is a simplified newsvendor-style comparison, not multi-period inventory optimization: no inventory carryover, delivery delay, fulfillment constraints, backorders, capacity or procurement budgets are modeled. Lead time is reported descriptively and historical lead time is a predictive input. Disruption events do not constrain actual order fulfillment.

## Risk and explainability
The logistic disruption baseline predicts the probability of a current-week disruption using store, supplier, SKU, previous-week lead time/disruption, and seasonal terms. It deliberately excludes the future shift flag. ROC-AUC measures ranking; Brier score measures probability accuracy; the constant baseline is the training event rate. The poor default AUC and Brier result warrant caution, not deployment.

Validation-set permutation importance measures the increase in MAE after randomly shuffling one feature (five repeats); correlated/lagged features and panel dependence can affect these estimates. No causal or local individual attribution is claimed.

## Reproducibility and limitations
Pinned top-level dependencies, fixed seeds, generated data, test predictions and evaluation code are included. Five independent seeded panels give descriptive means and sample standard deviations. Do not infer significance, financial savings, or generalization to real U.S. businesses from these synthetic experiments. No hyperparameter tuning was performed, and the simulation is neither calibrated against real data nor validated externally. Dataset IDs are integer-coded categories; a stronger future version may compare categorical features and additional baselines.

Known extension opportunities: public licensed retail datasets, independent supplier disruptions, multi-period inventory simulation, uncertainty calibration, stronger supplier-risk features, external validation, and controlled deployment under stakeholder review.
