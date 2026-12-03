$ErrorActionPreference='Stop'
. D:\LabMind\environment.ps1
Invoke-WebRequest 'https://dot.net/v1/dotnet-install.ps1' -OutFile D:\LabMind\Tools\dotnet-install.ps1 -UseBasicParsing
& D:\LabMind\Tools\dotnet-install.ps1 -Version '8.0.422' -Architecture x64 -InstallDir D:\LabMind\Tools\dotnet -NoPath
if($LASTEXITCODE){throw '.NET portable install failed'}
$env:DOTNET_ROOT='D:\LabMind\Tools\dotnet'
$env:PATH="$env:DOTNET_ROOT;$env:PATH"
