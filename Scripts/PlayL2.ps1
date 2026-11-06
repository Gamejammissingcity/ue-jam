param(
    [string]$EngineRoot = 'Z:/ue5.8.4/UE_5.8',
    [switch]$Test,
    [switch]$Clean,
    [switch]$ProbeDash
)
$ErrorActionPreference = 'Stop'
$projectRoot = Split-Path $PSScriptRoot -Parent
$projectFile = Join-Path $projectRoot 'MissingWaterCity.uproject'
$editor = Join-Path $EngineRoot 'Engine/Binaries/Win64/UnrealEditor.exe'
if (!(Test-Path -LiteralPath $projectFile)) { throw "Project missing: $projectFile" }
if (!(Test-Path -LiteralPath $editor)) { throw 'Specify the UE 5.8.4 directory with -EngineRoot.' }
$map = '/Game/WaterMirrorTown/Levels/L2/L2_Apothecary'
if (!$Test -and !$ProbeDash) {
    & $editor $projectFile $map
    exit $LASTEXITCODE
}
$output = Join-Path $projectRoot 'Saved/WaterMirrorBuild'
New-Item -ItemType Directory -Path $output -Force | Out-Null
$result = Join-Path $output 'runtime-tests.txt'
if (Test-Path -LiteralPath $result) {
    Copy-Item -LiteralPath $result -Destination (Join-Path $output ('previous-tests-' + (Get-Date -Format yyyyMMdd_HHmmss) + '.txt'))
}
Set-Content -LiteralPath $result -Value ''
$mode = if ($ProbeDash) { 'L2_CLOUD_DASH_PROBES' } elseif ($Clean) { 'L2_CLOUD_CLEAN_TEST' } else { 'L2_CLOUD_FULL_TEST' }
[string[]]$testArgs = @(if ($ProbeDash) { '-WMCloudProbeDash' } else { '-WMTestL2' })
if ($Clean) { $testArgs += '-WMCloudClean' }
& (Join-Path $EngineRoot 'Engine/Binaries/Win64/UnrealEditor-Cmd.exe') $projectFile $map -game @testArgs -RenderOffscreen -ResX=1280 -ResY=720 -windowed -nosound -unattended -NoLiveCoding '-ExecCmds=t.MaxFPS 60' "-abslog=$output/l2-runtime.log"
Copy-Item -LiteralPath (Join-Path $output 'l2-runtime.log') -Destination (Join-Path $output ($mode + '.log'))
$expected = if ($ProbeDash) { 'L2_DASH_REQUIRED_PROBES_COMPLETE' } else { 'L2_STANDALONE_COMPLETE' }
$text = Get-Content -LiteralPath $result -Raw
if ($LASTEXITCODE -ne 0 -or $text -match '(?m)^FAIL' -or $text -notmatch $expected) {
    throw 'L2 test did not pass. See Saved/WaterMirrorBuild/l2-runtime.log and runtime-tests.txt.'
}
Copy-Item -LiteralPath $result -Destination (Join-Path $output ($mode + '.txt'))
Write-Output 'L2 runtime verification passed.'
