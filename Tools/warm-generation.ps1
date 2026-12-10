$ErrorActionPreference='Stop'
$config=Get-Content -LiteralPath D:\LabMind\private.settings.json -Raw | ConvertFrom-Json
$system='Organize the approved evidence as clear bullets in the requested language. Include every approved clause exactly once, with the most relevant facts first. No introduction, invented facts, diagnoses, treatment or new recommendations.'
$nl=[Environment]::NewLine
$body=@{messages=@(@{role='system';content=$system+' /no_think'},@{role='user';content='APPROVED CLAUSES:'+$nl+'Ready.'+$nl+'QUESTION: Ready'+$nl+'LANGUAGE: English only /no_think'});max_tokens=1;temperature=0;cache_prompt=$true;stream=$false;chat_template_kwargs=@{enable_thinking=$false}}|ConvertTo-Json -Depth 8
$watch=[Diagnostics.Stopwatch]::StartNew()
Invoke-RestMethod -Uri http://127.0.0.1:5114/v1/chat/completions -Method Post -ContentType 'application/json; charset=utf-8' -Headers @{Authorization='Bearer '+$config.LlmToken} -Body ([Text.Encoding]::UTF8.GetBytes($body)) -TimeoutSec 120 | Out-Null
Write-Output ('Local generation prefix warmed in '+[Math]::Round($watch.Elapsed.TotalSeconds,2)+'s. No conversation was created.')
