[Setup]
AppId=Atomtomate.MaterialsExplorer
AppName=Materials Explorer
AppVersion={#Version}
DefaultDirName={localappdata}\Programs\Materials Explorer
DefaultGroupName=Materials Explorer
PrivilegesRequired=lowest
DisableProgramGroupPage=yes
DisableDirPage=yes
WizardStyle=modern
UninstallDisplayName=Materials Explorer
OutputDir=..\..\.work\release\dist
OutputBaseFilename=Materials-Explorer-{#Target}
Compression=lzma2
SolidCompression=yes
CloseApplications=yes

[Files]
Source: "..\..\.work\release\app\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
Name: "{autoprograms}\Materials Explorer"; Filename: "{app}\node.exe"; Parameters: """{app}\desk\materials\studio\composer\open.cjs"" --home"; WorkingDir: "{app}"; IconFilename: "{app}\node.exe"; Flags: runminimized

[Run]
Filename: "{app}\node.exe"; Parameters: """{app}\desk\materials\studio\composer\open.cjs"" --home"; WorkingDir: "{app}"; Description: "Open Materials Explorer"; Flags: nowait postinstall skipifsilent runminimized
