output "subnet_id" {
  value = aws_subnet.public.id
}

output "lb_sg_id" {
  value = aws_security_group.lb_sg.id
}

output "backend_sg_id" {
  value = aws_security_group.backend_sg.id
}
