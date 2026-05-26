"""
package_model.py — Bundle the trained Booster into model.tar.gz
for SageMaker, then upload to S3.
The container expects a gzipped tar with 'xgboost-model' at the root.
"""
import tarfile
import boto3

MODEL_FILE = "models/xgboost-model"        # the container-format file
TARBALL = "models/model.tar.gz"
BUCKET = "sentinelfraud-data-sathya-2026"
S3_KEY = "models/model.tar.gz"

# 1. Build the tarball with xgboost-model at the archive root.
#    arcname strips the path so the file sits at the top of the tar.
print("Building model.tar.gz...")
with tarfile.open(TARBALL, "w:gz") as tar:
    tar.add(MODEL_FILE, arcname="xgboost-model")
print(f"Created {TARBALL}")

# 2. Upload to S3
print(f"Uploading to s3://{BUCKET}/{S3_KEY} ...")
s3 = boto3.client("s3")
s3.upload_file(TARBALL, BUCKET, S3_KEY)
print("Upload complete.")
print(f"\nModel artifact URI: s3://{BUCKET}/{S3_KEY}")