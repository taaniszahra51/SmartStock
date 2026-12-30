variable "project_name" { type = string }
variable "ami_id" { type = string }
variable "instance_type" {
  type    = string
  default = "t3.micro"
}
variable "subnet_id" { type = string }
variable "backend_sg_id" { type = string }
variable "key_name" { type = string }

variable "backend_instances" {
  type = map(object({
    role    = string
    version = string
  }))
  default = {
    stable-1 = { role = "stable", version = "v1" }
    stable-2 = { role = "stable", version = "v1" }
    canary-1 = { role = "canary", version = "v1" }
  }
}
