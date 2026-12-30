variable "project_name" { type = string }
variable "ami_id" { type = string }
variable "instance_type" {
  type    = string
  default = "t3.micro"
}
variable "subnet_id" { type = string }
variable "lb_sg_id" { type = string }
variable "key_name" { type = string }
