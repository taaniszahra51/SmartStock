module "network" {
  source            = "./modules/network"
  project_name      = var.project_name
  availability_zone = var.availability_zone
  admin_cidr        = var.admin_cidr
}

module "load_balancer" {
  source       = "./modules/load_balancer"
  project_name = var.project_name
  ami_id       = data.aws_ami.ubuntu.id
  subnet_id    = module.network.subnet_id
  lb_sg_id     = module.network.lb_sg_id
  key_name     = var.key_name
}

module "backends" {
  source        = "./modules/backends"
  project_name  = var.project_name
  ami_id        = data.aws_ami.ubuntu.id
  subnet_id     = module.network.subnet_id
  backend_sg_id = module.network.backend_sg_id
  key_name      = var.key_name
}
