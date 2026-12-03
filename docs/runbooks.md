# Operational runbooks

All diagnostic commands below require an authorized live environment; replace every placeholder. Use read-only operations first and follow change control for recovery. Record timestamps, affected prefixes and evidence. Commands are examples and require the relevant CLI modules and permissions.

## ExpressRoute or Direct Connect failure

**Objective/symptoms:** Restore dedicated connectivity when circuit alarms or traffic loss occur. **Prerequisites:** circuit and connection identifiers, provider contacts. Check `az network express-route show --resource-group <resource-group> --name <circuit>` and `aws directconnect describe-connections --connection-id <connection-id>`. Expect provisioned/available circuits and established BGP. Check carrier optical and cross-connect status, compare primary/secondary paths and received prefixes. Recovery: engage provider and restore the failed link; rollback temporary routing changes after observing stability. Escalate if both paths fail or provider SLA is exceeded.

## BGP sessions and VPN failover

**Objective/symptoms:** Restore route exchange and validate backup on missing routes or tunnel alarms. **Prerequisites:** peer inventory and approved test window. Check router BGP neighbor summaries, advertised/received routes, ASNs and prefix filters; run `aws ec2 describe-vpn-connections --vpn-connection-ids <vpn-id>` and `az network vnet-gateway list-bgp-peer-status --resource-group <resource-group> --name <gateway>`. Expect established sessions and only approved prefixes. Under an approved DR plan withdraw a primary route, verify traffic and return path through backup, then restore the primary advertisement and verify convergence. Roll back route policy changes if the test fails; escalate persistent BGP mismatch to network and carrier teams.

## Private endpoint and DNS

**Objective/symptoms:** Resolve private Storage access when the endpoint is unreachable or returns a public address. **Prerequisites:** FQDN, resolver inbound IP, routes and endpoint resource. Run `Resolve-DnsName <storage-account>.blob.core.windows.net -Server <onprem-dns-ip>` and `Test-NetConnection <storage-account>.blob.core.windows.net -Port 443`; inspect `az network private-endpoint show --resource-group <resource-group> --name <endpoint>`. Expect an approved endpoint, private address, correct zone link and reachable TCP 443. Compare resolution through the resolver inbound IP, inspect forwarding and routing, then correct only the faulty link or forwarder under change control. Restore previous DNS settings if resolution regresses; escalate to DNS/network owners if the inbound resolver or path is unavailable.

## Identity and access

**Objective/symptoms:** Restore legitimate access without weakening policy. **Prerequisites:** user, sign-in timestamp and authorized Entra/AWS administrators. Review Entra sign-in logs, Conditional Access report-only results, group membership, provisioning status and IAM Identity Center assignments. For AWS identity context run `aws sts get-caller-identity` with an approved temporary session. Expect the intended federated principal and permission set. Correct group/provisioning issues through approved change; use controlled emergency access only under the emergency procedure. Roll back a policy change that caused impact and escalate suspected compromise to security.

## Disaster recovery test matrix

| Scenario | Expected result | Status |
| --- | --- | --- |
| Dedicated path withdrawn | VPN carries approved prefixes and return traffic | Not executed |
| One VPN tunnel unavailable | Remaining tunnel carries traffic | Not executed |
| Resolver or forwarder unavailable | Alert fires; documented DNS recovery restores service | Not executed |
| Federated sign-in failure | Controlled emergency access works and is audited | Not executed |

Before a test, approve the scope, rollback plan, observers and success thresholds. Capture baseline routing and application health. Afterward restore primary routing, confirm both directions and DNS, retain evidence, and track remediation. Escalate any unintended production impact immediately.
