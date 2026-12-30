output "address" {
  value = "https://${aws_cloudfront_distribution.app.domain_name}"
}

output "release_role" {
  description = "Put this in the repository variable AWS_RELEASE_ROLE of the environment."
  value       = aws_iam_role.release.arn
}

output "image_repository" {
  value = aws_ecr_repository.app.repository_url
}

output "first_admin_password_secret" {
  value = aws_secretsmanager_secret.app["FIRST_ADMIN_PASSWORD"].name
}
