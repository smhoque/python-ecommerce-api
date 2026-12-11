variable "aws_region" {
  description = "AWS region used to create the ECR repository and IAM resources."
  type        = string
  default     = "us-west-2"
}

variable "ecr_repository_name" {
  description = "Name of the Amazon ECR repository."
  type        = string
  default     = "python-ecommerce-api"
}

variable "github_repository" {
  description = "GitHub repository in owner/repository format."
  type        = string
  default     = "smhoque/python-ecommerce-api"

  validation {
    condition     = can(regex("^[^/]+/[^/]+$", var.github_repository))
    error_message = "github_repository must use owner/repository format."
  }
}

variable "github_branch" {
  description = "Protected branch allowed to assume the GitHub Actions role."
  type        = string
  default     = "master"
}

variable "github_actions_role_name" {
  description = "Name of the IAM role assumed through GitHub OIDC."
  type        = string
  default     = "GitHubActionsECRRole"
}

variable "image_retention_count" {
  description = "Number of most recent ECR images to retain."
  type        = number
  default     = 30

  validation {
    condition     = var.image_retention_count > 0
    error_message = "image_retention_count must be greater than zero."
  }
}