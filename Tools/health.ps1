$ErrorActionPreference='Continue'
Invoke-RestMethod http://localhost:5103/api/health -TimeoutSec 20 | Format-List
Get-ScheduledTask | Where-Object {$_.TaskName -in @('LabMind-App','LabMind-LLM','LabMind-Worker')} | Select-Object TaskName,State | Format-Table
Get-Volume -DriveLetter C,D | Select-Object DriveLetter,SizeRemaining | Format-Table
