. D:\LabMind\environment.ps1
$p=Start-Process -FilePath D:\LabMind\Python\python.exe -ArgumentList @('-X','utf8','-u','D:\LabMind\Tools\download-pmc.py') -WorkingDirectory D:\LabMind -WindowStyle Hidden -RedirectStandardOutput D:\LabMind\Logs\pmc.log -RedirectStandardError D:\LabMind\Logs\pmc-error.log -PassThru -Wait
exit $p.ExitCode
