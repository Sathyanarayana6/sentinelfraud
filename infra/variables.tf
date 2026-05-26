variable "project_name" {
  description = "Prefix for all resource names"
  type        = string
  default     = "sentinelfraud"
}

variable "data_bucket" {
  description = "Existing S3 bucket holding data and model artifacts"
  type        = string
  default     = "sentinelfraud-data-sathya-2026"
}