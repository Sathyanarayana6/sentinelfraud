"""
train_baseline.py — Baseline fraud classifier (logistic regression).
Demonstrates why accuracy lies, and measures precision/recall/AUC instead.
"""
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    classification_report,
    confusion_matrix,
    roc_auc_score,
    average_precision_score,
)

DATA_PATH = "data/raw/creditcard.csv"

# 1. Load
print("Loading data...")
df = pd.read_csv(DATA_PATH)

# 2. Split features (X) from target (y)
X = df.drop(columns=["Class"])
y = df["Class"]

# 3. Train/test split — STRATIFIED so both sets keep the same fraud ratio.
#    Without stratify, a random split might put almost no fraud in the test set.
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y
)
print(f"Train: {len(X_train):,} rows | Test: {len(X_test):,} rows")
print(f"Fraud in train: {y_train.sum()} | Fraud in test: {y_test.sum()}")

# 4. Scale features. Logistic regression is sensitive to feature scale;
#    'Amount' ranges 0–25000 while V-features hover near 0. Fit scaler on
#    TRAIN ONLY, then apply to test — never let test data leak into training.
scaler = StandardScaler()
X_train_scaled = scaler.fit_transform(X_train)
X_test_scaled = scaler.transform(X_test)

# 5. Train. class_weight='balanced' tells the model to care MORE about the
#    rare fraud class — our first weapon against imbalance.
print("\nTraining logistic regression...")
model = LogisticRegression(max_iter=1000, class_weight="balanced")
model.fit(X_train_scaled, y_train)

# 6. Predict and evaluate
y_pred = model.predict(X_test_scaled)
y_proba = model.predict_proba(X_test_scaled)[:, 1]

print("\n--- CONFUSION MATRIX ---")
cm = confusion_matrix(y_test, y_pred)
tn, fp, fn, tp = cm.ravel()
print(f"True Negatives (legit correctly passed):  {tn:,}")
print(f"False Positives (legit flagged as fraud): {fp:,}")
print(f"False Negatives (fraud we MISSED):        {fn:,}")
print(f"True Positives (fraud we CAUGHT):         {tp:,}")

print("\n--- CLASSIFICATION REPORT ---")
print(classification_report(y_test, y_pred, target_names=["Legit", "Fraud"], digits=4))

print("--- HEADLINE METRICS ---")
print(f"ROC-AUC:           {roc_auc_score(y_test, y_proba):.4f}")
print(f"PR-AUC (avg prec): {average_precision_score(y_test, y_proba):.4f}")
print(f"\nFraud recall: caught {tp} of {tp+fn} frauds ({tp/(tp+fn)*100:.1f}%)")
print(f"Fraud precision: of {tp+fp} flagged, {tp} were real ({tp/(tp+fp)*100:.1f}%)")