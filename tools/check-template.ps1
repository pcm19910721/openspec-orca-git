[CmdletBinding()]
param(
    [string]$Root = (Get-Location).Path,
    [string]$Manifest = 'control/projects.json',
    [switch]$SkipOpenSpecValidation,
    [switch]$Json
)

$Arguments = @('-Root', $Root, '-Manifest', $Manifest)
if ($SkipOpenSpecValidation) { $Arguments += '-SkipOpenSpecValidation' }
if ($Json) { $Arguments += '-Json' }
& (Join-Path $PSScriptRoot 'check-project.ps1') @Arguments
exit $LASTEXITCODE
