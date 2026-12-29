# Our standard tools

What we build and run software with, unless something speaks against it. The list was made from what PropertyOS and smart-queue use today. An existing app keeps its own tools, which its map lists.

| For | We use | Good to know |
| --- | --- | --- |
| Back end of business apps | Java 21 with Spring Boot | One application is the normal start. A second service needs a strong reason |
| AI, data work and small tools | Python 3.12 | |
| Front end | React with TypeScript, Vite and Tailwind | A few simple pages can come straight from Spring Boot |
| Database | PostgreSQL 16 | Also for queues, search, locks and work at fixed times, as long as it's fast enough |
| Files | Amazon S3 | |
| Runs on | AWS in Mumbai (ap-south-1): containers on Fargate behind a load balancer, and the front end in S3 behind CloudFront | |
| Set up with | Terraform | |
| Delivered by | GitHub Actions | |
| Emails | Amazon SES | |
| Passwords and keys | AWS Secrets Manager | |
| Logs and alarms | Amazon CloudWatch | |
| AI models | Amazon Bedrock | The app must also work when the model doesn't answer |
| Tests | JUnit, pytest and Playwright | |

## Monthly costs

There is no limit yet: that was chosen on 28 December 2026. To set one, write a line that starts with "Limit:", then US$ and the amount, and then "a month".
