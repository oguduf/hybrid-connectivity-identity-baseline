"""Validate simulated hybrid network configuration without cloud access."""
import argparse
import ipaddress
import json
import sys
from itertools import combinations


def validate(data):
    errors = []
    networks = {}
    for key in ("onprem", "azure_hub", "azure_spoke", "aws_vpc"):
        try:
            networks[key] = ipaddress.ip_network(data.get("networks", {}).get(key, ""), strict=True)
        except ValueError:
            errors.append(f"Invalid or missing CIDR: {key}")
    for (a, left), (b, right) in combinations(networks.items(), 2):
        if left.version == right.version and left.overlaps(right):
            errors.append(f"Overlapping networks: {a} and {b}")
    asns = data.get("asn", {})
    for key in ("onprem", "azure_vpn", "aws_tgw", "aws_dx_gateway"):
        value = asns.get(key)
        if not isinstance(value, int) or isinstance(value, bool) or not (64512 <= value <= 65534 or 4200000000 <= value <= 4294967294):
            errors.append(f"Invalid private ASN: {key}")
    if asns.get("azure_vpn") != 65515:
        errors.append("Azure VPN coexistence ASN must be 65515")
    if asns.get("aws_tgw") == asns.get("aws_dx_gateway"):
        errors.append("AWS TGW and Direct Connect gateway ASNs must differ")
    for key in ("primary", "backup"):
        if not data.get("connectivity", {}).get(key): errors.append(f"Missing connectivity: {key}")
    routing = data.get("routing", {})
    for key in ("advertised_prefixes", "filter_policy", "preference"):
        if not routing.get(key): errors.append(f"Missing routing field: {key}")
    for cidr in routing.get("advertised_prefixes", []):
        try: ipaddress.ip_network(cidr, strict=True)
        except ValueError: errors.append(f"Invalid advertised prefix: {cidr}")
    return errors


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("path", nargs="?", default="examples/network.json")
    args = parser.parse_args()
    try:
        with open(args.path, encoding="utf-8") as stream: errors = validate(json.load(stream))
    except (OSError, ValueError, TypeError) as exc:
        print(f"Network validation error: {exc}", file=sys.stderr); return 1
    for error in errors: print(f"ERROR: {error}")
    if not errors: print("Network configuration valid")
    return int(bool(errors))

if __name__ == "__main__": sys.exit(main())
