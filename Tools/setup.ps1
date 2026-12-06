param([string]$SqlInstance='.\SQLEXPRESS2025')
$ErrorActionPreference='Stop'
$root='D:\LabMind'
$freshCredentials=-not(Test-Path 'D:\LabMind\admin-access.txt')
$running=Get-ScheduledTask -TaskName 'LabMind-App','LabMind-Worker','LabMind-LLM' -ErrorAction SilentlyContinue | Where-Object {$_.State -eq 'Running'}
if($running){throw 'Stop LabMind with stop.bat before running setup again.'}
if(-not([Security.Principal.WindowsPrincipal][Security.Principal.WindowsIdentity]::GetCurrent()).IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)){throw 'Run setup.bat as administrator.'}
Get-Volume -DriveLetter C,D | Select-Object DriveLetter,SizeRemaining | Format-Table
if((Get-Volume -DriveLetter D).SizeRemaining -lt 6GB){throw 'At least 6GB free on D is required.'}
foreach($d in 'Project','Models','Documents','Uploads','VectorDatabase','SQLData','Tools','Python','Cache','Temp','Logs','Backups'){New-Item -ItemType Directory -Force "$root\$d"|Out-Null}
. D:\LabMind\environment.ps1
if(-not(Get-Command dotnet -ErrorAction SilentlyContinue)){& D:\LabMind\Tools\bootstrap-dotnet.ps1}
if(-not(dotnet --list-sdks | Select-String '^8\.')){& D:\LabMind\Tools\bootstrap-dotnet.ps1}
if(-not(Test-Path "$root\private.settings.json")){
 $cfg=@{ModelPath="D:\LabMind\Models\Qwen3-1.7B-Q4_K_M.gguf";ModelName="Qwen3-1.7B Q4_K_M - local CPU, staged memory";ModelContextTokens=3072;LowMemoryMode=$false;DebugPublicKnowledge=$false;ConnectionStrings=@{LabMind="Server=$SqlInstance;Database=LabMindDB;Integrated Security=True;TrustServerCertificate=True;Encrypt=True;"};WorkerToken=([guid]::NewGuid().ToString('N')+[guid]::NewGuid().ToString('N'));LlmToken=([guid]::NewGuid().ToString('N')+[guid]::NewGuid().ToString('N'))}
 $cfg|ConvertTo-Json -Depth 5|Set-Content "$root\private.settings.json" -Encoding UTF8
}
icacls.exe "$root\private.settings.json" /inheritance:r /grant:r '*S-1-5-32-544:F' '*S-1-5-18:F' "$($env:USERDOMAIN)\$($env:USERNAME):F" | Out-Null
$instanceName=($SqlInstance -split '\\')[-1]
$service=Get-CimInstance Win32_Service | Where-Object {$_.Name -eq ('MSSQL$'+$instanceName)}
if($service){foreach($folder in 'SQLData','Backups'){icacls.exe "$root\$folder" /grant "$($service.StartName):(OI)(CI)M" | Out-Null}}
sqlcmd -S $SqlInstance -E -C -b -i "$root\Tools\create-database.sql"
if($LASTEXITCODE){throw 'Database creation failed'}
$basePython=Get-Command python -ErrorAction SilentlyContinue
if(-not(Test-Path "$root\Python\python.exe") -and -not $basePython){& D:\LabMind\Tools\bootstrap-python.ps1}
$py=if($basePython){$basePython.Source}else{"$root\Python\python.exe"}
& $py -X utf8 -u "$root\Tools\install.py"
if($LASTEXITCODE){throw 'Dependency installation failed'}
& "$root\Python\python.exe" -X utf8 "$root\Tools\download-vendor.py"
& "$root\Tools\build.ps1"
$principal=New-ScheduledTaskPrincipal -UserId "$env:USERDOMAIN\$env:USERNAME" -LogonType Interactive -RunLevel Highest
foreach($kind in 'Worker','LLM','App'){
 $a=New-ScheduledTaskAction -Execute 'powershell.exe' -Argument "-NoProfile -NonInteractive -WindowStyle Hidden -ExecutionPolicy RemoteSigned -File D:\LabMind\Tools\run-$($kind.ToLower()).ps1" -WorkingDirectory $root
 Register-ScheduledTask -TaskName "LabMind-$kind" -Action $a -Principal $principal -Settings (New-ScheduledTaskSettingsSet -ExecutionTimeLimit ([TimeSpan]::Zero) -MultipleInstances IgnoreNew -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries) -Force|Out-Null
}
& "$root\Python\python.exe" -X utf8 "$root\Tools\download-documents.py" 25
& D:\LabMind\Tools\start.ps1 -NoBrowser
if($freshCredentials){
 $access=Get-Content D:\LabMind\admin-access.txt -Raw
 $password=[regex]::Match($access,'Password: ([^\r\n]+)').Groups[1].Value
 Invoke-RestMethod http://localhost:5103/api/auth/login -Method Post -ContentType application/json -Headers @{'X-LabMind'='1'} -Body (@{name='admin';password=$password}|ConvertTo-Json) -SessionVariable initialSession | Out-Null
 Invoke-RestMethod http://localhost:5103/api/documents/import -Method Post -ContentType application/json -Headers @{'X-LabMind'='1'} -Body '{}' -WebSession $initialSession | Format-List
}
Write-Output 'Setup completed. Open http://localhost:5103. Initial indexing continues durably; see the document library.'
