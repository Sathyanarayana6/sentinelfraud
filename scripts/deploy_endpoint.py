"""
deploy_endpoint.py — Deploy XGBoost model to a SageMaker Serverless
endpoint using raw boto3 (SDK-version-independent).
Creates the three SageMaker objects explicitly: Model -> EndpointConfig -> Endpoint.
"""
import boto3

REGION = "us-east-1"
BUCKET = "sentinelfraud-data-sathya-2026"
MODEL_S3 = f"s3://{BUCKET}/models/model.tar.gz"
ROLE_ARN = "arn:aws:iam::079032834335:role/sentinelfraud-sagemaker-exec"

# Verified XGBoost 3.0-5 serving container for us-east-1
IMAGE_URI = "683313688378.dkr.ecr.us-east-1.amazonaws.com/sagemaker-xgboost:3.0-5"

MODEL_NAME = "sentinelfraud-xgb-model"
CONFIG_NAME = "sentinelfraud-xgb-config"
ENDPOINT_NAME = "sentinelfraud-xgb"

sm = boto3.client("sagemaker", region_name=REGION)

# --- OBJECT 1: the Model (what to run + where it lives + who runs it) ---
print("1/3  Creating Model...")
sm.create_model(
    ModelName=MODEL_NAME,
    PrimaryContainer={"Image": IMAGE_URI, "ModelDataUrl": MODEL_S3},
    ExecutionRoleArn=ROLE_ARN,
)

# --- OBJECT 2: the Endpoint Config (HOW to serve it) ---
# Serverless: define memory + max concurrency instead of an instance type.
# You pay only per request; nothing runs (or bills) while idle.
print("2/3  Creating Endpoint Config (serverless)...")
sm.create_endpoint_config(
    EndpointConfigName=CONFIG_NAME,
    ProductionVariants=[
        {
            "VariantName": "AllTraffic",
            "ModelName": MODEL_NAME,
            "ServerlessConfig": {
                "MemorySizeInMB": 2048,
                "MaxConcurrency": 5,
            },
        }
    ],
)

# --- OBJECT 3: the Endpoint (the live HTTPS API) ---
print("3/3  Creating Endpoint (this is the 3-5 min wait)...")
sm.create_endpoint(EndpointName=ENDPOINT_NAME, EndpointConfigName=CONFIG_NAME)

# Wait until it's live, printing status along the way
print("\nWaiting for endpoint to become InService...")
waiter = sm.get_waiter("endpoint_in_service")
waiter.wait(EndpointName=ENDPOINT_NAME)

status = sm.describe_endpoint(EndpointName=ENDPOINT_NAME)["EndpointStatus"]
print(f"\nEndpoint '{ENDPOINT_NAME}' status: {status}")
print("Your fraud detector is LIVE.")