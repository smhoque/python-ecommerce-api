output "ecr_repository_url" {
  description = "URI used as the Docker image repository."
  value       = aws_ecr_repository.application.repository_url
}

output "ecr_repository_arn" {
  description = "ARN of the application ECR repository."
  value       = aws_ecr_repository.application.arn
}

output "github_actions_role_arn" {
  description = "ARN to configure as the AWS_ROLE_ARN GitHub Actions variable."
  value       = aws_iam_role.github_actions.arn
}

output "github_oidc_provider_arn" {
  description = "ARN of the GitHub Actions OIDC identity provider."
  value       = aws_iam_openid_connect_provider.github_actions.arn
}