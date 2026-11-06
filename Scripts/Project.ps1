param(
    [ValidateSet('Build','Open','Validate','TestL1','TestPublic','TestResume','TestCampaign','TestCampaignResume','PackageL1','PackageCampaign','Package')][string]$Action='Open',
    [string]$EngineRoot='D:\UE\UE_5.8',
    [ValidateRange(1,3)][int]$ResumeChapter=2,
    [string[]]$DisablePlugins=@()
)
$ErrorActionPreference='Stop'
$projectRoot=Split-Path $PSScriptRoot -Parent
$projectFile=Join-Path $projectRoot 'MissingWaterCity.uproject'
# Process-only cache settings keep large files on the project disk.
$env:UE_LocalDataCachePath=Join-Path $projectRoot 'DerivedDataCache'
[Environment]::SetEnvironmentVariable('UE-LocalDataCachePath',$env:UE_LocalDataCachePath,'Process')
[Environment]::SetEnvironmentVariable('UE-ZenDataPath',(Join-Path $projectRoot 'DerivedDataCache/Zen'),'Process')
$env:UBA_ROOT=Join-Path $projectRoot 'Artifacts/UBA'
$versionFile=Join-Path $EngineRoot 'Engine/Build/Build.version'
$version=Get-Content -LiteralPath $versionFile -Raw | ConvertFrom-Json
if("$($version.MajorVersion).$($version.MinorVersion).$($version.PatchVersion)" -ne '5.8.4'){throw 'This snapshot requires UE 5.8.4.'}
if($Action -eq 'Package'){$Action='PackageCampaign'}
if($Action -eq 'Validate'){
    $log=Join-Path $projectRoot 'Artifacts/unified-references.log'
    New-Item -ItemType Directory -Path (Split-Path $log -Parent) -Force | Out-Null
    & (Join-Path $EngineRoot 'Engine/Binaries/Win64/UnrealEditor-Cmd.exe') $projectFile -run=pythonscript "-script=$PSScriptRoot/ValidateUnifiedProject.py" -NullRHI -unattended -nosound -nop4 -SCCProvider=None "-abslog=$log"
    if($LASTEXITCODE -ne 0 -or !(Select-String -LiteralPath $log -Pattern 'UNIFIED_PROJECT_REFERENCES_OK' -Quiet)){throw 'Unified project dependency validation failed.'}
    exit 0
}
if($Action -eq 'Build'){
    $pluginArgs=@($DisablePlugins | ForEach-Object { '-DisablePlugin='+$_ })
    & (Join-Path $EngineRoot 'Engine/Build/BatchFiles/Build.bat') WaterMirrorTownEditor Win64 Development "-Project=$projectFile" -WaitMutex -NoHotReloadFromIDE -MaxParallelActions=4 @pluginArgs
    exit $LASTEXITCODE
}
if($Action -eq 'PackageL1' -or $Action -eq 'PackageCampaign'){
    $folder=if($Action -eq 'PackageL1'){'L1-Windows'}else{'Campaign-Windows'}
    $archive=Join-Path $projectRoot "Releases/$folder"
    $maps='/Game/WaterMirrorTown/Levels/L1/Tests/L1_ArtIntegration+/Game/WaterMirrorTown/Levels/L1/L1_BrokenBridge'
    if($Action -eq 'PackageCampaign'){$maps+='+/Game/WaterMirrorTown/Levels/L2/L2_Apothecary+/Game/WaterMirrorTown/Levels/L3/L3_MemoryMaze'}
    & (Join-Path $EngineRoot 'Engine/Build/BatchFiles/RunUAT.bat') BuildCookRun "-project=$projectFile" -noP4 -platform=Win64 -clientconfig=Development -build -cook -stage -pak -archive "-archivedirectory=$archive" "-map=$maps" "-UbtArgs=-MaxParallelActions=4" -utf8output -unattended
    if($LASTEXITCODE -ne 0){throw 'Windows packaging failed.'}
    if($Action -eq 'PackageCampaign'){
        $prerequisites=Join-Path $archive 'Windows/Prerequisites'
        New-Item -ItemType Directory -Path $prerequisites -Force | Out-Null
        Copy-Item -LiteralPath (Join-Path $EngineRoot 'Engine/Extras/Redist/en-us/vc_redist.x64.exe') -Destination $prerequisites
        Copy-Item -LiteralPath (Join-Path $PSScriptRoot 'PackageReadme.txt') -Destination (Join-Path $archive 'Windows/试玩说明.txt')
    }
    Write-Host "Windows package: $archive"
    exit 0
}
if($Action -eq 'Open'){
    & (Join-Path $EngineRoot 'Engine/Binaries/Win64/UnrealEditor.exe') $projectFile '/Game/WaterMirrorTown/Levels/L1/Tests/L1_ArtIntegration'
    exit $LASTEXITCODE
}
$testOutput=Join-Path $projectRoot 'Saved/WaterMirrorBuild'
New-Item -ItemType Directory -Path $testOutput -Force | Out-Null
if($Action -eq 'TestPublic'){
    $report=Join-Path $testOutput ('BPublic-'+[guid]::NewGuid().ToString('N'))
    & (Join-Path $EngineRoot 'Engine/Binaries/Win64/UnrealEditor-Cmd.exe') $projectFile -unattended -NullRHI -nosound -NoLiveCoding '-ExecCmds=Automation RunTests WaterMirror.B.PublicProgress' '-TestExit=Automation Test Queue Empty' "-ReportExportPath=$report" "-abslog=$testOutput/b-public.log"
    if($LASTEXITCODE -ne 0){throw 'Public API automation process failed.'}
    $summary=Get-Content (Join-Path $report 'index.json') -Raw | ConvertFrom-Json
    $result=@($summary.tests | Where-Object {$_.fullTestPath -eq 'WaterMirror.B.PublicProgress'})
    if($result.Count -ne 1 -or $result[0].state -ne 'Success'){throw 'Public API test did not pass.'}
    Write-Host 'B public progress API verified.'
    exit 0
}
if($Action -eq 'TestResume' -or $Action -eq 'TestCampaignResume'){
    $testMode=if($Action -eq 'TestResume'){'-WMTestL1'}else{'-WMTest'}
    $chapter=if($Action -eq 'TestResume'){1}else{$ResumeChapter}
    $slot='__BResume_'+[guid]::NewGuid().ToString('N')
    $resultFile=Join-Path $testOutput 'runtime-tests.txt'
    if(Test-Path -LiteralPath $resultFile){Copy-Item -LiteralPath $resultFile -Destination (Join-Path $testOutput ('before-resume-'+[guid]::NewGuid().ToString('N')+'.txt'))}
    Set-Content -LiteralPath $resultFile -Value ''
    foreach($phase in @('Write','Read')){
        & (Join-Path $EngineRoot 'Engine/Binaries/Win64/UnrealEditor-Cmd.exe') $projectFile '/Game/WaterMirrorTown/Levels/L1/Tests/L1_ArtIntegration' -game $testMode -WMCoreSafety "-WMResumeChapter=$chapter" "-WMSaveResume$phase" "-WMSaveSlot=$slot" -RenderOffscreen -ResX=1280 -ResY=720 -windowed -nosound -unattended -NoLiveCoding '-ExecCmds=t.MaxFPS 60' "-abslog=$testOutput/resume-$phase.log"
        if($LASTEXITCODE -ne 0){throw "Resume $phase process failed."}
        $results=Get-Content -LiteralPath $resultFile -Raw
        $marker=if($phase -eq 'Write'){'B_RESUME_SNAPSHOT_WRITTEN'}elseif($Action -eq 'TestResume'){'L1_STANDALONE_COMPLETE'}else{'MAIN_MENU_TO_END_COMPLETE'}
        if($results -match '(?m)^FAIL' -or $results -notmatch $marker){throw "Resume $phase verification failed."}
    }
    if($results -notmatch 'B_RESUME_WORLD_PLAYER_MECHANISMS'){throw 'Restore evidence is missing.'}
    Write-Host "Two-process resume verified; isolated test slot: $slot"
    exit 0
}
$resultFile=Join-Path $testOutput 'runtime-tests.txt'
if(Test-Path -LiteralPath $resultFile){Copy-Item -LiteralPath $resultFile -Destination (Join-Path $testOutput ('previous-tests-'+(Get-Date -Format 'yyyyMMdd-HHmmss')+'.txt'))}
Set-Content -LiteralPath $resultFile -Value ''
$testMode=if($Action -eq 'TestCampaign'){'-WMTest'}else{'-WMTestL1'}
& (Join-Path $EngineRoot 'Engine/Binaries/Win64/UnrealEditor-Cmd.exe') $projectFile '/Game/WaterMirrorTown/Levels/L1/Tests/L1_ArtIntegration' -game $testMode -WMCoreSafety -RenderOffscreen -ResX=1280 -ResY=720 -windowed -nosound -unattended -NoLiveCoding '-ExecCmds=t.MaxFPS 60' "-abslog=$testOutput/l1-runtime.log"
$engineExitCode=$LASTEXITCODE
if($engineExitCode -ne 0){exit $engineExitCode}
$results=Get-Content -LiteralPath $resultFile -Raw
$marker=if($Action -eq 'TestCampaign'){'MAIN_MENU_TO_END_COMPLETE'}else{'L1_STANDALONE_COMPLETE'}
if($results -match '(?m)^FAIL' -or $results -notmatch $marker){throw 'Runtime verification did not finish successfully. See Saved/WaterMirrorBuild.'}
Write-Host 'Runtime verification passed.'
