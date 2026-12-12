data "aws_availability_zones" "available" { state = "available" }

locals {
  azs  = slice(data.aws_availability_zones.available.names, 0, 2)
  name = "taskflow-${var.environment}"
}

module "network" {
  source   = "./modules/network"
  name     = local.name
  vpc_cidr = var.vpc_cidr
  azs      = local.azs
}

module "rds" {
  source             = "./modules/rds"
  name               = local.name
  vpc_id             = module.network.vpc_id
  private_subnet_ids = module.network.private_subnet_ids
  app_sg_id          = module.ecs.app_sg_id
  instance_class     = var.db_instance_class
  multi_az           = var.db_multi_az
}

module "ecs" {
  source             = "./modules/ecs"
  name               = local.name
  region             = var.region
  vpc_id             = module.network.vpc_id
  public_subnet_ids  = module.network.public_subnet_ids
  private_subnet_ids = module.network.private_subnet_ids
  container_image    = var.container_image
  desired_count      = var.desired_count
  db_secret_arn      = module.rds.master_secret_arn
  db_endpoint        = module.rds.endpoint
}

module "monitoring" {
  source             = "./modules/monitoring"
  name               = local.name
  alert_email        = var.alert_email
  monthly_budget_usd = var.monthly_budget_usd
  alb_arn_suffix     = module.ecs.alb_arn_suffix
  tg_arn_suffix      = module.ecs.tg_arn_suffix
  cluster_name       = module.ecs.cluster_name
  service_name       = module.ecs.service_name
  db_identifier      = module.rds.identifier
}
