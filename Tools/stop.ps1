$ErrorActionPreference='Stop'
foreach($name in @('LabMind-App','LabMind-LLM','LabMind-Worker')){
 $task=Get-ScheduledTask -TaskName $name -ErrorAction SilentlyContinue
 if(-not $task){continue}
 foreach($action in $task.Actions){if($action.Arguments -notlike '*-File D:\LabMind\Tools\run-*.ps1'){throw 'Unexpected task action'}}
 if($task.State -eq 'Running'){Stop-ScheduledTask -TaskName $name}
}
$owned=Get-CimInstance Win32_Process | Where-Object {
 ($_.Name -eq 'dotnet.exe' -and $_.CommandLine -match [regex]::Escape('D:\LabMind\Project\publish\LabMind.dll')) -or
 ($_.Name -eq 'python.exe' -and $_.CommandLine -match [regex]::Escape('D:\LabMind\Project\worker.py')) -or
 ($_.Name -eq 'llama-server.exe' -and $_.ExecutablePath -like 'D:\LabMind\Tools\llama\*')
}
foreach($p in $owned){Stop-Process -Id $p.ProcessId -Force}
Write-Output 'Stopped verified LabMind processes only.'
