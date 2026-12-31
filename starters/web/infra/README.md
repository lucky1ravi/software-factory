# Running the product on AWS

These files describe everything the product needs on AWS. Nothing is created until a
person runs `terraform apply`, and from that moment AWS charges money.

## What it costs

Estimates for Mumbai (ap-south-1), with little traffic, before tax, worked out from the
prices in December 2026. Check them in the AWS Pricing Calculator before you say yes.

| Setup | About, per month |
| --- | --- |
| Staging: 1 copy, small database, `web_firewall = false` | US$71 |
| Staging or production: 1 copy, with the web firewall | US$80 |
| Production: 2 copies, database with a standby, web firewall | US$122 |

With 2 copies, the load balancer sends a browser back to the copy it signed in at. A
release or a restart of a copy still ends that copy's sign-ins.

The biggest parts of the last one: app servers US$38, database US$36, load balancer
US$19, public addresses US$15, web firewall US$9. Staging and production together are the
two added. `terraform destroy` stops the charges of a staging setup.

## What you get

- HTTPS through CloudFront, with AWS's free address. A web firewall with AWS's rules
  against common attacks, and a limit per address.
- The app on ECS Fargate in two zones. A version that doesn't start is taken back.
- PostgreSQL 16, encrypted, not reachable from the internet, backed up for 7 days.
- Passwords made by Terraform and kept in AWS Secrets Manager.
- Logs kept for a year in India (the DPDP Rules ask a year, CERT-In 180 days), and a mail when the app fails.
- Releases from GitHub without any stored AWS key.

## Set it up (once for each of staging and production)

You need Terraform 1.9 or newer and the AWS CLI, signed in to your AWS account.

1. Make an S3 bucket for Terraform's notes, with versioning on and no public access. The
   notes hold passwords, so only the people who run Terraform may read the bucket.
2. `gh api repos/OWNER/NAME/actions/oidc/customization/sub` and copy `sub_claim_prefix`.
3. Copy `example.tfvars` to `staging.tfvars` and fill it in. Set
   `create_github_provider = false` if your AWS account already trusts GitHub, which it
   does after the first environment.
4. `terraform init -backend-config="bucket=YOUR-BUCKET" -backend-config="key=NAME/staging.tfstate"`
5. `terraform apply -var-file=staging.tfvars`. Read the list, then answer yes.
6. Confirm the mail from AWS, so that alarms reach you.
7. In GitHub, under Settings, Environments, make `staging` (and `production`) with these
   variables: `AWS_REGION`, `AWS_RELEASE_ROLE` (from the output `release_role`),
   `AWS_NAME` (such as `product-staging`), `PRODUCT_URL` (the output `address`), and
   `TASK_COUNT` (2 for production). Set who may approve, where your plan offers it.
8. Actions, Release, Run workflow.

The admin's first password is in Secrets Manager, under the name in the output
`first_admin_password_secret`. You change it at the first sign-in.

For production, use `production.tfvars` with `environment = "production"`,
`task_count = 2`, and its own state key.

## Password by email and company sign-in

Both are off. To switch one on, make the password or client secret yourself in AWS Secrets Manager, and add to your `.tfvars`:

```
extra_environment = { PUBLIC_ADDRESS = "https://app.example.com", MAIL_FROM = "no-reply@example.com", SPRING_MAIL_HOST = "email-smtp.ap-south-1.amazonaws.com", SPRING_MAIL_PORT = "587", SPRING_MAIL_USERNAME = "..." }
extra_secrets     = { SPRING_MAIL_PASSWORD = "arn:aws:secretsmanager:..." }
mail_port         = 587
```

The settings for company sign-in are listed in `.env.example` at the top of the repository. A mail service and the extra secrets have their own small cost.

## Going back to an earlier version

Run the Release workflow and give the earlier commit in `version`. The database isn't
taken back, so a database change must keep the version before it working.

## What isn't covered yet

- Your own web address. Until then, traffic between CloudFront and the load balancer is
  plain HTTP inside AWS. With an address, add certificates to both and change `web.tf`.
- The app's connection to the database is encrypted, but doesn't check the database's
  certificate.
- The web firewall refuses request bodies over 8 KB. Raise that for file uploads.
- Setting up the mail service itself, a second region, and recovery drills.
- These files pass `terraform validate`. They haven't been applied to a real AWS account.

## Sign-off before production

Production takes only a version that ran on staging and passed UAT:

1. Release the version to `staging`.
2. A person tries it at the staging address.
3. Actions, **UAT sign-off**, Run workflow: give the full commit, **passed** or **failed**, and
   one line on what was tried. GitHub keeps who signed, on the commit itself.
4. Release the same commit to `production`.

To release without it, set the variable `SKIP_UAT` to `true` in the `production` environment.

A staging release that succeeds marks its commit `staging`, and both checks look for that
mark. To go back, release an earlier commit that has it, or revert the change on `main` and
release the new commit the same way.

## What every release also does

- **List of parts (SBOM):** the run keeps `parts-<commit>` for 90 days, a CycloneDX list of the
  packages in your code. It doesn't list the operating system inside the image.
- **Scan of staging:** after a release to `staging`, a scanner (OWASP ZAP, passive checks only)
  looks at the running product and keeps `scan-report`. A serious finding fails the release, so
  production refuses that version. To release without the scan, set the variable `SKIP_SCAN`
  to `true`. It doesn't log in, and it is no replacement for a penetration test by people.
