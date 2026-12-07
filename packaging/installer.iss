#ifndef AppVersion
  #define AppVersion "1.0.1"
#endif

[Setup]
AppId={{483C4CE0-3491-4E34-BA72-D59323123713}
AppName=PSIP GIS
AppVersion={#AppVersion}
AppPublisher=Maciej Galant
AppPublisherURL=https://github.com/maciejgalant/PSIP_MG_L1
DefaultDirName={localappdata}\Programs\PSIP GIS
DefaultGroupName=PSIP GIS
PrivilegesRequired=lowest
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
OutputDir=..\dist
OutputBaseFilename=PSIP-GIS-{#AppVersion}-Setup
Compression=lzma2
SolidCompression=yes
WizardStyle=modern
UninstallDisplayIcon={app}\PSIP-GIS.exe
CloseApplications=yes
SetupLogging=yes

[Languages]
Name: "polish"; MessagesFile: "compiler:Languages\Polish.isl"

[Tasks]
Name: "desktopicon"; Description: "Utwórz skrót na pulpicie"; Flags: unchecked

[Files]
Source: "..\dist\PSIP-GIS\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs

[InstallDelete]
Type: files; Name: "{app}\PSIP-Qwen.exe"
Type: files; Name: "{app}\docs\fiszki-import.txt"
Type: files; Name: "{app}\docs\fiszki.html"
Type: files; Name: "{app}\docs\fiszki.json"
Type: files; Name: "{app}\docs\obrona.html"
Type: files; Name: "{app}\docs\qwen-benchmark.json"
Type: files; Name: "{group}\Qwen — trener Pythona.lnk"
Type: files; Name: "{group}\Przygotowanie do obrony.lnk"

[Icons]
Name: "{group}\PSIP GIS"; Filename: "{app}\PSIP-GIS.exe"; WorkingDir: "{app}"
Name: "{userdesktop}\PSIP GIS"; Filename: "{app}\PSIP-GIS.exe"; WorkingDir: "{app}"; Tasks: desktopicon

[Run]
Filename: "{app}\PSIP-GIS.exe"; Description: "Uruchom PSIP GIS"; Flags: nowait postinstall skipifsilent
