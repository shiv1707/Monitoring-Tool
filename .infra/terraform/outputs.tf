output "resource_group" {
  value = azurerm_resource_group.rg.name
}

output "web_app_name" {
  value = azurerm_linux_web_app.app.name
}

output "web_app_url" {
  value = azurerm_linux_web_app.app.default_site_hostname
}

output "log_analytics_workspace_customer_id" {
  value = azurerm_log_analytics_workspace.law.customer_id
}
