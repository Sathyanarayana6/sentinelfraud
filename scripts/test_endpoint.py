"""
test_endpoint.py — Send real transactions to the live endpoint and
check the fraud probabilities it returns.
"""
import boto3
import pandas as pd

REGION = "us-east-1"
ENDPOINT_NAME = "sentinelfraud-xgb"
DATA_PATH = "data/raw/creditcard.csv"

rt = boto3.client("sagemaker-runtime", region_name=REGION)

# Load data and grab a few known examples to test with.
df = pd.read_csv(DATA_PATH)
feature_cols = [c for c in df.columns if c != "Class"]  # 30 features, correct order

# Pick 3 known frauds and 3 known legit transactions
frauds = df[df["Class"] == 1].head(3)
legit = df[df["Class"] == 0].head(3)
samples = pd.concat([frauds, legit])

print(f"Sending {len(samples)} transactions to '{ENDPOINT_NAME}'...\n")
print(f"{'Actual':>8} {'Fraud prob':>12} {'Verdict @0.70':>15}")
print("-" * 40)

for _, row in samples.iterrows():
    actual = "FRAUD" if row["Class"] == 1 else "legit"
    # Build a CSV line of the 30 features in training order (no header, no Class)
    csv_row = ",".join(str(row[c]) for c in feature_cols)

    response = rt.invoke_endpoint(
        EndpointName=ENDPOINT_NAME,
        ContentType="text/csv",
        Body=csv_row,
    )
    prob = float(response["Body"].read().decode().strip())
    verdict = "FRAUD" if prob >= 0.70 else "legit"  # our chosen threshold
    flag = "  <-- caught" if (verdict == "FRAUD" and actual == "FRAUD") else ""
    print(f"{actual:>8} {prob:>12.4f} {verdict:>15}{flag}")

print("\nDone. The endpoint returned a fraud probability for each transaction.")