param([string]$Python = "python", [string]$Iscc = "iscc", [string]$Version = "1.0.1")
$ErrorActionPreference = 'Stop'
Push-Location (Split-Path $PSScriptRoot -Parent)
try {
    & $Python -m unittest discover -s tests -v
    if ($LASTEXITCODE -ne 0) { throw 'Testy nie przeszły' }
    # Jedna teczka zawiera interpreter, Tkinter i dane. Odbiorca nie instaluje Pythona.
    & $Python -m PyInstaller --noconfirm --clean --windowed --onedir --contents-directory . --name PSIP-GIS --paths gui --add-data 'data;data' --add-data 'app;app' --add-data 'docker;docker' --add-data 'docker-compose-local.yml;.' gui/gis_app.py
    if ($LASTEXITCODE -ne 0) { throw 'Budowanie GIS nie powiodło się' }
    & $Iscc /Qp "/DAppVersion=$Version" packaging/installer.iss
    if ($LASTEXITCODE -ne 0) { throw 'Budowanie instalatora nie powiodło się' }
    Compress-Archive -Path dist/PSIP-GIS -DestinationPath "dist/PSIP-GIS-$Version-portable.zip" -Force
    Get-FileHash "dist/PSIP-GIS-$Version-Setup.exe","dist/PSIP-GIS-$Version-portable.zip" -Algorithm SHA256 |
        ForEach-Object { '{0}  {1}' -f $_.Hash.ToLowerInvariant(),(Split-Path $_.Path -Leaf) } |
        Set-Content dist/SHA256SUMS.txt -Encoding ascii
} finally { Pop-Location }
