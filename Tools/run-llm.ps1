$ErrorActionPreference='Stop'
. D:\LabMind\environment.ps1
$config=Get-Content D:\LabMind\private.settings.json -Raw | ConvertFrom-Json
$server=Get-ChildItem -LiteralPath D:\LabMind\Tools\llama -Filter llama-server.exe -Recurse | Select-Object -First 1
$llmArgs=@('-m',$config.ModelPath,'--host','127.0.0.1','--port','5114','--api-key',$config.LlmToken,'-c','3072','-t','4','-tb','4','--prio','-1','--prio-batch','0','-b','128','-ub','64','-np','1','-ngl','0','--jinja','--no-warmup','--sleep-idle-seconds','1')
$p=Start-Process -FilePath $server.FullName -ArgumentList $llmArgs -WorkingDirectory D:\LabMind\Tools\llama -WindowStyle Hidden -RedirectStandardOutput D:\LabMind\Logs\llm.log -RedirectStandardError D:\LabMind\Logs\llm-error.log -PassThru
$p.PriorityClass="BelowNormal"
$p.WaitForExit()
exit $p.ExitCode
