[Setup]
AppId={{65503BFC-1B57-4471-B85B-276782E6D0DD}
AppName=NetGuard
AppVersion=2.0.0
AppPublisher=LiboDar
DefaultDirName={localappdata}\Programs\NetGuard
PrivilegesRequired=lowest
ArchitecturesAllowed=x64compatible
OutputDir=dist
OutputBaseFilename=NetGuard-2.0.0-Setup
UninstallDisplayIcon={app}\NetGuard.exe
Compression=lzma2
SolidCompression=yes
WizardStyle=modern
DisableProgramGroupPage=yes

[Files]
Source: "dist\NetGuard\*"; DestDir: "{app}"; Flags: recursesubdirs createallsubdirs ignoreversion

[Icons]
Name: "{autoprograms}\NetGuard"; Filename: "{app}\NetGuard.exe"

[Run]
Filename: "{app}\NetGuard.exe"; Description: "Start NetGuard"; Flags: nowait postinstall skipifsilent
