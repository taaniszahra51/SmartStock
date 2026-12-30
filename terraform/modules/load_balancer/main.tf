resource "aws_instance" "lb" {
  ami                         = var.ami_id
  instance_type               = var.instance_type
  subnet_id                   = var.subnet_id
  vpc_security_group_ids      = [var.lb_sg_id]
  key_name                    = var.key_name
  associate_public_ip_address = true

  tags = {
    Name    = "${var.project_name}-nginx-lb"
    Project = var.project_name
    Role    = "load_balancer"
    Version = "lb"
  }
}
