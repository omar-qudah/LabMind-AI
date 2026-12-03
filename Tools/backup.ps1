$ErrorActionPreference='Stop'
. D:\LabMind\environment.ps1
$stamp=Get-Date -Format yyyyMMdd-HHmmss
$path="D:\LabMind\Backups\LabMindDB-$stamp.bak"
sqlcmd -S '.\SQLEXPRESS2025' -E -C -b -Q "BACKUP DATABASE [LabMindDB] TO DISK=N'$path' WITH COPY_ONLY, INIT, CHECKSUM; RESTORE VERIFYONLY FROM DISK=N'$path' WITH CHECKSUM;"
if($LASTEXITCODE){throw 'Backup or verification failed'}
Write-Output "Verified SQL backup: $path"
Write-Output 'For a full offline backup also copy Documents, Uploads and VectorDatabase after stop.bat. Never commit these directories.'
