variable "project_name" {
  type    = string
  default = "project5-canary"
}

variable "aws_region" {
  type    = string
  default = "us-east-1"
}

variable "availability_zone" {
  type    = string
  default = "us-east-1a"
}

variable "admin_cidr" {
  type        = string
  description = "Your public IP in CIDR format (e.g. 203.0.113.10/32) for SSH access"
}

variable "key_name" {
  type        = string
  description = "Existing AWS EC2 key pair name"
}

variable "deployment_mode" {
  type    = string
  default = "canary"

  validation {
    condition     = contains(["stable", "canary", "promoted"], var.deployment_mode)
    error_message = "deployment_mode must be one of: stable, canary, or promoted."
  }
}

variable "canary_weight" {
  type    = number
  default = 1

  validation {
    condition     = var.canary_weight >= 0 && var.canary_weight <= 10 && floor(var.canary_weight) == var.canary_weight
    error_message = "canary_weight must be an integer between 0 and 10."
  }
}
