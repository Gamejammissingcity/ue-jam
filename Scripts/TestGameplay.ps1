param([string]$EngineRoot = 'D:\UE\UE_5.8')
$ErrorActionPreference = 'Stop'
$root = Split-Path $PSScriptRoot -Parent
$version = Get-Content (Join-Path $EngineRoot 'Engine\Build\Build.version') -Raw | ConvertFrom-Json
if ("$($version.MajorVersion).$($version.MinorVersion).$($version.PatchVersion)" -ne '5.8.4') { throw '需要 UE 5.8.4。' }
$editor = Join-Path $EngineRoot 'Engine\Binaries\Win64\UnrealEditor-Cmd.exe'
$project = Join-Path $root 'MissingWaterCity.uproject'
$env:UE_LocalDataCachePath = Join-Path $root 'DerivedDataCache'
[Environment]::SetEnvironmentVariable('UE-LocalDataCachePath', $env:UE_LocalDataCachePath, 'Process')
[Environment]::SetEnvironmentVariable('UE-ZenDataPath', (Join-Path $root 'DerivedDataCache\Zen'), 'Process')
New-Item -ItemType Directory -Force (Join-Path $root 'Artifacts') | Out-Null
$stateLog = Join-Path $root 'Artifacts\quest-test.log'
& $editor $project -run=pythonscript "-script=$PSScriptRoot\TestQuestManager.py" -unattended -NullRHI -nosound -nop4 -SCCProvider=None '-DisablePlugins=Anchorpoint,FabLauncher' "-abslog=$stateLog"
$stateText = Get-Content -LiteralPath $stateLog -Raw
if ($LASTEXITCODE -ne 0 -or $stateText -notmatch 'JAM_QUEST_TESTS_OK' -or $stateText -match 'LogScript: Error|LogBlueprint: Error|LogPython: Error') { throw "任务状态验证失败：$stateLog" }
$runtimeLog = Join-Path $root 'Artifacts\gameplay-runtime.log'
$arguments = '"{0}" /Game/Jam/Gameplay/L_GameplayRuntimeTest -game -NullRHI -unattended -nosound -nop4 -SCCProvider=None -DisablePlugins=Anchorpoint,FabLauncher -abslog="{1}"' -f $project, $runtimeLog
$process = Start-Process -FilePath $editor -ArgumentList $arguments -WindowStyle Hidden -PassThru
$finished = $process.WaitForExit(120000)
if (-not $finished) { $process.Kill(); throw "运行时验证超时：$runtimeLog" }
$runtimeText = Get-Content -LiteralPath $runtimeLog -Raw
if ($process.ExitCode -ne 0 -or $runtimeText -notmatch 'JAM_GAMEPLAY_RUNTIME_OK' -or $runtimeText -match 'JAM_FAIL|JAM_GAMEPLAY_RUNTIME_FAILED|LogScript: Error|LogBlueprint: Error|Fatal error|Assertion failed') { throw "运行时验证失败：$runtimeLog" }
Write-Host '任务条件、磁盘存档、水镜、机关事件与镜头区域验证通过。'
