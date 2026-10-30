param([string]$EngineRoot = 'D:\UE\UE_5.8')
$ErrorActionPreference = 'Stop'
$root = Split-Path $PSScriptRoot -Parent
$version = Get-Content (Join-Path $EngineRoot 'Engine\Build\Build.version') -Raw | ConvertFrom-Json
if ("$($version.MajorVersion).$($version.MinorVersion).$($version.PatchVersion)" -ne '5.8.4') { throw 'UE 5.8.4 required.' }
$editor = Join-Path $EngineRoot 'Engine\Binaries\Win64\UnrealEditor-Cmd.exe'
$project = Join-Path $root 'MissingWaterCity.uproject'
$env:UE_LocalDataCachePath = Join-Path $root 'DerivedDataCache'
[Environment]::SetEnvironmentVariable('UE-LocalDataCachePath', $env:UE_LocalDataCachePath, 'Process')
[Environment]::SetEnvironmentVariable('UE-ZenDataPath', (Join-Path $root 'DerivedDataCache\Zen'), 'Process')
New-Item -ItemType Directory -Force (Join-Path $root 'Artifacts') | Out-Null
$assetLog = Join-Path $root 'Artifacts\prototype-assets.log'
& $editor $project -run=pythonscript "-script=$PSScriptRoot\TestDayThreeContent.py" -unattended -NullRHI -nosound -nop4 -SCCProvider=None '-DisablePlugins=Anchorpoint,FabLauncher' "-abslog=$assetLog"
if ($LASTEXITCODE -ne 0 -or -not (Select-String -LiteralPath $assetLog -Pattern 'JAM_DAY3_TESTS_OK' -Quiet)) { throw "Asset tests failed: $assetLog" }
$runtimeLog = Join-Path $root 'Artifacts\prototype-runtime.log'
$arguments = '"{0}" /Game/Jam/Prototype/L_RuntimeSmokeTest -game -NullRHI -unattended -nosound -nop4 -SCCProvider=None -DisablePlugins=Anchorpoint,FabLauncher -abslog="{1}"' -f $project, $runtimeLog
$process = Start-Process -FilePath $editor -ArgumentList $arguments -WindowStyle Hidden -PassThru
$finished = $process.WaitForExit(120000)
if (-not $finished) { $process.Kill(); throw "Runtime tests timed out: $runtimeLog" }
$logText = Get-Content -LiteralPath $runtimeLog -Raw
if ($logText -notmatch 'JAM_RUNTIME_TESTS_OK' -or $logText -match 'JAM_FAIL|LogScript: Error|LogBlueprint: Error|Fatal error|Assertion failed') { throw "Runtime tests failed: $runtimeLog" }
Write-Host 'Prototype assets and gameplay regression passed.'
