# ---- SageMaker execution role ----
# This is the identity SageMaker "wears" when it runs your model.
# Least privilege: it can ONLY read your model from S3, decrypt with your
# KMS key, and write its own logs. Nothing else.

# 1. Trust policy: ONLY the SageMaker service can assume this role.
data "aws_iam_policy_document" "sagemaker_trust" {
  statement {
    actions = ["sts:AssumeRole"]
    principals {
      type        = "Service"
      identifiers = ["sagemaker.amazonaws.com"]
    }
  }
}

resource "aws_iam_role" "sagemaker_exec" {
  name               = "${var.project_name}-sagemaker-exec"
  assume_role_policy = data.aws_iam_policy_document.sagemaker_trust.json
  tags               = { Project = var.project_name }
}

# 2. Permission policy: scoped to exactly what's needed, nothing more.
data "aws_iam_policy_document" "sagemaker_perms" {
  # Read the model artifact from S3 (only this bucket, only the models/ path)
  statement {
    sid     = "ReadModelFromS3"
    actions = ["s3:GetObject"]
    resources = ["arn:aws:s3:::${var.data_bucket}/models/*"]
  }

  # List the bucket (needed so SageMaker can locate the object)
  statement {
    sid       = "ListModelBucket"
    actions   = ["s3:ListBucket"]
    resources = ["arn:aws:s3:::${var.data_bucket}"]
  }

  # Use our KMS key to decrypt the model artifact
  statement {
    sid     = "UseKmsKey"
    actions = ["kms:Decrypt", "kms:DescribeKey"]
    resources = [aws_kms_key.sentinel.arn]
  }

  # Write its own logs to CloudWatch (observability)
  statement {
    sid = "WriteLogs"
    actions = [
      "logs:CreateLogGroup",
      "logs:CreateLogStream",
      "logs:PutLogEvents",
    ]
    resources = ["arn:aws:logs:*:*:log-group:/aws/sagemaker/*"]
  }
}

resource "aws_iam_role_policy" "sagemaker_perms" {
  name   = "${var.project_name}-sagemaker-perms"
  role   = aws_iam_role.sagemaker_exec.id
  policy = data.aws_iam_policy_document.sagemaker_perms.json
}

# 3. Output the role ARN so our deploy script can use it
output "sagemaker_role_arn" {
  value = aws_iam_role.sagemaker_exec.arn
}