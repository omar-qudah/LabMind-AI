@echo off
powershell -NoProfile -ExecutionPolicy RemoteSigned -File D:\LabMind\Tools\start.ps1
if errorlevel 1 pause
