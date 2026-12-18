@echo off
rem Drag the VODKA / VODKA-KBM folder onto this file (or run it and type the path).
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0Install-Update.ps1" "%~1"
if errorlevel 1 echo Update failed, see the message above.
pause
