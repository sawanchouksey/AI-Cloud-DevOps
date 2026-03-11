# ─────────────────────────────────────────────────────────────────────────────
# Terraform & Provider Versions
# ─────────────────────────────────────────────────────────────────────────────

terraform {
  required_version = ">= 1.0"

  # Uncomment after running backend-setup to enable S3 remote state:
  # backend "s3" {}

  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 6.0"
    }
  }
}

# Default provider — uses region from AWS CLI config
provider "aws" {}

# Explicit us-east-1 provider — required for ACM certificates (CloudFront)
provider "aws" {
  alias  = "us_east_1"
  region = "us-east-1"
}
