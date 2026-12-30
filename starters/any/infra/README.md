# Running the product on AWS

For a product that has a server: its `Dockerfile` starts it on port 8080, and `GET /health`
answers 200. A library, a command or a desktop program has nothing to put online.

These files describe what the product needs on AWS. Nothing is created until a person runs
`terraform apply`, and from that moment AWS charges money. **There is no database here.** A
product that keeps data needs one added first, by a person who knows AWS.

## What it costs

Estimates for Mumbai (ap-south-1), with little traffic, before tax, worked out from the
web starter kit's estimates of December 2026. Check them in the AWS Pricing Calculator
before you say yes.

| Setup | About, per month |
| --- | --- |
| Staging: 1 copy, `web_firewall = false` | US$50 |
| Staging or production: 1 copy, with the web firewall | US$59 |
| Production: 2 copies, web firewall | US$82 |

Staging and production together are the two added. `terraform destroy` stops the charges of
a staging setup.

## Set it up (once for each of staging and production)

You need Terraform 1.9 or newer and the AWS CLI, signed in to your AWS account.

1. Make an S3 bucket for Terraform's notes, with versioning on and no public access.
2. `gh api repos/OWNER/NAME/actions/oidc/customization/sub` and copy `sub_claim_prefix`.
3. Copy `example.tfvars` to `staging.tfvars` and fill it in. Set
   `create_github_provider = false` if your AWS account already trusts GitHub.
4. `terraform init -backend-config="bucket=YOUR-BUCKET" -backend-config="key=NAME/staging.tfstate"`
5. `terraform apply -var-file=staging.tfvars`. Read the list, then answer yes.
6. Confirm the mail from AWS, so that alarms reach you.
7. In GitHub, under Settings, Environments, make `staging` (and `production`) with these
   variables: `AWS_REGION`, `AWS_RELEASE_ROLE` (from the output `release_role`),
   `AWS_NAME` (such as `product-staging`), `PRODUCT_URL` (the output `address`), and
   `TASK_COUNT` (2 for production). Set who may approve, where your plan offers it.
8. Actions, Release, Run workflow.

For production, use `production.tfvars` with `environment = "production"`,
`task_count = 2`, and its own state key.

## Releases

A release goes to staging first. A person tries it there and runs **UAT sign-off**, and only
then may the same commit go to `production` (`SKIP_UAT` set to `true` in that environment
turns this off). A staging release also scans the running product (OWASP ZAP, passive checks
only; `SKIP_SCAN` turns it off). To go back, run Release with an earlier commit in `version`.

## What isn't covered

- A database, or any other place that keeps data.
- A list of the packages in a release (SBOM).
- Your own web address. Until then, traffic between CloudFront and the load balancer is
  plain HTTP inside AWS.
- The web firewall refuses request bodies over 8 KB. Raise that for file uploads.
- A second region, and recovery drills.
- These files have not been applied to a real AWS account.
