provider "azurerm" {
  features {}
}

resource "azurerm_resource_group" "example" {
  name        = "rg-vulnerable-data"
  location    = "East US"
}

resource "azurerm_storage_account" "example" {
  name                     = "insecurestorageacc"
  resource_group_name      = azurerm_resource_group.example.name
  location                 = azurerm_resource_group.example.location
  account_tier             = "Standard"
  account_replication_type = "LRS"

  default_access_policy = azurerm_storage_account_default_access_policy.enable_https_traffic_only(true)
}

resource "azurerm_storage_account_default_access_policy" "example" {
  storage_account_name = azurerm_storage_account.example.name
  enable_https_traffic_only = true
}