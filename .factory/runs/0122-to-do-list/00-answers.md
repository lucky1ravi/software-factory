## 2026-12-24T20:42:05+00:00, lucky1ravi

1. How will you open the page on your phone and computer? Each browser keeps its own separate list, as nothing is sent anywhere. (suggested: From a web address that only delivers the page; an internet connection is needed to open it)
   - Choose one: From a web address that only delivers the page; an internet connection is needed to open it | From a web address, and it must also open without internet after the first visit | As a file that I copy to each device and open
2. Which language and which name should the page show? (suggested: English, named "To-do list")
   - Choose one: English, named "To-do list" | English, named "Todo list"
3. Is it enough that tasks live only in this browser, so clearing the browser's data or losing the device loses them? (suggested: Yes, no backup or export in this version)
   - Choose one: Yes, no backup or export in this version | No, I need to save a copy to a file and load it back
4. What limits should a task have? (suggested: A title of 1 to 200 characters; any due date, including a past one; at least 1,000 tasks in the list)
5. When does a task count as past its due date? (suggested: From the day after the due date, by the device's date; a task due today is not marked)
   - Choose one: From the day after the due date, by the device's date; a task due today is not marked | Already on the due date itself
6. In what order are tasks listed? (suggested: Earliest due date first, then tasks without a date; ties with the newest first)
   - Choose one: Earliest due date first, then tasks without a date; ties with the newest first | Newest added first | Oldest added first
7. What should happen if the browser can't save, for example because its storage is full or blocked? (suggested: A visible message says the change was not saved, and the list keeps showing what is really saved)

Answer: Use your suggested answers.

## 2026-12-25T02:05:38+00:00, lucky1ravi

1. Do this before the first task, then say so: In app/infra/web.tf, replace the content_security_policy line with this one: content_security_policy = "default-src 'none'; script-src 'self'; style-src 'self'; img-src data:; connect-src 'none'; form-action 'none'; base-uri 'none'; frame-ancestors 'none'" (suggested: Yes, it is done)
   - Choose one: Yes, it is done | It isn't needed, so go on
2. Do this before the first task, then say so: In app/infra/web.tf, add these lines inside resource "aws_cloudfront_distribution" "page", so that the address can't be deleted by Terraform (adr/2): lifecycle { prevent_destroy = true } (suggested: Yes, it is done)
   - Choose one: Yes, it is done | It isn't needed, so go on
3. Do this before the first task, then say so: Unless the AWS account already has a budget alert, add these lines to app/infra/web.tf, add the variable to app/infra/variables.tf and give it the account manager's email address (threat 2; the 5 US$ limit is a suggestion): resource "aws_budgets_budget" "monthly" { name = "${local.name}-monthly" budget_type = "COST" limit_amount = "5" limit_unit = "USD" time_unit = "MONTHLY" notification { comparison_operator = "GREATER_THAN" threshold = 100 threshold_type = "PERCENTAGE" notification_type = "ACTUAL" subscriber_email_addresses = [var.budget_email] } } variable "budget_email" { type = string } (suggested: Yes, it is done)
   - Choose one: Yes, it is done | It isn't needed, so go on
4. Do this before the first task, then say so: In GitHub under Settings, Environments, for staging and production, allow deployments from the branch main only and set a required reviewer, because AWS trusts the environment name. (suggested: Yes, it is done)
   - Choose one: Yes, it is done | It isn't needed, so go on
5. Do this before the first task, then say so: Give the Builder the approved prototype (its style sheet, screen texts and focus rules), which the design relies on and which is not among the Task Planner's files or in app/. (suggested: Yes, it is done)
   - Choose one: Yes, it is done | It isn't needed, so go on

Answer: 1: Not done yet. Go on with the code: this run releases nothing. This must be done before any release
2: Not done yet. Go on with the code: this run releases nothing. This must be done before any release
3: Not done yet. Go on with the code: nothing is put on AWS in this run. This must be done before any release
4: Not done yet. Go on with the code: this run releases nothing. This must be done before any release
5: My choice: It isn't needed, so go on

## 2026-12-25T02:57:42+00:00, lucky1ravi

1. The hidden tests for REQ-7.d and REQ-8.a fail, but I find no fault in what is built. REQ-8 applies to "every view" and REQ-7.d to "any action", and the Open and Done views (T-005) and deleting (T-006) don't exist yet. May I build some of that now, within T-004? This is a guess and may not fix the tests; if they can't be met, you can change the request or stop the run. (suggested: Build the All, Open and Done buttons now, as on the approved screens, and leave deleting to T-006.)
   - Choose one: Build the All, Open and Done buttons now, and leave deleting to T-006. | Build the views and deleting now. | Build nothing more; hand over the code as it is to be tested again.

Answer: 1: My choice: Build nothing more; hand over the code as it is to be tested again

## 2026-12-25T04:01:38+00:00, lucky1ravi

1. Who makes the pre-release changes, and when? I can't edit app/infra/. Someone with access to the repository and AWS account would need to: (1) in app/infra/web.tf set content_security_policy = "default-src 'none'; script-src 'self'; style-src 'self'; img-src data:; connect-src 'none'; form-action 'none'; base-uri 'none'; frame-ancestors 'none'"; (2) add lifecycle { prevent_destroy = true } to aws_cloudfront_distribution.page; (3) unless a budget alert exists, add the aws_budgets_budget block and budget_email variable from 08-tasks.yaml and set the email in each .tfvars; (4) in GitHub, limit staging and production to main with a required reviewer. (suggested: A person does all four before the first release; hand over T-008 as it is)
   - Choose one: A person does all four before the first release; hand over T-008 as it is | They are already done or not needed; hand over T-008 as it is

Answer: Use your suggested answers.

## 2026-12-25T04:16:33+00:00, lucky1ravi

1. Who adds these before any release? I may not edit app/infra/. 1. app/infra/web.tf, replace line 53 with: content_security_policy = "default-src 'none'; script-src 'self'; style-src 'self'; img-src data:; connect-src 'none'; form-action 'none'; base-uri 'none'; frame-ancestors 'none'" 2. Same file, inside resource "aws_cloudfront_distribution" "page": lifecycle { prevent_destroy = true } 3. Only if the AWS account has no budget alert, in web.tf (5 US$ is a suggestion): resource "aws_budgets_budget" "monthly" { name = "${local.name}-monthly" budget_type = "COST" limit_amount = "5" limit_unit = "USD" time_unit = "MONTHLY" notification { comparison_operator = "GREATER_THAN" threshold = 100 threshold_type = "PERCENTAGE" notification_type = "ACTUAL" subscriber_email_addresses = [var.budget_email] } } and in variables.tf: variable "budget_email" { type = string } Give budget_email the account manager's address wherever the release sets its variables. 4. GitHub, Settings, Environments, staging and production: allow deployments from main only and set a required reviewer. (suggested: Hand over T-008 now; a person adds these before any release)
   - Choose one: Hand over T-008 now; a person adds these before any release | A person has added items 1 to 3 to app/infra; check the files, then hand over

Answer: Use your suggested answers.

