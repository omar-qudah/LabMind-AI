$ErrorActionPreference='Stop'
$env:TEMP='D:\LabMind\Temp';$env:TMP=$env:TEMP
New-Item -ItemType Directory -Force D:\LabMind\Cache,D:\LabMind\Python,D:\LabMind\Temp | Out-Null
$archive='D:\LabMind\Cache\python.zip'
if(-not(Test-Path $archive)){Invoke-WebRequest 'https://www.python.org/ftp/python/3.12.10/python-3.12.10-embed-amd64.zip' -OutFile $archive -UseBasicParsing}
Expand-Archive -LiteralPath $archive -DestinationPath D:\LabMind\Python -Force
@"
python312.zip
.
Lib/site-packages
import site
"@ | Set-Content D:\LabMind\Python\python312._pth -Encoding ascii
