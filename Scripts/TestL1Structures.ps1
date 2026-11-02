param([string]$EngineRoot='C:/Program Files/Epic Games/UE_5.8')
$ErrorActionPreference='Stop'
$structureProjectRoot=Split-Path $PSScriptRoot -Parent
$structureOut=Join-Path $structureProjectRoot 'SourceArt/L1/TGJ_L1_20261102/Structures/Tests'
New-Item -ItemType Directory -Path $structureOut -Force | Out-Null
$structureEditor=Join-Path $EngineRoot 'Engine/Binaries/Win64/UnrealEditor-Cmd.exe'
$structureProject=Join-Path $structureProjectRoot 'MissingWaterCity.uproject'
$structureMap='/Game/WaterMirrorTown/Levels/L1/Tests/L1_ArtIntegration'
$structureSlot='__L1StructureResume_'+[guid]::NewGuid().ToString('N')
$structureResults=@()
foreach($structurePhase in @('Full','Write','Read')) {
    $structureLog=Join-Path $structureOut ($structurePhase+'.log')
    $structureConsole=Join-Path $structureOut ($structurePhase+'.console.txt')
    $structureArgs=@($structureProject,$structureMap,'-game','-WMTestL1','-WMCoreSafety','-WMVerifyStructureArt',
        '-RenderOffscreen','-ResX=1280','-ResY=720','-windowed','-nosound','-unattended','-NoLiveCoding','-NoSourceControl',
        '-ExecCmds=t.MaxFPS 60',"-abslog=$structureLog","-WMSaveSlot=$structureSlot")
    if($structurePhase -ne 'Full'){$structureArgs+=@('-WMResumeChapter=1',"-WMSaveResume$structurePhase")}
    & $structureEditor @structureArgs *> $structureConsole
    $structureExit=$LASTEXITCODE
    $structureText=Get-Content -LiteralPath $structureLog -Raw
    $structureMarker=if($structurePhase -eq 'Write'){'B_RESUME_SNAPSHOT_WRITTEN'}else{'L1_STANDALONE_COMPLETE'}
    if($structureExit -ne 0 -or $structureText.Contains('WM_TEST FAIL') -or !$structureText.Contains($structureMarker)) {
        throw "Structure $structurePhase test failed. See $structureLog"
    }
    $structurePose=@([regex]::Matches($structureText,'WM_BOAT_ART_RELEASED Pos=X=([-\d.]+) Y=([-\d.]+) Z=([-\d.]+)'))
    if(!$structurePose.Count){throw "Boat visual release evidence missing in $structurePhase"}
    $structureFinalPose=$structurePose[-1]
    $structureCoordinates=@(1,2,3)|ForEach-Object {[double]::Parse($structureFinalPose.Groups[$_].Value,[cultureinfo]::InvariantCulture)}
    if([math]::Abs($structureCoordinates[0]-280) -gt .05 -or [math]::Abs($structureCoordinates[1]+1100) -gt .05 -or [math]::Abs($structureCoordinates[2]+177) -gt .05) {
        throw "Boat art pose drifted in $structurePhase : $structureCoordinates"
    }
    if($structurePhase -eq 'Read' -and !$structureText.Contains('B_RESUME_WORLD_PLAYER_MECHANISMS')) {throw 'Scene restore evidence missing'}
    $structureResults+=@{phase=$structurePhase;passed=$true;exit_status=$structureExit;slot=$structureSlot;
        pass_count=([regex]::Matches($structureText,'WM_TEST PASS')).Count;fail_count=0;released_boat_art_cm=$structureCoordinates}
    $structureResults|ConvertTo-Json -Depth 6|Set-Content -LiteralPath (Join-Path $structureOut 'report.json') -Encoding utf8
    Write-Output "STRUCTURES_$($structurePhase.ToUpper())_OK"
}
