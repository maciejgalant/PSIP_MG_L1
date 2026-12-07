[Setup]
AppId={{483C4CE0-3491-4E34-BA72-D59323123713}
AppName=PSIP GIS
AppVersion=1.0.0
AppPublisher=Maciej Galant
AppPublisherURL=https://github.com/maciejgalant/PSIP_MG_L1
DefaultDirName={localappdata}\Programs\PSIP GIS
DefaultGroupName=PSIP GIS
PrivilegesRequired=lowest
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
OutputDir=..\dist
OutputBaseFilename=PSIP-GIS-1.0.0-Setup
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

[Icons]
Name: "{group}\PSIP GIS"; Filename: "{app}\PSIP-GIS.exe"; WorkingDir: "{app}"
Name: "{group}\Qwen — trener Pythona"; Filename: "{app}\PSIP-Qwen.exe"; WorkingDir: "{app}"
Name: "{group}\Przygotowanie do obrony"; Filename: "{app}\docs\obrona.html"
Name: "{userdesktop}\PSIP GIS"; Filename: "{app}\PSIP-GIS.exe"; WorkingDir: "{app}"; Tasks: desktopicon

[Run]
Filename: "{app}\PSIP-GIS.exe"; Description: "Uruchom PSIP GIS"; Flags: nowait postinstall skipifsilent
