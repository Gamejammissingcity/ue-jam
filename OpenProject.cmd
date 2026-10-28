@echo off
setlocal
set "JamEngineRoot=%~1"
if not defined JamEngineRoot set "JamEngineRoot=D:\UE\UE_5.8"
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%~dp0Scripts\Project.ps1" -Action Open -EngineRoot "%JamEngineRoot%"
set "JamExit=%ERRORLEVEL%"
if not "%JamExit%"=="0" pause
exit /b %JamExit%
