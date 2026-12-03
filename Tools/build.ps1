$ErrorActionPreference='Stop'
. D:\LabMind\environment.ps1
Set-Location D:\LabMind\Project
dotnet restore --packages D:\LabMind\Cache\nuget
if($LASTEXITCODE){throw 'Restore failed'}
dotnet build --no-restore -c Release
if($LASTEXITCODE){throw 'Build failed'}
if(-not (Test-Path D:\LabMind\Tools\ef\dotnet-ef.exe)){
 dotnet tool install dotnet-ef --version 8.0.22 --tool-path D:\LabMind\Tools\ef
 if($LASTEXITCODE){throw 'EF tool install failed'}
}
if(-not (Test-Path D:\LabMind\Project\Migrations)){
 & D:\LabMind\Tools\ef\dotnet-ef.exe migrations add InitialSchema --no-build --configuration Release
 if($LASTEXITCODE){throw 'Migration generation failed'}
}
dotnet publish --no-restore -c Release -o D:\LabMind\Project\publish
if($LASTEXITCODE){throw 'Publish failed'}
Write-Output 'BUILD COMPLETE'
