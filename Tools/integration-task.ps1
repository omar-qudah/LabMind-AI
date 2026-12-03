. D:\LabMind\environment.ps1
$p=Start-Process -FilePath D:\LabMind\Python\python.exe -ArgumentList @('-X','utf8','-u','D:\LabMind\Project\tests\integration.py') -WorkingDirectory D:\LabMind\Project\tests -WindowStyle Hidden -RedirectStandardOutput D:\LabMind\Logs\integration.log -RedirectStandardError D:\LabMind\Logs\integration-error.log -PassThru -Wait
exit $p.ExitCode
