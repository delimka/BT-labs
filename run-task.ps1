param(
    [Parameter(Mandatory = $true)][string]$Task,
    [ValidateSet('claude', 'codex')][string]$Start = 'claude',
    [string[]]$WriteDir = @(),
    [string]$VerifyManifest,
    [string]$VerifyRoot,
    [switch]$DryRun,
    [switch]$CheckEvidence
)

$launcher = Join-Path $PSScriptRoot '.agents/skills/agent-handoff/scripts/run_task.ps1'
if (-not (Test-Path -LiteralPath $launcher)) {
    throw 'Install the private agent-handoff skill into .agents/skills/agent-handoff first.'
}
# Trusted checks: keep the manifest outside this repository and every -WriteDir (see
# docs/engineering/verification/). -VerifyRoot names the product repository the checks cover.
$verification = @{}
if ($VerifyManifest) { $verification.VerifyManifest = $VerifyManifest }
if ($VerifyRoot) { $verification.VerifyRoot = $VerifyRoot }
& $launcher -Task $Task -Workspace $PSScriptRoot -Start $Start -WriteDir $WriteDir -DryRun:$DryRun `
    -CheckEvidence:$CheckEvidence @verification
exit $LASTEXITCODE
