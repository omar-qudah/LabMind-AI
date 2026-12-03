. D:\LabMind\environment.ps1
$p=Start-Process -FilePath D:\LabMind\Python\python.exe -ArgumentList @('-X','utf8','-u','D:\LabMind\Project\tests\candidate-smoke.py') -WorkingDirectory D:\LabMind\Project\tests -WindowStyle Hidden -RedirectStandardOutput D:\LabMind\Logs\candidate-smoke.log -RedirectStandardError D:\LabMind\Logs\candidate-smoke-error.log -PassThru -Wait
exit $p.ExitCode
