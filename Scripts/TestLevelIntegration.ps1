param([string]$EngineRoot='C:/Program Files/Epic Games/UE_5.8',[switch]$Campaign)
$ErrorActionPreference='Stop'
$root=Split-Path $PSScriptRoot -Parent
$output=Join-Path $root 'Saved/WaterMirrorBuild'
New-Item -ItemType Directory -Force -Path $output | Out-Null
$maps=@('L1/L1_BrokenBridge','L2/L2_Apothecary','L3/L3_MemoryMaze')
for($i=0;$i -lt $maps.Count;$i++){
 $chapter=$i+1
 $result=Join-Path $output 'runtime-tests.txt'
 Set-Content -LiteralPath $result -Value ''
 & (Join-Path $EngineRoot 'Engine/Binaries/Win64/UnrealEditor-Cmd.exe') (Join-Path $root 'MissingWaterCity.uproject') "/Game/WaterMirrorTown/Levels/$($maps[$i])" -game -WMIntegrationAudit -RenderOffscreen -ResX=1280 -ResY=720 -windowed -nosound -unattended -NoLiveCoding "-abslog=$output/INTEGRATION_L$chapter.log"
 if($LASTEXITCODE -ne 0){throw "Chapter $chapter integration process failed"}
 $text=Get-Content -LiteralPath $result -Raw
 if($text -match '(?m)^FAIL' -or $text -notmatch 'LEVEL_INTEGRATION_AUDIT_COMPLETE'){throw "Chapter $chapter integration verification failed"}
 Copy-Item -LiteralPath $result -Destination (Join-Path $output "INTEGRATION_L$chapter.txt")
}
if($Campaign){
 & (Join-Path $PSScriptRoot 'Project.ps1') -Action TestCampaign -EngineRoot $EngineRoot
 if($LASTEXITCODE -ne 0){throw 'Campaign integration failed'}
 Copy-Item (Join-Path $output 'runtime-tests.txt') (Join-Path $output 'INTEGRATION_CAMPAIGN.txt')
}
Write-Output 'THREE_LEVEL_INTEGRATION_OK'