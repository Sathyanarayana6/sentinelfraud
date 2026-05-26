"""
delete_endpoint.py — Tear down the SageMaker endpoint and its objects.
Run this to stop all serverless charges and clean up.
Deletes in reverse order: Endpoint -> EndpointConfig -> Model.
"""
import boto3

REGION = "us-east-1"
ENDPOINT_NAME = "sentinelfraud-xgb"
CONFIG_NAME = "sentinelfraud-xgb-config"
MODEL_NAME = "sentinelfraud-xgb-model"

sm = boto3.client("sagemaker", region_name=REGION)

for label, fn in [
    ("endpoint", lambda: sm.delete_endpoint(EndpointName=ENDPOINT_NAME)),
    ("endpoint config", lambda: sm.delete_endpoint_config(EndpointConfigName=CONFIG_NAME)),
    ("model", lambda: sm.delete_model(ModelName=MODEL_NAME)),
]:
    try:
        fn()
        print(f"Deleted {label}.")
    except sm.exceptions.ClientError as e:
        print(f"Skipped {label}: {e.response['Error']['Code']}")

print("\nTeardown complete. Serverless charges stopped.")