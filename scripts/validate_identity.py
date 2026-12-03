"""Validate example identity policy and limited IAM policy checks."""
import argparse
import json
import sys

SAFE_WILDCARD_RESOURCE_ACTIONS = {"ec2:DescribeVpcs", "ec2:DescribeSubnets", "ec2:DescribeTransitGateways", "ec2:DescribeTransitGatewayRouteTables", "ec2:DescribeVpnConnections"}


def validate(data):
    errors = []
    policies = data.get("policies", [])
    required = {"Require MFA": "mfa", "Block legacy authentication": "block", "Admin access controls": "mfa"}
    for name, grant in required.items():
        policy = next((item for item in policies if item.get("name") == name), None)
        if not policy:
            errors.append(f"Missing Conditional Access policy: {name}"); continue
        if policy.get("grant") != grant: errors.append(f"Incorrect grant for {name}")
        if policy.get("exclude_emergency_accounts") is not True: errors.append(f"Missing emergency exclusion: {name}")
        if policy.get("state") != "enabledForReportingButNotEnforced": errors.append(f"Not in report-only mode: {name}")
        if not policy.get("targets"): errors.append(f"Missing targets: {name}")
    policy = data.get("iam_policy", {})
    statements = policy.get("Statement", [])
    if policy.get("Version") != "2012-10-17" or not isinstance(statements, list) or not statements: errors.append("Invalid IAM policy structure")
    for statement in statements if isinstance(statements, list) else []:
        if statement.get("Effect") not in {"Allow", "Deny"} or not statement.get("Action") or not statement.get("Resource"):
            errors.append("Invalid IAM statement"); continue
        actions = statement["Action"] if isinstance(statement["Action"], list) else [statement["Action"]]
        resources = statement["Resource"] if isinstance(statement["Resource"], list) else [statement["Resource"]]
        if statement["Effect"] == "Allow" and any("*" in action for action in actions): errors.append("Wildcard IAM action")
        if statement["Effect"] == "Allow" and "*" in resources and any(a not in SAFE_WILDCARD_RESOURCE_ACTIONS for a in actions): errors.append("Unscoped IAM resource for action")
    return errors


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("path", nargs="?", default="examples/identity.json")
    args = parser.parse_args()
    try:
        with open(args.path, encoding="utf-8") as stream: errors = validate(json.load(stream))
    except (OSError, ValueError, TypeError) as exc:
        print(f"Identity validation error: {exc}", file=sys.stderr); return 1
    for error in errors: print(f"ERROR: {error}")
    if not errors: print("Identity configuration valid")
    return int(bool(errors))

if __name__ == "__main__": sys.exit(main())
