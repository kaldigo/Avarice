param([string]$Version)
$ErrorActionPreference='Stop'
if (!$Version) { $Version='2.2.0.16' }
dotnet build Avarice/Avarice.csproj -c Release "-p:Version=$Version" --source https://api.nuget.org/v3/index.json
if ($LASTEXITCODE) { exit $LASTEXITCODE }
$path=(Resolve-Path Avarice/bin/Release/Avarice.dll).Path
if ([Reflection.AssemblyName]::GetAssemblyName($path).Version.ToString() -ne $Version) { throw 'Expected planned Avarice assembly version' }
