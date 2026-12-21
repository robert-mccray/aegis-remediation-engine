provider "azurerm" {
  features {}
}
resource "azurerm_resource_group" "example" {
  name = "rg-vulnerable-data"
  location = "East US"
}
resource "azurerm_storage_account" "example" {
  name = "insecurestorageacc"
  resource_group_name = azurerm_resource_group.example.name
  location = azurerm_resource_group.example.location
  account_tier = "Standard"
  account_replication_type = "LRS"
  allow_nested_items_to_be_public = false
  https_traffic_only_enabled = true
}
