variable "project_name" {
  type        = string
  description = "Project prefix for resource names and tags"
}

variable "vpc_cidr" {
  type    = string
  default = "10.0.0.0/16"
}

variable "subnet_cidr" {
  type    = string
  default = "10.0.1.0/24"
}

variable "availability_zone" {
  type    = string
  default = "us-east-1a"
}

variable "admin_cidr" {
  type        = string
  description = "Administrator IP CIDR allowed for SSH access"
}
