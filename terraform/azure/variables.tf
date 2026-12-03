variable "subscription_id" {
  type = string
}

variable "resource_group_name" {
  type = string
}

variable "location" {
  type = string
}

variable "hub_cidr" {
  type = string
}

variable "spoke_cidr" {
  type = string
}

variable "gateway_subnet_cidr" {
  type = string
}

variable "resolver_subnet_cidr" {
  type = string
}

variable "endpoint_subnet_cidr" {
  type = string
}

variable "expressroute_gateway_sku" {
  type = string
}

variable "vpn_gateway_sku" {
  type = string
}

variable "er_provider_name" {
  type = string
}

variable "er_peering_location" {
  type = string
}

variable "er_bandwidth_mbps" {
  type = number
}

variable "onprem_asn" {
  type = number
}

variable "er_primary_peer_prefix" {
  type = string
}

variable "er_secondary_peer_prefix" {
  type = string
}

variable "er_vlan_id" {
  type = number
}

variable "onprem_vpn_public_ip" {
  type = string
}

variable "onprem_bgp_peer_ip" {
  type = string
}

variable "storage_account_name" {
  type = string
}

variable "vpn_shared_key" {
  type      = string
  sensitive = true
}
