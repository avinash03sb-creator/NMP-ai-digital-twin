NMP DIGITAL TWIN - SURROGATE MODEL TRAINING BUNDLE

Contents:
- best_heating_duty_kw.joblib: selected heating-duty surrogate (ANN MLP)
- best_nmp_purity.joblib: selected NMP-purity surrogate (Linear Regression)
- model_comparison_metrics.csv: 5-fold CV and 20% holdout metrics
- selected_models.csv: selected estimator for each target
- train_test_split.csv: reproducible train/test experiment IDs
- train_surrogate_models.py: reproducible training script

Training data:
- 100 DOE cases (DOE_001 ... DOE_100)
- PAPER_REFERENCE is deliberately excluded from fitting.
- 80/20 holdout split, random_state=42.
- Five-fold shuffled cross-validation on the training portion.
- Features: two reflux ratios, two column pressures, feed temperature.
- Targets: total heating duty and NMP mass purity fraction.

Important:
These are surrogate models within the sampled input ranges, not a validated
physical replacement for DWSIM. Before accepting an optimum, check the
predicted purity constraint and rerun the candidate in DWSIM.
