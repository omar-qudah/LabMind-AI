$ErrorActionPreference='Stop'
. D:\LabMind\environment.ps1
$existing=Get-CimInstance Win32_Process -Filter "Name='dotnet.exe'" | Where-Object {$_.CommandLine -match [regex]::Escape('D:\LabMind\Project\publish\LabMind.dll')}
if($existing){Write-Output 'LabMind app already running';exit 0}
$p=Start-Process -FilePath (Get-Command dotnet -ErrorAction Stop).Source -ArgumentList @('D:\LabMind\Project\publish\LabMind.dll','--urls','http://localhost:5103') -WorkingDirectory D:\LabMind\Project -WindowStyle Hidden -RedirectStandardOutput D:\LabMind\Logs\app.log -RedirectStandardError D:\LabMind\Logs\app-error.log -PassThru
$p.Id | Set-Content D:\LabMind\Logs\app.pid
$p.WaitForExit()
exit $p.ExitCode
