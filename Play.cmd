@echo off
setlocal
pushd "%~dp0"
if not defined UE59_ROOT set "UE59_ROOT=%ProgramFiles%\Epic Games\UE_5.9"
set "EDITOR=%UE59_ROOT%\Engine\Binaries\Win64\UnrealEditor.exe"
if not exist "%EDITOR%" (
    echo Could not find UE 5.9. Set UE59_ROOT to the UE_5.9 folder.
    goto :failed
)
if not exist "Binaries\Win64\UnrealEditor-BlackthornProject.dll" (
    call "%UE59_ROOT%\Engine\Build\BatchFiles\Build.bat" BlackthornProjectEditor Win64 Development "-Project=%CD%\BlackthornProject.uproject" -WaitMutex -NoHotReloadFromIDE
    if errorlevel 1 goto :failed
)
echo Starting Blackthorn Project. The first launch may take some time to prepare shaders.
set "MODE=-fullscreen"
set "SIZE="
if /I "%~1"=="inspect" set "MODE=-windowed"
if /I "%~1"=="windowed" set "MODE=-windowed"
if /I "%MODE%"=="-windowed" set "SIZE=-ResX=1600 -ResY=900"
if /I "%~1"=="1440p" set "SIZE=-ResX=2560 -ResY=1440"
if /I "%~2"=="1440p" set "SIZE=-ResX=2560 -ResY=1440"
rem Use the current desktop size instead of reusing the last window's dimensions.
if not defined SIZE for /f "tokens=1,2" %%X in ('powershell.exe -NoProfile -NonInteractive -Command "Add-Type -AssemblyName System.Windows.Forms; $b=[System.Windows.Forms.Screen]::PrimaryScreen.Bounds; Write-Output ('{0} {1}' -f $b.Width,$b.Height)"') do set "SIZE=-ResX=%%X -ResY=%%Y"
set "OPTIONS=-game %MODE% %SIZE% -NoSplash -NoLiveCoding -NoScreenMessages -NoP4"
if /I "%~1"=="inspect" goto :inspect
start "" "%EDITOR%" "%CD%\BlackthornProject.uproject" %OPTIONS% "-DDC=(EnginePak=InstalledEnginePak,Local)" "-LocalDataCachePath=%CD%\DerivedDataCache"
popd
exit /b 0

:inspect
"%UE59_ROOT%\Engine\Binaries\Win64\UnrealEditor-Cmd.exe" "%CD%\BlackthornProject.uproject" %OPTIONS% "-DDC=(EnginePak=InstalledEnginePak,Local)" "-LocalDataCachePath=%CD%\DerivedDataCache" -NoZenAutoLaunch -RenderOffscreen -DunInspect -UseFixedTimeStep -FPS=60 -unattended -ForceRes "-UserDir=%CD%\Saved\Inspection" "-abslog=%CD%\Saved\Logs\Inspection.log"
if errorlevel 1 exit /b 1
findstr /C:"DUN_TEST PASS" "%CD%\Saved\Logs\Inspection.log" >nul || exit /b 1
findstr /C:"DUN_INPUT map open=1" "%CD%\Saved\Logs\Inspection.log" >nul || exit /b 1
findstr /C:"DUN_INPUT map closed=1" "%CD%\Saved\Logs\Inspection.log" >nul || exit /b 1
findstr /C:"DUN_SETTINGS PASS" "%CD%\Saved\Logs\Inspection.log" >nul || exit /b 1
findstr /C:"DUN_LIGHTING PASS" "%CD%\Saved\Logs\Inspection.log" >nul || exit /b 1
findstr /C:"DUN_STAIRS PASS" "%CD%\Saved\Logs\Inspection.log" >nul || exit /b 1
findstr /C:"BLACKTHORN_CROWN PASS" "%CD%\Saved\Logs\Inspection.log" >nul || exit /b 1
findstr /C:"BLACKTHORN_GALLERY PASS" "%CD%\Saved\Logs\Inspection.log" >nul || exit /b 1
findstr /C:"BLACKTHORN_PASSAGE PASS" "%CD%\Saved\Logs\Inspection.log" >nul || exit /b 1
findstr /C:"BLACKTHORN_START PASS" "%CD%\Saved\Logs\Inspection.log" >nul || exit /b 1
findstr /C:"BLACKTHORN_BRIDGE PASS" "%CD%\Saved\Logs\Inspection.log" >nul || exit /b 1
findstr /C:"BLACKTHORN_WYND PASS" "%CD%\Saved\Logs\Inspection.log" >nul || exit /b 1
findstr /C:"BLACKTHORN_WEATHER PASS" "%CD%\Saved\Logs\Inspection.log" >nul || exit /b 1
findstr /C:"BLACKTHORN_JUMP PASS" "%CD%\Saved\Logs\Inspection.log" >nul || exit /b 1
findstr /C:"BLACKTHORN_VISITS PASS" "%CD%\Saved\Logs\Inspection.log" >nul || exit /b 1
findstr /C:"BLACKTHORN_KIT " "%CD%\Saved\Logs\Inspection.log" >nul || exit /b 1
findstr /C:"BLACKTHORN_MISSING" "%CD%\Saved\Logs\Inspection.log" >nul && exit /b 1
findstr /I /C:"Failed to compile Material /Game/" /C:"Ensure condition failed" /C:"Fatal error" "%CD%\Saved\Logs\Inspection.log" >nul && exit /b 1
echo Blackthorn Project inspection passed.
popd
exit /b 0

:failed
echo See README.md for build instructions.
pause
popd
exit /b 1
