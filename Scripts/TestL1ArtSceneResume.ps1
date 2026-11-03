param([string]$EngineRoot='C:/Program Files/Epic Games/UE_5.8',[string]$LegacySlot='')
$ErrorActionPreference='Stop'
$root=Split-Path $PSScriptRoot -Parent
$out=Join-Path $root 'Saved/WaterMirrorBuild/L1ArtSceneResume'
New-Item -ItemType Directory -Force -Path $out | Out-Null
$editor=Join-Path $EngineRoot 'Engine/Binaries/Win64/UnrealEditor-Cmd.exe'
$project=Join-Path $root 'MissingWaterCity.uproject'
$map='/Game/WaterMirrorTown/Levels/L1/Tests/L1_ArtIntegration'
$result=Join-Path $root 'Saved/WaterMirrorBuild/runtime-tests.txt'
$slot='__L1ArtSceneResume_'+[guid]::NewGuid().ToString('N')
$report=@()
foreach($phase in @('Write','Read')){
 Set-Content -LiteralPath $result -Value ''
 $log=Join-Path $out ($phase+'.log')
 & $editor $project $map -game -WMTestL1 -WMCoreSafety -WMResumeChapter=1 "-WMSaveResume$phase" "-WMSaveSlot=$slot" -RenderOffscreen -ResX=1280 -ResY=720 -windowed -nosound -unattended -NoLiveCoding '-ExecCmds=t.MaxFPS 60' "-abslog=$log"
 if($LASTEXITCODE -ne 0){throw "Art scene $phase process failed"}
 $text=Get-Content -LiteralPath $result -Raw
 $marker=if($phase -eq 'Write'){'B_RESUME_SNAPSHOT_WRITTEN'}else{'L1_STANDALONE_COMPLETE'}
 if($text -match '(?m)^FAIL' -or $text -notmatch $marker){throw "Art scene $phase verification failed"}
 Copy-Item $result (Join-Path $out ($phase+'.txt'))
 $entry=@{phase=$phase;slot=$slot;passed=$true}
 if($phase -eq 'Read'){
  if($text -notmatch 'B_RESUME_WORLD_PLAYER_MECHANISMS'){throw 'State restore evidence missing'}
  $logs=Get-Content -LiteralPath $log -Raw
  $maps=@([regex]::Matches($logs,'LogLoad: LoadMap: ([^\r\n]+)') | ForEach-Object {$_.Groups[1].Value})
  if($maps.Count -lt 2 -or $maps[-1] -notmatch [regex]::Escape($map)){throw 'Resume did not stay in art scene'}
  $entry.loaded_maps=$maps
 }
 $report+=$entry
}
if($LegacySlot){
 if(!$LegacySlot.StartsWith('__L1ArtAcceptance_')){throw 'Legacy verification only accepts isolated art acceptance slots'}
 $file=Join-Path $root "Saved/SaveGames/$LegacySlot.sav"
 $hash=(Get-FileHash -LiteralPath $file -Algorithm SHA256).Hash
 Set-Content -LiteralPath $result -Value ''
 $log=Join-Path $out 'LegacyRead.log'
 & $editor $project '/Game/WaterMirrorTown/Levels/L1/L1_BrokenBridge' -game -WMTestL1 -WMCoreSafety -WMSaveResumeRead "-WMSaveSlot=$LegacySlot" -RenderOffscreen -ResX=1280 -ResY=720 -windowed -nosound -unattended -NoLiveCoding '-ExecCmds=t.MaxFPS 60' "-abslog=$log"
 if($LASTEXITCODE -ne 0){throw 'Legacy scene process failed'}
 $text=Get-Content -LiteralPath $result -Raw
 if($text -match '(?m)^FAIL' -or $text -notmatch 'B_RESUME_WORLD_PLAYER_MECHANISMS' -or $text -notmatch 'L1_STANDALONE_COMPLETE'){throw 'Legacy restore failed'}
 if((Get-FileHash -LiteralPath $file -Algorithm SHA256).Hash -ne $hash){throw 'Legacy save was unexpectedly changed'}
 Copy-Item $result (Join-Path $out 'LegacyRead.txt')
 $report+=@{phase='LegacyRead';slot=$LegacySlot;passed=$true;original_slot_unchanged=$true}
}
$report | ConvertTo-Json -Depth 6 | Set-Content -LiteralPath (Join-Path $out 'report.json') -Encoding UTF8
Write-Output "L1_ART_SCENE_RESUME_OK slot=$slot"