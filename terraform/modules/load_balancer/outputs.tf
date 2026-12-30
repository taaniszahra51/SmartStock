output "public_ip" {
  value = aws_instance.lb.public_ip
}

output "private_ip" {
  value = aws_instance.lb.private_ip
}
