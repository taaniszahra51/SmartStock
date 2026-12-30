output "lb_public_ip" {
  value = module.load_balancer.public_ip
}

output "lb_private_ip" {
  value = module.load_balancer.private_ip
}

output "stable_private_ips" {
  value = module.backends.stable_private_ips
}

output "canary_private_ips" {
  value = module.backends.canary_private_ips
}

output "ansible_inventory" {
  description = "Ready-to-use Ansible INI inventory"
  value       = <<-EOT
    [load_balancer]
    ${module.load_balancer.public_ip} ansible_user=ubuntu

    [stable]
    %{for name, ip in module.backends.all_public_ips~}
    %{if startswith(name, "stable")~}
    ${ip} ansible_user=ubuntu private_ip=${module.backends.stable_private_ips[tonumber(split("-", name)[1]) - 1]}
    %{endif~}
    %{endfor~}

    [canary]
    %{for name, ip in module.backends.all_public_ips~}
    %{if startswith(name, "canary")~}
    ${ip} ansible_user=ubuntu private_ip=${module.backends.canary_private_ips[0]}
    %{endif~}
    %{endfor~}
  EOT
}
