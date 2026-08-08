#define MyAppName "SnapForge"
#define MyAppVersion "1.0.0"
#define MyAppPublisher "impreseo"
#define MyAppExeName "SnapForge.exe"

[Setup]
AppId={{E538A448-8F0D-47EF-A2B5-48D117D3C425}
AppName={#MyAppName}
AppVersion={#MyAppVersion}
AppPublisher={#MyAppPublisher}
DefaultDirName={localappdata}\Programs\SnapForge
DefaultGroupName=SnapForge
PrivilegesRequired=lowest
OutputDir=..\release
OutputBaseFilename=SnapForge-Setup-{#MyAppVersion}
SetupIconFile=..\assets\snapforge.ico
UninstallDisplayIcon={app}\SnapForge.exe
LicenseFile=..\LICENSE
Compression=lzma2
SolidCompression=yes
WizardStyle=modern
ArchitecturesAllowed=x64compatible

[Tasks]
Name: "desktopicon"; Description: "Create a desktop shortcut"; GroupDescription: "Additional shortcuts:"; Flags: unchecked

[Files]
Source: "..\dist\SnapForge\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
Source: "..\LICENSE"; DestDir: "{app}"; Flags: ignoreversion
Source: "..\THIRD_PARTY_NOTICES.md"; DestDir: "{app}"; Flags: ignoreversion

[Icons]
Name: "{group}\SnapForge"; Filename: "{app}\{#MyAppExeName}"
Name: "{autodesktop}\SnapForge"; Filename: "{app}\{#MyAppExeName}"; Tasks: desktopicon

[Run]
Filename: "{app}\{#MyAppExeName}"; Description: "Launch SnapForge"; Flags: nowait postinstall skipifsilent
