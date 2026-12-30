output "stable_private_ips" {
  value = [
    for k, inst in aws_instance.backend : inst.private_ip
    if var.backend_instances[k].role == "stable"
  ]
}

output "canary_private_ips" {
  value = [
    for k, inst in aws_instance.backend : inst.private_ip
    if var.backend_instances[k].role == "canary"
  ]
}

output "all_public_ips" {
  value = { for k, inst in aws_instance.backend : k => inst.public_ip }
}
