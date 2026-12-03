# Hybrid Connectivity & Identity Baseline

A code-only reference for connecting a corporate data center to Azure and AWS, with centralized identity and private access to an Azure Storage endpoint. Dedicated connectivity is the intended primary path; BGP IPsec VPN provides backup. The examples use fictional addresses and do not provision resources.

## Business problem and architecture

Enterprises need private, resilient connectivity and a consistent identity control plane without unintentionally turning their data center into a transit path between cloud environments.

```mermaid
flowchart LR
  U[Users] --> E[Microsoft Entra ID]
  E -->|SAML and SCIM| I[AWS IAM Identity Center]
  O[On-premises routers and DNS] -->|ExpressRoute primary / VPN backup| H[Azure hub]
  O -->|Direct Connect primary / VPN backup| T[AWS Transit Gateway]
  H --> S[Azure spoke]
  S --> P[Storage private endpoint]
  O -->|conditional DNS forwarding| R[Azure DNS Private Resolver inbound]
  R --> Z[Private DNS zone]
  T --> V[Private VPC across two AZs]
```

## Repository structure

- `terraform/azure`: hub and spoke, gateway coexistence, private Storage endpoint and inbound DNS resolver.
- `terraform/aws`: private VPC, Transit Gateway, Direct Connect gateway association, VPN and a read-only network role.
- `examples`: simulated CIDRs, policy intent, and vendor-neutral router notes.
- `scripts`: offline network and identity validation and preview-only Graph policy example.
- `tests`: validator tests; `docs`: design and operations runbooks.
- `.github/workflows/ci.yml`: formatting, provider validation, lint and offline tests.

## Network and identity

Azure uses hub and spoke peering with gateway transit. ExpressRoute and VPN coexist on GatewaySubnet; the sample DNS resolver inbound endpoint answers private-zone queries forwarded by on-premises DNS. Public access to Storage is disabled. The sample NSG is deliberately restrictive; private endpoint NSG enforcement depends on subnet network policy settings and must be explicitly designed before relying on the NSG as enforcement.

AWS uses private subnets, Transit Gateway and a Direct Connect gateway association, plus a BGP VPN attachment. Dedicated circuits, physical redundancy, transit VIFs and cross-network routing controls require provider coordination and are not provisioned here. The AWS VPC routing shown handles on-premises traffic; the Direct Connect attachment also needs explicit Transit Gateway route table association and propagation, which is not automated in this reference. Until those are configured and tested the dedicated path is incomplete.

Entra Conditional Access examples describe MFA, legacy authentication blocking and administrative controls in report-only mode. The PowerShell example only previews an MFA policy; creation is deliberately disabled. AWS IAM Identity Center can federate with Entra through SAML and provision users/groups with SCIM. MFA and Conditional Access for federated sign-ins are evaluated at Entra. Map groups to permission sets, limit administrators, use temporary credentials, and protect emergency access accounts. The AWS role needs a real, reviewed trust policy supplied by the operator; no tenant or account IDs are embedded.

## Local validation (PowerShell)

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements-dev.txt
terraform fmt -check -recursive terraform
terraform -chdir=terraform/azure init -backend=false -input=false
terraform -chdir=terraform/azure validate
terraform -chdir=terraform/aws init -backend=false -input=false
terraform -chdir=terraform/aws validate
python -m ruff check scripts tests --select E9,F63,F7,F82
python -m pytest -q
python scripts/validate_network.py
python scripts/validate_identity.py
python -m json.tool examples/network.json
python -m json.tool examples/identity.json
```

Provider initialization downloads providers but does not deploy resources. Validation does not require cloud credentials. Example output below is **simulated**:

```text
Network configuration valid
Identity configuration valid
```

## Deployment prerequisites and limitations

This is a reference, not a live deployment. Provide subscriptions, locations, provider/circuit details, globally unique Storage name, real addresses, tunnel secrets through an approved secret manager, and a reviewed AWS role trust policy. Coordinate ExpressRoute service-key provisioning, private peering and redundant paths with the provider. The gateway subnet must meet coexistence sizing and SKU requirements; use a route-based VPN and the supported default Azure VPN ASN 65515. Direct Connect requires physical links, transit VIFs, routing and customer equipment managed separately. Configure and verify DX attachment route tables, redundant physical paths, route filters, peerings, DNS forwarding, and monitoring before use. VPN configurations include one customer gateway per cloud and do not provide full device-level redundancy by themselves. ExpressRoute private peering and circuit availability depend on provider provisioning. This reference has not been tested against deployed services.

Use non-overlapping address spaces and explicit prefix filters. Prefer dedicated paths using local preference and review AWS and Azure route selection; validate symmetric return paths rather than assuming failover. Disallow unintended Azure-to-AWS transit. DNS forwarding must target the actual resolver inbound IP for the Azure private zone. See [design](docs/design.md) and [runbooks](docs/runbooks.md).

Use encrypted remote state with locking, least-privilege access, separate environments, reviewed plans, approvals, protected CI, monitoring, and regular DR exercises. Terraform state can contain VPN shared keys; use access controls and do not commit state. Terraform manages desired state on repeated runs, but external provisioning and route convergence are asynchronous and require operational verification. Policy validation is a limited static check, not a complete IAM or Conditional Access analyzer.

## Project status

"This repository provides a deployment-ready reference implementation for enterprise hybrid connectivity and identity. Infrastructure definitions and configuration baselines are designed for local and CI validation. No live cloud infrastructure has been provisioned as part of this portfolio project."

The requested status statement is aspirational: the connectivity and identity gaps listed above must be implemented and validated before deployment readiness can be claimed.
