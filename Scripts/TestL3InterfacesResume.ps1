param([string]$EngineRoot='D:/UE/UE_5.8',[switch]$Fountain)
$ErrorActionPreference='Stop'
$root=Split-Path $PSScriptRoot -Parent
[Environment]::SetEnvironmentVariable('UE-LocalDataCachePath',(Join-Path $root 'DerivedDataCache'),'Process')
[Environment]::SetEnvironmentVariable('UE-ZenDataPath',(Join-Path $root 'DerivedDataCache/Zen'),'Process')
$output=Join-Path $root 'Saved/WaterMirrorBuild'
New-Item -ItemType Directory -Path $output -Force | Out-Null
$results=Join-Path $output 'runtime-tests.txt'
Set-Content -LiteralPath $results -Value ''
$scenario=if($Fountain){'FOUNTAIN'}else{'INTERFACE'}
[string[]]$extra=if($Fountain){@('-WML3FountainResume')}else{@()}
$slot='__L3Interfaces_'+[guid]::NewGuid().ToString('N')
foreach($phase in @('Write','Read')){
 & (Join-Path $EngineRoot 'Engine/Binaries/Win64/UnrealEditor-Cmd.exe') (Join-Path $root 'MissingWaterCity.uproject') '/Game/WaterMirrorTown/Levels/L3/L3_MemoryMaze' -game -WMTestL3 -WMCoreSafety -WMResumeChapter=3 @extra "-WMSaveResume$phase" "-WMSaveSlot=$slot" -RenderOffscreen -ResX=1280 -ResY=720 -windowed -nosound -unattended -NoLiveCoding '-ExecCmds=t.MaxFPS 60' "-abslog=$output/L3_${scenario}_RESUME_$phase.log"
 if($LASTEXITCODE -ne 0){throw "L3 resume $phase process failed"}
 $text=Get-Content -LiteralPath $results -Raw
 $marker=if($phase -eq 'Write'){if($Fountain){'L3_FOUNTAIN_SNAPSHOT_WRITTEN'}else{'B_RESUME_SNAPSHOT_WRITTEN'}}else{'L3_FULL_ROUTE_COMPLETE'}
 if($text -match '(?m)^FAIL' -or $text -notmatch $marker){throw "L3 resume $phase checks failed"}
 Copy-Item -LiteralPath $results -Destination (Join-Path $output "L3_${scenario}_RESUME_$phase.txt")
}
if($text -notmatch 'L3_INTERFACE_SNAPSHOT_RESTORED' -or $text -notmatch 'B_RESUME_WORLD_PLAYER_MECHANISMS' -or $text -notmatch 'completion delegate broadcasts once'){throw 'L3 restore/delegate evidence missing'}
if($Fountain -and $text -notmatch 'L3_FOUNTAIN_MID_RISE_RESTORED'){throw 'Mid-rise water restore evidence missing'}
Write-Output "L3_${scenario}_TWO_PROCESS_RESUME_OK slot=$slot"
