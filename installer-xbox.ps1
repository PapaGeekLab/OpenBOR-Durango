# OpenBOR-Durango : installe le paquet sur la Xbox par le Device Portal (mode développeur).
# Usage : powershell -File installer-xbox.ps1 -Xbox <adresse IP de la console / console IP address>
# (curl.exe : l'ancien envoi par HttpClient échouait sous PowerShell 5.1)
param([Parameter(Mandatory)] [string]$Xbox)
$ErrorActionPreference = "Stop"
$ici  = Split-Path -Parent $MyInvocation.MyCommand.Path
$pkg  = Get-ChildItem -Recurse "$ici\build\paquets" -Filter "OpenBOR_*_x64.msix" | Sort-Object LastWriteTime | Select-Object -Last 1
$dep  = Get-ChildItem -Recurse "$ici\build\paquets" -Filter "Microsoft.VCLibs.x64.14.00.appx" | Where-Object { $_.FullName -match '\\x64\\' } | Select-Object -First 1
if (-not $pkg) { throw "Paquet introuvable : compiler d'abord." }
$base = "https://$($Xbox):11443"
$jar  = Join-Path $env:TEMP "openbor-xbox-cookies.txt"
curl.exe -sk -c $jar -o NUL "$base/api/os/info"
$csrf = (Get-Content $jar | Where-Object { $_ -match "CSRF-Token" } | ForEach-Object { ($_ -split "`t")[-1] }) | Select-Object -First 1
Write-Host "Envoi de $($pkg.Name)..."
curl.exe -sk -b $jar -H "X-CSRF-Token: $csrf" -F "$($pkg.Name)=@$($pkg.FullName)" -F "$($dep.Name)=@$($dep.FullName)" "$base/api/app/packagemanager/package?package=$($pkg.Name)"
for ($i = 0; $i -lt 90; $i++) {
  Start-Sleep 2
  $etat = curl.exe -sk -b $jar -w "|%{http_code}" "$base/api/app/packagemanager/state"
  if (-not $etat.EndsWith("|204")) { Write-Host "`n$etat"; break }
}
Remove-Item $jar -ErrorAction SilentlyContinue
