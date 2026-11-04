param(
    [string]$EngineRoot = 'D:/UE/UE_5.8',
    [switch]$Test,
    [switch]$Audit,
    [switch]$Chain
)
$ErrorActionPreference='Stop'
$projectRoot=Split-Path $PSScriptRoot -Parent
[Environment]::SetEnvironmentVariable('UE-LocalDataCachePath',(Join-Path $projectRoot 'DerivedDataCache'),'Process')
[Environment]::SetEnvironmentVariable('UE-ZenDataPath',(Join-Path $projectRoot 'DerivedDataCache/Zen'),'Process')
$project=Join-Path $projectRoot 'MissingWaterCity.uproject'
$map='/Game/WaterMirrorTown/Levels/L3/L3_MemoryMaze'
if(!$Test -and !$Audit -and !$Chain){
    & (Join-Path $EngineRoot 'Engine/Binaries/Win64/UnrealEditor.exe') $project $map
    exit $LASTEXITCODE
}
$output=Join-Path $projectRoot 'Saved/WaterMirrorBuild'
New-Item -ItemType Directory -Force -Path $output | Out-Null
$result=Join-Path $output 'runtime-tests.txt'
if(Test-Path -LiteralPath $result){Copy-Item -LiteralPath $result -Destination (Join-Path $output ('previous-L3-'+(Get-Date -Format yyyyMMdd_HHmmss)+'.txt'))}
Set-Content -LiteralPath $result -Value ''
[string[]]$testArguments=@('-WMTestL3')
$mode='L3_FULL_ROUTE'
if($Audit){$testArguments+= '-WML3Audit';$mode='L3_SOFTLOCK_AUDIT'}
if($Chain){$testArguments+='-WMTestL3Chain';$map='/Game/WaterMirrorTown/Levels/L2/L2_Apothecary';$mode='L3_FROM_L2_EXIT'}
& (Join-Path $EngineRoot 'Engine/Binaries/Win64/UnrealEditor-Cmd.exe') $project $map -game @testArguments -RenderOffscreen -ResX=1280 -ResY=720 -windowed -nosound -unattended -NoLiveCoding '-ExecCmds=t.MaxFPS 60' "-abslog=$output/$mode.log"
$gameExit=$LASTEXITCODE
$text=Get-Content -LiteralPath $result -Raw
Copy-Item -LiteralPath $result -Destination (Join-Path $output ($mode+'.txt'))
$expected=if($Audit){'L3_SOFTLOCK_AUDIT_COMPLETE'}else{'L3_FULL_ROUTE_COMPLETE'}
if($gameExit -ne 0 -or $text -match '(?m)^FAIL' -or $text -notmatch $expected){throw "L3 test failed; inspect $output/$mode.txt"}
Write-Output "$mode passed."
