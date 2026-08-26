[CmdletBinding()]
param(
    [string]$Root = (Get-Location).Path,
    [Parameter(Mandatory = $true)][string]$ProjectName,
    [string]$ProjectId,
    [switch]$DryRun,
    [switch]$Json
)

$ErrorActionPreference = 'Stop'
$env:PYTHONUTF8 = '1'
[Console]::OutputEncoding = [System.Text.UTF8Encoding]::new()
$Python = Get-Command python -ErrorAction SilentlyContinue
if (-not $Python) {
    throw 'Python 3 was not found. Install it or configure the python command.'
}

$Tool = Join-Path $PSScriptRoot 'project_template.py'
$Arguments = @($Tool, 'initialize', '--root', $Root, '--project-name', $ProjectName)
if ($ProjectId) { $Arguments += @('--project-id', $ProjectId) }
if ($DryRun) { $Arguments += '--dry-run' }
if ($Json) { $Arguments += '--json' }
& $Python.Source @Arguments
exit $LASTEXITCODE
