param(
    [string]$EngineRoot = 'D:\UE\UE_5.7',
    [ValidatePattern('^[A-Za-z0-9_-]+$')]
    [string]$BuildName = 'BuiltGitPlugin'
)
$ErrorActionPreference = 'Stop'
$projectRoot = Split-Path $PSScriptRoot -Parent
$env:UBA_ROOT = Join-Path $projectRoot 'Artifacts\UBA'
$revision = '30402ac4cdd9f8d9369c948ea4f3b9f5be9bc313'
$downloadRoot = Join-Path $projectRoot 'Artifacts\PluginSource'
$zip = Join-Path $projectRoot 'Artifacts\UEGitPlugin.zip'
$sourceRoot = Join-Path $downloadRoot "UEGitPlugin-$revision"
$output = Join-Path $projectRoot "Artifacts\$BuildName"
$version = Get-Content (Join-Path $EngineRoot 'Engine\Build\Build.version') -Raw | ConvertFrom-Json
if ("$($version.MajorVersion).$($version.MinorVersion).$($version.PatchVersion)" -ne '5.7.4') { throw 'UE 5.7.4 required' }
if (Test-Path (Join-Path $projectRoot 'Plugins\UEGitPlugin')) { throw 'Project plugin already exists; review it before replacing.' }
if (Test-Path $output) { throw 'Build output already exists; preserve/review it before rebuilding.' }
New-Item -ItemType Directory -Force $downloadRoot | Out-Null
if (-not (Test-Path (Join-Path $sourceRoot 'GitSourceControl.uplugin'))) {
    # Always finish a fresh download; never trust an interrupted archive.
    Invoke-WebRequest -Uri "https://codeload.github.com/ProjectBorealis/UEGitPlugin/zip/$revision" -OutFile "$zip.partial" -TimeoutSec 120
    Move-Item -LiteralPath "$zip.partial" -Destination $zip -Force
    Expand-Archive -LiteralPath $zip -DestinationPath $downloadRoot -Force
}
& (Join-Path $EngineRoot 'Engine\Build\BatchFiles\RunUAT.bat') BuildPlugin "-Plugin=$sourceRoot\GitSourceControl.uplugin" "-Package=$output" -TargetPlatforms=Win64 -Rocket -utf8output
if ($LASTEXITCODE -ne 0) { throw 'Plugin compilation failed. Project configuration has not been changed.' }
Write-Host "Compiled plugin is in $output. Review the result and license before enabling it for the team."
