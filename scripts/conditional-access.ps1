[CmdletBinding()]
param(
    [Parameter(Mandatory = $true)][string]$TargetGroupId,
    [Parameter(Mandatory = $true)][string]$EmergencyGroupId,
    [switch]$Apply
)
# Supply identifiers for groups in the target tenant; nothing connects by default.
$policy = @{
    displayName = "Baseline - require MFA"
    state = "enabledForReportingButNotEnforced"
    conditions = @{
        users = @{ includeGroups = @($TargetGroupId); excludeGroups = @($EmergencyGroupId) }
        applications = @{ includeApplications = @("All") }
    }
    grantControls = @{ operator = "OR"; builtInControls = @("mfa") }
}
if (-not $Apply) { $policy | ConvertTo-Json -Depth 10; return }
throw "Apply is disabled in this portfolio reference. Review the policy, authenticate separately, and use New-MgIdentityConditionalAccessPolicy under an approved change."
