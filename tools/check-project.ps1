[CmdletBinding()]
param(
    [string]$Root = (Get-Location).Path,
    [string]$Manifest = 'control/projects.json',
    [switch]$SkipOpenSpecValidation,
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
$Arguments = @($Tool, 'status', '--root', $Root, '--manifest', $Manifest)
if ($SkipOpenSpecValidation) { $Arguments += '--skip-openspec-validation' }
if ($Json) { $Arguments += '--json' }
& $Python.Source @Arguments
exit $LASTEXITCODE
