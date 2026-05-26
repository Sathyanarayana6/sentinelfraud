"""
explore.py — First look at the credit card fraud dataset.
Loads the data, reports shape, and reveals the class imbalance.
"""
import pandas as pd

# 1. Load the data
DATA_PATH = "data/raw/creditcard.csv"
print("Loading data...")
df = pd.read_csv(DATA_PATH)

# 2. Basic shape
print(f"\nDataset shape: {df.shape[0]:,} rows x {df.shape[1]} columns")
print(f"Columns: {list(df.columns)}")

# 3. The class balance — this is the whole story
print("\n--- CLASS BALANCE ---")
class_counts = df["Class"].value_counts()
legit = class_counts.get(0, 0)
fraud = class_counts.get(1, 0)
total = legit + fraud

print(f"Legitimate (Class 0): {legit:,}  ({legit/total*100:.3f}%)")
print(f"Fraud      (Class 1): {fraud:,}  ({fraud/total*100:.3f}%)")
print(f"Imbalance ratio: 1 fraud for every {legit // fraud:,} legit transactions")

# 4. A quick peek at the features
print("\n--- FIRST FEW ROWS ---")
print(df.head())

# 5. Any missing values?
missing = df.isnull().sum().sum()
print(f"\nMissing values in entire dataset: {missing}")