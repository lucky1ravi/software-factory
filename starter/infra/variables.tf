variable "product" {
  description = "Short name used for every resource, in small letters."
  type        = string
  default     = "product"
  validation {
    condition     = can(regex("^[a-z][a-z0-9-]{1,20}$", var.product))
    error_message = "Use 2 to 21 small letters, numbers or hyphens."
  }
}

variable "environment" {
  description = "staging or production."
  type        = string
  validation {
    condition     = contains(["staging", "production"], var.environment)
    error_message = "environment is staging or production."
  }
}

variable "region" {
  type    = string
  default = "ap-south-1"
}

variable "image_tag" {
  description = "The version to run. The release workflow sets it."
  type        = string
  default     = "none"
}

variable "task_cpu" {
  type    = number
  default = 512
}

variable "task_memory" {
  type    = number
  default = 1024
}

variable "task_count" {
  description = "Copies of the app. 2 or more keeps it up while one zone fails."
  type        = number
  default     = 1
}

variable "db_class" {
  type    = string
  default = "db.t4g.micro"
}

variable "first_company" {
  type    = string
  default = "My company"
}

variable "first_admin_email" {
  type = string
}

variable "alarm_email" {
  description = "Gets a mail when the app fails."
  type        = string
}

variable "github_subject" {
  description = <<-TEXT
    How GitHub names this product's repository when it asks AWS for access. Only it may
    release. Get it with: gh api repos/OWNER/NAME/actions/oidc/customization/sub
    and copy sub_claim_prefix. For newer repositories it carries numbers, such as
    repo:owner@123/name@456; for older ones it is repo:owner/name.
  TEXT
  type        = string
  validation {
    condition     = can(regex("^repo:[^/*]+/[^:*]+$", var.github_subject))
    error_message = "Copy sub_claim_prefix: it starts with repo: and has no * in it."
  }
}

variable "web_firewall" {
  description = "Blocks common attacks and floods before they reach the app. Costs about US$9 a month."
  type        = bool
  default     = true
}
