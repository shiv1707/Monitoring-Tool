variable "prefix" {
  type    = string
  default = "aiops"
  description = "Prefix for resource names"
}

variable "location" {
  type    = string
  default = "eastus"
}

variable "resource_group_name" {
  type    = string
  default = "${var.prefix}-rg"
}

variable "app_service_plan_sku" {
  type    = string
  default = "B1"
}
