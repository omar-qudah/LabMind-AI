. D:\LabMind\environment.ps1
$p=Start-Process -FilePath C:\Python314\python.exe -ArgumentList @('-X','utf8','-u','D:\LabMind\Tools\download-qwen17.py') -WorkingDirectory D:\LabMind -WindowStyle Hidden -RedirectStandardOutput D:\LabMind\Logs\qwen17-download.log -RedirectStandardError D:\LabMind\Logs\qwen17-download-error.log -PassThru -Wait
exit $p.ExitCode
