; Compiled by package-windows.py. The only installable files are in the generated manifest.
Unicode true
RequestExecutionLevel user
ManifestDPIAware true
SetCompressor /SOLID lzma
SetCompressorDictSize 32
!include "MUI2.nsh"
!include "x64.nsh"
!include "LogicLib.nsh"
!include "${STAGE}\payload.nsh"

!define APP "Compound Design 2.0 (Piloto)"
!define EXE "Compound Design.exe"
!define KEY "Software\Microsoft\Windows\CurrentVersion\Uninstall\CompoundDesignPilot"
!define ICON "..\apps\compound-design\icons\icon.ico"
Name "${APP}"
OutFile "${OUTPUT}"
InstallDir "$LOCALAPPDATA\Programs\Compound Design Pilot"
InstallDirRegKey HKCU "${KEY}" "InstallLocation"
VIProductVersion "2.0.0.2"
VIAddVersionKey "ProductName" "Compound Design"
VIAddVersionKey "FileDescription" "Instalador do Compound Design 2.0"
VIAddVersionKey "FileVersion" "2.0.0.2"
VIAddVersionKey "LegalCopyright" "Compound Design e colaboradores · Licença MIT"
BrandingText "Compound Design 2.0"
ShowInstDetails nevershow
AllowSkipFiles off
Var stageDir
Var previous
!define MUI_ICON "${ICON}"
!define MUI_UNICON "${ICON}"
!define MUI_WELCOMEPAGE_TITLE "Instalar o Compound Design 2.0"
!define MUI_WELCOMEPAGE_TEXT "Crie telas no computador, com ou sem IA. Você pode começar com um dos quatro exemplos editáveis.$\r$\n$\r$\nO piloto será instalado só para o seu usuário. Seus designs ficam em uma pasta separada.$\r$\n$\r$\nFeche o Compound Design e os agentes conectados antes de atualizar."
!define MUI_PAGE_CUSTOMFUNCTION_SHOW WelcomeReady
!insertmacro MUI_PAGE_WELCOME
!insertmacro MUI_PAGE_INSTFILES
!define MUI_FINISHPAGE_TITLE "Tudo pronto para começar"
!define MUI_FINISHPAGE_TEXT "Abra o Compound Design pelo menu Iniciar. Para criar sua primeira tela, escolha um exemplo no Início. A conexão com IA é opcional."
!define MUI_FINISHPAGE_RUN "$INSTDIR\${EXE}"
!define MUI_FINISHPAGE_RUN_TEXT "Abrir o Compound Design"
!insertmacro MUI_PAGE_FINISH
!insertmacro MUI_UNPAGE_CONFIRM
!insertmacro MUI_UNPAGE_INSTFILES
!insertmacro MUI_LANGUAGE "PortugueseBR"

Function WelcomeReady
  GetDlgItem $0 $HWNDPARENT 1
  SendMessage $0 ${WM_SETTEXT} 0 "STR:Instalar"
FunctionEnd

Function .onInit
  ${IfNot} ${IsNativeAMD64}
    MessageBox MB_ICONSTOP|MB_OK "Este piloto requer Windows x64." /SD IDOK
    Abort
  ${EndIf}
FunctionEnd

; Never remove unrelated files or touch the library, preferences, or IDE configuration.
!macro CheckClosed FILE
  IfFileExists "$INSTDIR\${FILE}" 0 +6
    ClearErrors
    FileOpen $0 "$INSTDIR\${FILE}" a
    IfErrors 0 +2
      Goto busy
    FileClose $0
!macroend

; Extract on the target volume before replacing anything. Each rename can be
; reversed if a file is locked or if registration fails partway through.
!macro SwapFile INDEX FILE
  ClearErrors
  IfFileExists "$INSTDIR\${FILE}" 0 +2
    Rename "$INSTDIR\${FILE}" "$stageDir\old${INDEX}"
  IfErrors rollback
  Rename "$stageDir\new${INDEX}" "$INSTDIR\${FILE}"
  IfErrors rollback
!macroend

!macro UndoFile INDEX FILE
  IfFileExists "$stageDir\new${INDEX}" +2 0
    Delete "$INSTDIR\${FILE}"
  IfFileExists "$stageDir\old${INDEX}" 0 +2
    Rename "$stageDir\old${INDEX}" "$INSTDIR\${FILE}"
!macroend

!macro DropOld INDEX FILE
  Delete "$stageDir\old${INDEX}"
!macroend

!macro DropNew INDEX FILE
  Delete "$stageDir\new${INDEX}"
!macroend

!macro CheckRemovable INDEX FILE
  !insertmacro CheckClosed "${FILE}"
!macroend

!macro RemoveFile INDEX FILE
  Delete "$INSTDIR\${FILE}"
  IfFileExists "$INSTDIR\${FILE}" busy
!macroend

Function .onInstFailed
  ${If} $stageDir != ""
    SetOutPath "$TEMP"
    !insertmacro Payload DropNew
    !insertmacro DropNew U "Desinstalar.exe"
    ; Never discard an old file if rollback could not restore it.
    RMDir "$stageDir"
    ${If} $previous == ""
      !insertmacro RemoveEmptyDirectories
      RMDir "$INSTDIR"
    ${EndIf}
  ${EndIf}
FunctionEnd

Section
  SetShellVarContext current
  ReadRegStr $0 HKCU "${KEY}" "InstallLocation"
  ${If} $0 != ""
  ${AndIf} $0 != "$INSTDIR"
    MessageBox MB_ICONSTOP|MB_OK "Já existe uma instalação em $0. Use essa pasta para atualizar." /SD IDOK
    Abort
  ${EndIf}
  ${If} $0 == ""
  ${AndIf} ${FileExists} "$INSTDIR\*.*"
    MessageBox MB_ICONSTOP|MB_OK "A pasta $INSTDIR já está em uso. Mova os arquivos para uma pasta segura antes de instalar." /SD IDOK
    Abort
  ${EndIf}
  !insertmacro CheckClosed "${EXE}"
  !insertmacro CheckClosed "compound-design-mcp.exe"
  ReadRegStr $previous HKCU "${KEY}" "InstallLocation"
  ClearErrors
  CreateDirectory "$INSTDIR"
  GetTempFileName $1 "$INSTDIR"
  IfErrors failed
  Delete "$1"
  CreateDirectory "$1"
  IfErrors failed
  StrCpy $stageDir "$1"
  SetOutPath "$stageDir"
  IfErrors failed
  !insertmacro ExtractPayload
  WriteUninstaller "$stageDir\newU"
  IfErrors failed
  !insertmacro PrepareDirectories
  SetOutPath "$INSTDIR"
  IfErrors failed
  !insertmacro Payload SwapFile
  !insertmacro SwapFile U "Desinstalar.exe"
  ClearErrors
  CreateShortcut "$SMPROGRAMS\${APP}.lnk" "$INSTDIR\${EXE}"
  WriteRegStr HKCU "${KEY}" "DisplayName" "${APP}"
  WriteRegStr HKCU "${KEY}" "DisplayVersion" "2.0.0.2"
  WriteRegStr HKCU "${KEY}" "Publisher" "Compound Design"
  WriteRegStr HKCU "${KEY}" "InstallLocation" "$INSTDIR"
  WriteRegStr HKCU "${KEY}" "DisplayIcon" "$INSTDIR\${EXE}"
  WriteRegStr HKCU "${KEY}" "UninstallString" '"$INSTDIR\Desinstalar.exe"'
  WriteRegStr HKCU "${KEY}" "QuietUninstallString" '"$INSTDIR\Desinstalar.exe" /S'
  WriteRegDWORD HKCU "${KEY}" "EstimatedSize" ${SIZE_KIB}
  WriteRegDWORD HKCU "${KEY}" "NoModify" 1
  WriteRegDWORD HKCU "${KEY}" "NoRepair" 1
  IfErrors registration_failed
  !insertmacro Payload DropOld
  !insertmacro DropOld U "Desinstalar.exe"
  RMDir "$stageDir"
  Goto done
  registration_failed:
    ${If} $previous == ""
      Delete "$SMPROGRAMS\${APP}.lnk"
      DeleteRegKey HKCU "${KEY}"
    ${EndIf}
  rollback:
    !insertmacro Payload UndoFile
    !insertmacro UndoFile U "Desinstalar.exe"
  failed:
    MessageBox MB_ICONSTOP|MB_OK "A instalação não foi concluída. Confira o espaço livre, feche o aplicativo e tente novamente." /SD IDOK
    Abort
  busy:
    MessageBox MB_ICONSTOP|MB_OK "Feche o Compound Design e os agentes conectados. Tente instalar novamente." /SD IDOK
    Abort
  done:
SectionEnd

Section "Uninstall"
  SetShellVarContext current
  ReadRegStr $0 HKCU "${KEY}" "InstallLocation"
  ${If} $0 != "$INSTDIR"
    MessageBox MB_ICONSTOP|MB_OK "Não foi possível confirmar a pasta de instalação." /SD IDOK
    Abort
  ${EndIf}
  !insertmacro Payload CheckRemovable
  SetOutPath "$TEMP"
  !insertmacro Payload RemoveFile
  !insertmacro RemoveEmptyDirectories
  Delete "$SMPROGRAMS\${APP}.lnk"
  IfFileExists "$SMPROGRAMS\${APP}.lnk" busy
  Delete "$INSTDIR\Desinstalar.exe"
  IfFileExists "$INSTDIR\Desinstalar.exe" busy
  DeleteRegKey HKCU "${KEY}"
  RMDir "$INSTDIR"
  Goto done
  busy:
    MessageBox MB_ICONSTOP|MB_OK "Feche o Compound Design e os agentes conectados antes de desinstalar." /SD IDOK
    Abort
  done:
SectionEnd
