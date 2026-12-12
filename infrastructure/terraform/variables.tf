variable "region" {
  type    = string
  default = "eu-west-1"
}
variable "environment" {
  type    = string
  default = "staging"
}
variable "owner" {
  type    = string
  default = "platform-team"
}
variable "cost_centre" {
  type    = string
  default = "engineering"
}
variable "vpc_cidr" {
  type    = string
  default = "10.0.0.0/16"
}
variable "container_image" {
  type        = string
  description = "Full image URI incl. immutable tag, e.g. <acct>.dkr.ecr.eu-west-1.amazonaws.com/taskflow:v1.0.0"
}
variable "desired_count" {
  type    = number
  default = 2
}
variable "db_instance_class" {
  type    = string
  default = "db.t4g.micro"
}
variable "db_multi_az" {
  type    = bool
  default = false
}
variable "monthly_budget_usd" {
  type    = number
  default = 300
}
variable "alert_email" {
  type        = string
  description = "Recipient for budget and CloudWatch alarms"
}
