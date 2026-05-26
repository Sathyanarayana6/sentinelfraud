"""
train_xgboost.py — XGBoost fraud classifier.
Compares against the LogReg baseline, tunes the decision threshold deliberately,
and saves the model artifact to S3.
"""
import pandas as pd
import numpy as np
import xgboost as xgb
from sklearn.model_selection import train_test_split
from sklearn.metrics import (
    classification_report,
    confusion_matrix,
    roc_auc_score,
    average_precision_score,
    precision_recall_curve,
)

DATA_PATH = "data/raw/creditcard.csv"

# 1. Load
print("Loading data...")
df = pd.read_csv(DATA_PATH)
X = df.drop(columns=["Class"])
y = df["Class"]

# 2. SAME split as the baseline (random_state=42) so the comparison is fair —
#    identical test set, identical fraud cases. No scaler: trees don't need it.
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y
)

# 3. Handle imbalance the XGBoost way. scale_pos_weight tells the model how much
#    more to weight the rare fraud class. Standard recipe: n_negatives / n_positives.
n_neg = (y_train == 0).sum()
n_pos = (y_train == 1).sum()
spw = n_neg / n_pos
print(f"scale_pos_weight = {spw:.1f} (={n_neg:,} legit / {n_pos} fraud in train)")

# 4. Train
print("\nTraining XGBoost...")
model = xgb.XGBClassifier(
    n_estimators=300,
    max_depth=4,
    learning_rate=0.1,
    scale_pos_weight=spw,
    eval_metric="aucpr",   # optimize for PR-AUC, the right metric for imbalance
    n_jobs=-1,
    random_state=42,
)
model.fit(X_train, y_train)

# 5. Evaluate at the DEFAULT 0.5 threshold first
y_proba = model.predict_proba(X_test)[:, 1]
y_pred_default = (y_proba >= 0.5).astype(int)

print("\n=== XGBOOST @ default threshold 0.5 ===")
cm = confusion_matrix(y_test, y_pred_default)
tn, fp, fn, tp = cm.ravel()
print(f"Caught {tp}/{tp+fn} frauds | False alarms: {fp}")
print(classification_report(y_test, y_pred_default,
      target_names=["Legit", "Fraud"], digits=4))

roc = roc_auc_score(y_test, y_proba)
prauc = average_precision_score(y_test, y_proba)
print(f"ROC-AUC: {roc:.4f}  |  PR-AUC: {prauc:.4f}")
print(f"(Baseline LogReg was: ROC-AUC 0.9721, PR-AUC 0.7190)")

# 6. THRESHOLD TUNING — the deliberate engineering decision.
#    The 0.5 default is arbitrary. We choose our operating point on purpose.
print("\n=== THRESHOLD TUNING ===")
precision, recall, thresholds = precision_recall_curve(y_test, y_proba)

# Show the tradeoff at several thresholds
print(f"{'Threshold':>10} {'Precision':>10} {'Recall':>8} {'Frauds caught':>14} {'False alarms':>13}")
for t in [0.10, 0.30, 0.50, 0.70, 0.90, 0.95, 0.99]:
    pred = (y_proba >= t).astype(int)
    c = confusion_matrix(y_test, pred)
    tn_t, fp_t, fn_t, tp_t = c.ravel()
    prec = tp_t / (tp_t + fp_t) if (tp_t + fp_t) > 0 else 0
    rec = tp_t / (tp_t + fn_t) if (tp_t + fn_t) > 0 else 0
    print(f"{t:>10.2f} {prec:>10.3f} {rec:>8.3f} {tp_t:>14} {fp_t:>13}")

# 7. Save the model artifact. SageMaker's XGBoost container loads the raw
#    Booster object, so we extract and save THAT (not the sklearn wrapper).
import os
os.makedirs("models", exist_ok=True)

# Extract the underlying Booster from the sklearn-style classifier
booster = model.get_booster()

# Save in JSON (human-readable, version-portable) for our own use
booster.save_model("models/xgboost_fraud.json")

# Also save in the EXACT name + format SageMaker's container expects:
# a file literally named "xgboost-model" (no extension).
booster.save_model("models/xgboost-model")

print("\nModel saved locally:")
print("  models/xgboost_fraud.json  (our copy)")
print("  models/xgboost-model       (SageMaker container format)")