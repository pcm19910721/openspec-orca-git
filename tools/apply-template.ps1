[CmdletBinding()]
param(
    [Parameter(Mandatory = $true)][string]$TargetPath,
    [Parameter(Mandatory = $true)][string]$ProjectName,
    [switch]$DryRun,
    [switch]$Overwrite,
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
$Arguments = @($Tool, 'apply', '--target', $TargetPath, '--project-name', $ProjectName)
if ($DryRun) { $Arguments += '--dry-run' }
if ($Overwrite) { $Arguments += '--overwrite' }
if ($Json) { $Arguments += '--json' }
& $Python.Source @Arguments
exit $LASTEXITCODE
