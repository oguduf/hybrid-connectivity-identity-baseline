variable "region" { type = string }
variable "vpc_cidr" { type = string }
variable "onprem_cidr" { type = string }
variable "private_subnets" { type = map(object({ cidr = string, az = string })) }
variable "tgw_asn" { type = number }
variable "dx_asn" { type = number }
variable "onprem_asn" { type = number }
variable "onprem_vpn_public_ip" { type = string }
variable "trust_policy_json" { type = string }
