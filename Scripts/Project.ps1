param(
    [ValidateSet('Open', 'Bootstrap', 'Validate', 'Package')]
    [string]$Action = 'Open',
    [string]$EngineRoot = 'C:\Program Files\Epic Games\UE_5.8'
)
$ErrorActionPreference = 'Stop'
$projectRoot = Split-Path $PSScriptRoot -Parent
$projectFile = Join-Path $projectRoot 'JamGame.uproject'
$version = Get-Content (Join-Path $EngineRoot 'Engine\Build\Build.version') -Raw | ConvertFrom-Json
if ("$($version.MajorVersion).$($version.MinorVersion).$($version.PatchVersion)" -ne '5.8.4') {
    throw 'This project requires UE 5.8.4. Pass -EngineRoot with the correct installation.'
}
# Large local caches follow the project disk. These process variables do not change other projects.
$env:UE_LocalDataCachePath = Join-Path $projectRoot 'DerivedDataCache'
[Environment]::SetEnvironmentVariable('UE-LocalDataCachePath', $env:UE_LocalDataCachePath, 'Process')
[Environment]::SetEnvironmentVariable('UE-ZenDataPath', (Join-Path $projectRoot 'DerivedDataCache\Zen'), 'Process')
$env:UBA_ROOT = Join-Path $projectRoot 'Artifacts\UBA'
New-Item -ItemType Directory -Force (Join-Path $projectRoot 'Artifacts') | Out-Null
if ($Action -eq 'Open') {
    Start-Process -FilePath (Join-Path $EngineRoot 'Engine\Binaries\Win64\UnrealEditor.exe') -ArgumentList ('"{0}" -SCCProvider=Anchorpoint' -f $projectFile)
    return
}
if ($Action -eq 'Package') {
    & (Join-Path $EngineRoot 'Engine\Build\BatchFiles\RunUAT.bat') BuildCookRun "-project=$projectFile" -noP4 -platform=Win64 -clientconfig=Development -build -cook -stage -pak -archive "-archivedirectory=$projectRoot\Releases" -utf8output
    if ($LASTEXITCODE -ne 0) { throw "Packaging failed: $LASTEXITCODE" }
    return
}
$scriptName = if ($Action -eq 'Bootstrap') { 'BootstrapContent.py' } else { 'ValidateContent.py' }
$log = Join-Path $projectRoot "Artifacts\$Action.log"
& (Join-Path $EngineRoot 'Engine\Binaries\Win64\UnrealEditor-Cmd.exe') $projectFile -run=pythonscript "-script=$PSScriptRoot\$scriptName" -unattended -NullRHI -nosound -nop4 -SCCProvider=None -stdout "-abslog=$log"
if ($LASTEXITCODE -ne 0) { throw "$Action failed: $LASTEXITCODE. See $log" }
$marker = if ($Action -eq 'Bootstrap') { 'JAM_BOOTSTRAP_OK' } else { 'JAM_VALIDATE_OK' }
if (-not (Select-String -LiteralPath $log -Pattern $marker -Quiet)) { throw "Missing success marker. See $log" }
