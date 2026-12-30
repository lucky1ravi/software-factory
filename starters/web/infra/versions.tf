terraform {
  required_version = ">= 1.9"
  required_providers {
    aws    = { source = "hashicorp/aws", version = "~> 6.0" }
    random = { source = "hashicorp/random", version = "~> 3.7" }
  }
  # Keep the state in S3, never in Git: it holds passwords. Create the bucket once and
  # pass its name: terraform init -backend-config="bucket=NAME"
  backend "s3" {
    key          = "product/terraform.tfstate"
    region       = "ap-south-1"
    encrypt      = true
    use_lockfile = true
  }
}

provider "aws" {
  region = var.region
  default_tags {
    tags = { Project = var.product, Environment = var.environment, ManagedBy = "terraform" }
  }
}

# CloudFront and its certificates live in us-east-1.
provider "aws" {
  alias  = "global"
  region = "us-east-1"
}
