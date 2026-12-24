# OpenBOR-Durango : compile OpenBOR pour Xbox One (appli UWP, mode développeur).
# Builds OpenBOR for Xbox One (UWP app, Developer Mode).
#
# Prérequis / Requirements :
#   - Visual Studio 2022 : « Développement Desktop en C++ » + « Outils de la plateforme Windows universelle C++ (v143) »
#   - vcpkg (https://github.com/microsoft/vcpkg), Git for Windows (git + bash), Python 3
#   - un certificat de signature dans Cert:\CurrentUser\My, dont le sujet = Publisher du Package.appxmanifest (CN=PapaGeekLab)
#     a signing certificate in Cert:\CurrentUser\My whose subject matches the manifest Publisher
#
# Usage : powershell -File build.ps1 -Vcpkg C:\chemin\vcpkg -Thumbprint <empreinte>
param(
  [Parameter(Mandatory)] [string]$Vcpkg,
  [Parameter(Mandatory)] [string]$Thumbprint,
  [string]$OpenBorCommit = "541e59c5525b22f706c2d0260831fe07b7ab8b2e"
)
$ErrorActionPreference = "Stop"
$ici = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $ici

# 1. Bibliothèques Xbox (UWP) / Xbox (UWP) libraries
& "$Vcpkg\vcpkg.exe" install sdl2:x64-uwp libpng:x64-uwp zlib:x64-uwp libogg:x64-uwp libvorbis:x64-uwp
if ($LASTEXITCODE) { throw "vcpkg a échoué" }

# 2. Sources d'OpenBOR au commit testé / OpenBOR sources at the tested commit
if (-not (Test-Path openbor\.git)) {
  git clone --filter=blob:none --no-checkout https://github.com/DCurrent/openbor.git openbor
  git -C openbor sparse-checkout set engine
}
git -C openbor fetch --quiet origin $OpenBorCommit
git -C openbor checkout --quiet --force $OpenBorCommit
git -C openbor checkout --quiet -- engine

# 3. Patch Xbox + numéro de version / Xbox patch + version file
python durango\patch\apply-patch.py openbor\engine
if ($LASTEXITCODE) { throw "apply-patch.py a échoué" }
# bash de Git for Windows (pas celui de WSL) / Git for Windows bash (not WSL's)
$gitBash = Join-Path (Split-Path (Split-Path (Get-Command git).Source)) "bin\bash.exe"
if (-not (Test-Path $gitBash)) { throw "bash de Git for Windows introuvable" }
Push-Location openbor\engine; & $gitBash version.sh | Out-Null; Pop-Location
if (-not (Test-Path openbor\engine\version.h)) { throw "version.h absent" }

# 4. SDL_winrt_main_NonXAML.cpp vient de SDL2 (zlib) / comes from SDL2 (zlib licence)
if (-not (Test-Path durango\src\SDL_winrt_main_NonXAML.cpp)) {
  $main = Get-ChildItem -Recurse "$Vcpkg\buildtrees\sdl2\src" -Filter SDL_winrt_main_NonXAML.cpp | Select-Object -First 1
  Copy-Item $main.FullName durango\src\
}

# 5. Projet Visual Studio + compilation + paquet .msix signé / VS project, build, signed .msix
$cmake = "cmake"
$vsCmake = "${env:ProgramFiles}\Microsoft Visual Studio\2022\Community\Common7\IDE\CommonExtensions\Microsoft\CMake\CMake\bin\cmake.exe"
if (-not (Get-Command cmake -ErrorAction SilentlyContinue) -and (Test-Path $vsCmake)) { $cmake = $vsCmake }
& $cmake -S durango -B build\vs -G "Visual Studio 17 2022" -A x64 "-DCMAKE_SYSTEM_NAME=WindowsStore" "-DCMAKE_SYSTEM_VERSION=10.0" "-DVCPKG_UWP=$Vcpkg/installed/x64-uwp" "-DCERT_THUMBPRINT=$Thumbprint"
if ($LASTEXITCODE) { throw "configuration CMake échouée" }
& $cmake --build build\vs --config Release
if ($LASTEXITCODE) { throw "compilation échouée" }
Get-ChildItem -Recurse build\paquets -Filter "OpenBOR_*_x64.msix" | Sort-Object LastWriteTime | Select-Object -Last 1 | ForEach-Object { "Paquet : $($_.FullName)" }
