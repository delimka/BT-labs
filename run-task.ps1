param(
    [Parameter(Mandatory = $true)][string]$Task,
    [ValidateSet('claude', 'codex')][string]$Start = 'claude',
    [string[]]$WriteDir = @(),
    [switch]$DryRun
)

$launcher = Join-Path $PSScriptRoot '.agents/skills/agent-handoff/scripts/run_task.ps1'
if (-not (Test-Path -LiteralPath $launcher)) {
    throw 'Install the private agent-handoff skill into .agents/skills/agent-handoff first.'
}
& $launcher -Task $Task -Workspace $PSScriptRoot -Start $Start -WriteDir $WriteDir -DryRun:$DryRun
exit $LASTEXITCODE
