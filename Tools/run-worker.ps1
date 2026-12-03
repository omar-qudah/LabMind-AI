$ErrorActionPreference='Stop'
. D:\LabMind\environment.ps1
$env:PYTHONUTF8='1'
$p=Start-Process -FilePath D:\LabMind\Python\python.exe -ArgumentList @('-X','utf8','-u','D:\LabMind\Project\worker.py') -WorkingDirectory D:\LabMind\Project -WindowStyle Hidden -RedirectStandardOutput D:\LabMind\Logs\worker.log -RedirectStandardError D:\LabMind\Logs\worker-error.log -PassThru -Wait
exit $p.ExitCode
