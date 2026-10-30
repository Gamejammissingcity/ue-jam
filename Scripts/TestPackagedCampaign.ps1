param([switch]$Resume,[ValidateRange(1,3)][int]$ResumeChapter=3)
$ErrorActionPreference='Stop'
$projectRoot=Split-Path $PSScriptRoot -Parent
$exe=Join-Path $projectRoot 'Releases/Campaign-Windows/Windows/MissingWaterCity/Binaries/Win64/WaterMirrorTown.exe'
if(!(Test-Path -LiteralPath $exe)){throw 'Run Project.ps1 -Action PackageCampaign first.'}
# Every run has isolated saves and logs on the project disk; real player saves are untouched.
$output=Join-Path $projectRoot ('Saved/PackageValidation/'+[guid]::NewGuid().ToString('N'))
New-Item -ItemType Directory -Path $output -Force | Out-Null
$phases=if($Resume){@('Write','Read')}else{@('Route')}
foreach($phase in $phases){
    $arguments=@('-WMTest',('-WMResumeChapter='+$ResumeChapter),'-WMCoreSafety','-RenderOffscreen','-ResX=1280','-ResY=720','-windowed','-nosound','-unattended','-ExecCmds="t.MaxFPS 60"',"-UserDir=`"$output`"","-abslog=`"$output/$phase.log`"")
    if($Resume){$arguments+="-WMSaveResume$phase";$arguments+='-WMSaveSlot=__PackagedResume'}
    $process=Start-Process -FilePath $exe -ArgumentList $arguments -PassThru -WindowStyle Hidden
    if(!$process.WaitForExit(600000)){$process.Kill();throw "Packaged $phase timed out; see $output"}
    if($process.ExitCode -ne 0){throw "Packaged $phase exited with $($process.ExitCode); see $output"}
    $resultFile=Join-Path $output 'Saved/WaterMirrorBuild/runtime-tests.txt'
    $result=Get-Content -LiteralPath $resultFile -Raw
    $marker=if($phase -eq 'Write'){'B_RESUME_SNAPSHOT_WRITTEN'}else{'MAIN_MENU_TO_END_COMPLETE'}
    if($result -match '(?m)^FAIL' -or $result -notmatch $marker){throw "Packaged $phase failed; see $output"}
}
if($Resume -and $result -notmatch 'B_RESUME_WORLD_PLAYER_MECHANISMS'){throw 'Missing scene restore evidence.'}
if($result -notmatch 'B completion notification is not repeated'){throw 'Missing public safety evidence.'}
Write-Host "Packaged campaign validation passed: $output"
