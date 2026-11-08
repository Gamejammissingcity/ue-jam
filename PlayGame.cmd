@echo off
setlocal
set "GameEngineRoot=%~1"
if not defined GameEngineRoot set "GameEngineRoot=Z:\ue5.8.4\UE_5.8"
if not exist "%GameEngineRoot%\Engine\Binaries\Win64\UnrealEditor.exe" (
  echo Pass your UE 5.8.4 directory as the first argument.
  pause
  exit /b 1
)
start "MissingWaterCity" "%GameEngineRoot%\Engine\Binaries\Win64\UnrealEditor.exe" "%~dp0MissingWaterCity.uproject" -game -d3d11 -windowed -ResX=1280 -ResY=720
