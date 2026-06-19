; CASTROX Optimizer v3 - Inno Setup
; Compile com: iscc installer.iss (apos BUILD.bat)

#define MyAppName "CASTROX Optimizer"
#define MyAppVersion "3.0.0"
#define MyAppPublisher "CASTROX - DEV"
#define MyAppExeName "CASTROX-Optimizer.exe"
#define MySourceDir "dist\CASTROX-Optimizer"

[Setup]
AppId={{A1B2C3D4-E5F6-7890-ABCD-EF1234567890}
AppName={#MyAppName}
AppVersion={#MyAppVersion}
AppPublisher={#MyAppPublisher}
DefaultDirName={autopf}\CASTROX Optimizer
DefaultGroupName=CASTROX Optimizer
OutputDir=..\CASTROX-Optimizer-v3
OutputBaseFilename=CASTROX-Optimizer-Setup-v3
Compression=lzma2
SolidCompression=yes
PrivilegesRequired=admin
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
WizardStyle=modern
SetupIconFile=assets\castrox.ico
UninstallDisplayIcon={app}\{#MyAppExeName}

[Languages]
Name: "brazilianportuguese"; MessagesFile: "compiler:Languages\BrazilianPortuguese.isl"

[Tasks]
Name: "desktopicon"; Description: "Criar atalho na Area de Trabalho"; GroupDescription: "Atalhos:"

[Files]
Source: "{#MySourceDir}\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
Name: "{group}\{#MyAppName}"; Filename: "{app}\{#MyAppExeName}"; Parameters: ""; WorkingDir: "{app}"
Name: "{autodesktop}\{#MyAppName}"; Filename: "{app}\{#MyAppExeName}"; Tasks: desktopicon

[Run]
Filename: "{app}\{#MyAppExeName}"; Description: "Executar CASTROX Optimizer"; Flags: nowait postinstall skipifsilent runascurrentuser
