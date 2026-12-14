Unicode true
Name "NS Spell"
OutFile "dist\NS-Spell-Setup.exe"
InstallDir "$LOCALAPPDATA\Programs\NS Spell"
RequestExecutionLevel user
Icon "icon.ico"
UninstallIcon "icon.ico"

!include "MUI2.nsh"
!define MUI_ABORTWARNING
!insertmacro MUI_PAGE_WELCOME
!insertmacro MUI_PAGE_INSTFILES
!insertmacro MUI_PAGE_FINISH
!insertmacro MUI_UNPAGE_CONFIRM
!insertmacro MUI_UNPAGE_INSTFILES
!insertmacro MUI_LANGUAGE "English"

Section "Install"
    SetShellVarContext current
    SetOutPath "$INSTDIR"
    File "dist\NS-Spell.exe"
    WriteUninstaller "$INSTDIR\Uninstall.exe"
    CreateShortcut "$SMPROGRAMS\NS Spell.lnk" "$INSTDIR\NS-Spell.exe"
    WriteRegStr HKCU "Software\Microsoft\Windows\CurrentVersion\Uninstall\NS Spell" "DisplayName" "NS Spell"
    WriteRegStr HKCU "Software\Microsoft\Windows\CurrentVersion\Uninstall\NS Spell" "Publisher" "NS U Host"
    WriteRegStr HKCU "Software\Microsoft\Windows\CurrentVersion\Uninstall\NS Spell" "UninstallString" '$\"$INSTDIR\Uninstall.exe$\"'
    WriteRegStr HKCU "Software\Microsoft\Windows\CurrentVersion\Uninstall\NS Spell" "DisplayIcon" "$INSTDIR\NS-Spell.exe"
    WriteRegDWORD HKCU "Software\Microsoft\Windows\CurrentVersion\Uninstall\NS Spell" "NoModify" 1
    WriteRegDWORD HKCU "Software\Microsoft\Windows\CurrentVersion\Uninstall\NS Spell" "NoRepair" 1
SectionEnd

Section "Uninstall"
    SetShellVarContext current
    Delete "$SMPROGRAMS\NS Spell.lnk"
    Delete "$INSTDIR\NS-Spell.exe"
    Delete "$INSTDIR\Uninstall.exe"
    RMDir "$INSTDIR"
    DeleteRegKey HKCU "Software\Microsoft\Windows\CurrentVersion\Uninstall\NS Spell"
SectionEnd
