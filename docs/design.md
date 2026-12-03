# Hybrid connectivity and identity design

## Azure hub and spoke

```mermaid
flowchart LR
  ER[ExpressRoute] --> H[Hub gateway subnet]
  VPN[IPsec VPN] --> H
  H -->|peering and gateway transit| S[Spoke]
  S --> P[Storage private endpoint]
  DNS[On-prem DNS] -->|conditional forwarder| R[Resolver inbound in hub]
  R --> Z[Private DNS zone linked to hub and spoke]
  Z --> P
```

A provider provisions ExpressRoute after receiving the service key. Private peering uses provider-coordinated VLAN, ASN and peer subnets. Coexistence requires supported gateway SKUs, a route-based VPN gateway, a GatewaySubnet of /27 or larger, and Azure VPN ASN 65515. See [Microsoft coexistence guidance](https://learn.microsoft.com/en-us/azure/expressroute/expressroute-howto-coexist-resource-manager). Do not put an NSG on GatewaySubnet. DNS clients query on-premises DNS, which forwards the Azure private service zone to the resolver inbound IP; the resolver reads the linked private zone. Configure the forwarder outside this reference.

## AWS network and failover

```mermaid
flowchart LR
  O[On-premises BGP routers] -->|redundant dedicated connections and transit VIFs| D[DX gateway]
  O -->|two IPsec tunnels| C[Customer gateway]
  C --> T[Transit Gateway]
  D --> T
  T --> V[VPC attachment in two AZs]
```

Physical circuits and transit VIFs require external connection IDs and are reference only. The Direct Connect gateway advertises the association's allowed prefixes, which are not the same as TGW route propagation. Associate and propagate the DX attachment to the intended TGW route table after confirming the attachment ID; this step is not automated. Consult [AWS Direct Connect gateway association guidance](https://docs.aws.amazon.com/directconnect/latest/UserGuide/direct-connect-transit-gateways.html). Filter prefixes in both directions; do not assume private VIFs and VPN automatically provide cloud-to-cloud transit. One customer gateway and VPN connection is not full device/site redundancy. Validate actual AWS route precedence, failover convergence, return routing and failure domains with controlled DR tests.

## Identity

```mermaid
flowchart LR
 U[User] --> E[Entra authentication / MFA / Conditional Access]
 E -->|SAML| I[AWS IAM Identity Center]
 E -->|SCIM users and groups| I
 I --> P[Permission set]
 P --> R[Short-lived AWS role credentials]
```

Grant access through groups and permission sets. Exclude monitored emergency accounts from applicable policies, protect those accounts separately, and test report-only results before enforcement. The included PowerShell script previews one MFA policy; legacy and admin controls are examples of intent, not deployed Graph policies. Least-privilege IAM describe APIs need `Resource: *` when AWS does not support resource-level restriction; this is not authorization to use wildcard actions.

## Routing, reliability and operations

The example networks are 10.0.0.0/16 on-premises, 10.10.0.0/16 hub, 10.20.0.0/16 spoke and 10.30.0.0/16 AWS. Use separate prefix allowlists per neighbor and reject unexpected default routes. Prefer dedicated paths through on-premises local preference; AWS and Azure each make their own route selection, so verify both directions. BGP failure detection, path selection, tunnel convergence, MTU and asymmetric flows must be tested. Monitor circuit status, BGP sessions, tunnel state, route counts, DNS failure rates and Entra sign-in logs. Escalate to the carrier when physical service fails and to the cloud/network team for route or policy faults.
