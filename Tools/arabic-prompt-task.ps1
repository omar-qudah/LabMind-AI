. D:\LabMind\environment.ps1
$p=Start-Process -FilePath D:\LabMind\Python\python.exe -ArgumentList @('-X','utf8','-u','D:\LabMind\Project\tests\arabic-prompt-check.py') -WorkingDirectory D:\LabMind\Project\tests -WindowStyle Hidden -RedirectStandardOutput D:\LabMind\Logs\arabic-prompt.log -RedirectStandardError D:\LabMind\Logs\arabic-prompt-error.log -PassThru -Wait
exit $p.ExitCode
