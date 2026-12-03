. D:\LabMind\environment.ps1
$p=Start-Process -FilePath C:\Python314\python.exe -ArgumentList @('-X','utf8','-u','D:\LabMind\Tools\download-candidate.py') -WorkingDirectory D:\LabMind -WindowStyle Hidden -RedirectStandardOutput D:\LabMind\Logs\candidate-download.log -RedirectStandardError D:\LabMind\Logs\candidate-download-error.log -PassThru -Wait
exit $p.ExitCode
