param([switch]$NoBrowser)
$ErrorActionPreference='Stop'
. D:\LabMind\environment.ps1
if(-not(Test-Path -LiteralPath D:\LabMind\private.settings.json)){throw 'Private configuration is missing. Run setup.bat.'}
$config=Get-Content D:\LabMind\private.settings.json -Raw | ConvertFrom-Json
$modelPath=[IO.Path]::GetFullPath($config.ModelPath)
if(-not $modelPath.StartsWith('D:\LabMind\Models\',[StringComparison]::OrdinalIgnoreCase)){throw 'Model weights must stay inside D:\LabMind\Models'}
foreach($required in @('D:\LabMind\Python\python.exe',$modelPath,'D:\LabMind\Models\e5\onnx\model_quantized.onnx','D:\LabMind\Models\e5\tokenizer.json','D:\LabMind\Project\publish\LabMind.dll')){
 if(-not(Test-Path -LiteralPath $required)){throw "Missing required component: $required. Run setup.bat."}
}
$sql=New-Object System.Data.SqlClient.SqlConnection($config.ConnectionStrings.LabMind)
try{$sql.Open()}finally{$sql.Dispose()}
foreach($name in @('LabMind-Worker','LabMind-LLM','LabMind-App')){
 $task=Get-ScheduledTask -TaskName $name -ErrorAction Stop
 if($task.State -eq 'Disabled'){Enable-ScheduledTask -TaskName $name | Out-Null};if($task.State -ne 'Running'){Start-ScheduledTask -TaskName $name}
}
$ready=$false
for($i=0;$i -lt 90;$i++){
 try{$h=Invoke-RestMethod http://localhost:5103/api/health -TimeoutSec 8;if($h.ready){$ready=$true;break}}catch{}
 Start-Sleep 2
}
if(-not $ready){throw 'Services not ready. See D:\LabMind\Logs and run health-check.bat.'}

# Genuine warm-up; private service credentials never leave loopback.
if(-not $config.LowMemoryMode){
 $wh=@{'X-Worker-Key'=$config.WorkerToken}
 $worker=Invoke-RestMethod http://127.0.0.1:5113/health -Headers $wh -TimeoutSec 10
 if((-not $worker.embeddingLoaded) -or @($worker.translationPairs).Count -lt 2){Invoke-RestMethod http://127.0.0.1:5113/warmup -Method Post -ContentType 'application/json' -Body '{"translation":true}' -Headers $wh -TimeoutSec 90 | Out-Null}
}

# Warm the shared, active knowledge corpus without creating fake conversations/statistics.
$warmConnection=New-Object System.Data.SqlClient.SqlConnection($config.ConnectionStrings.LabMind)
try{
 $warmConnection.Open();$warmCommand=$warmConnection.CreateCommand();$warmCommand.CommandText="SELECT Id FROM Documents WHERE IsKnowledgeBase=1 AND Deleted=0 AND Active=1 AND Status='Ready'";$warmReader=$warmCommand.ExecuteReader();$publicIds=New-Object 'System.Collections.Generic.List[int]';while($warmReader.Read()){$publicIds.Add($warmReader.GetInt32(0))};$warmReader.Close()
 if($publicIds.Count -gt 0){$body=@{question='laboratory test';userId=0;publicScope=$true;allowedIds=$publicIds.ToArray();settings=@{mode='hybrid';keywordWeight=0.5;candidates=24}}|ConvertTo-Json -Depth 5;Invoke-RestMethod http://127.0.0.1:5113/hybrid -Method Post -ContentType 'application/json' -Body $body -Headers @{'X-Worker-Key'=$config.WorkerToken} -TimeoutSec 90 | Out-Null}
}finally{$warmConnection.Dispose()}
# Warm the actual model/prompt prefix; not a fake user request or answer cache.
try{& D:\LabMind\Tools\warm-generation.ps1}catch{Write-Warning 'Generation warm-up did not finish; the first generated reply may take longer.'}
Write-Output 'LabMind AI ready. Open http://localhost:5103 in your browser.'
