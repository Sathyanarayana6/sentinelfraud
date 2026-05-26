# Customer-managed KMS key for encrypting model artifacts.
# Unlike the SSE-S3 default, a CMK gives key-level access control
# and logs every encrypt/decrypt operation in CloudTrail.
resource "aws_kms_key" "sentinel" {
  description             = "SentinelFraud model & data encryption key"
  deletion_window_in_days = 7
  enable_key_rotation     = true

  tags = {
    Project = var.project_name
  }
}

resource "aws_kms_alias" "sentinel" {
  name          = "alias/${var.project_name}-key"
  target_key_id = aws_kms_key.sentinel.key_id
}