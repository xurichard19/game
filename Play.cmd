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
set "CHECK="
for %%M in (inspect study concepts film walk reverse bench roam audit homes armory threshold church) do if /I "%~1"=="%%M" set "CHECK=%%M"
if defined CHECK set "MODE=-windowed"
if /I "%~1"=="windowed" set "MODE=-windowed"
if /I "%MODE%"=="-windowed" set "SIZE=-ResX=1600 -ResY=900"
for %%M in (bench film) do if /I "%CHECK%"=="%%M" set "SIZE=-ResX=1920 -ResY=1080"
if /I "%~1"=="1440p" set "SIZE=-ResX=2560 -ResY=1440"
if /I "%~2"=="1440p" set "SIZE=-ResX=2560 -ResY=1440"
rem Use the current desktop size instead of reusing the last window's dimensions.
if not defined SIZE for /f "tokens=1,2" %%X in ('powershell.exe -NoProfile -NonInteractive -Command "Add-Type -AssemblyName System.Windows.Forms; $b=[System.Windows.Forms.Screen]::PrimaryScreen.Bounds; Write-Output ('{0} {1}' -f $b.Width,$b.Height)"') do set "SIZE=-ResX=%%X -ResY=%%Y"
set "OPTIONS=-game %MODE% %SIZE% -NoSplash -NoLiveCoding -NoScreenMessages -NoP4"
if defined CHECK goto :inspect
start "" "%EDITOR%" "%CD%\BlackthornProject.uproject" %OPTIONS% "-DDC=(EnginePak=InstalledEnginePak,Local)" "-LocalDataCachePath=%CD%\DerivedDataCache"
popd
exit /b 0

:inspect
set "LOG=%CD%\Saved\Logs\Vale%CHECK%.log"
set "TEST=-RenderOffscreen -DunInspect -Vale%CHECK%"
set "AUDIO=-NoSound"
set "FPS=60"
if /I "%CHECK%"=="threshold" set "TEST=%TEST% -ValeHomes"
if /I "%CHECK%"=="armory" set "TEST=%TEST% -ValeHomes"
if /I "%CHECK%"=="threshold" set "AUDIO=-DeterministicAudio"
if /I "%CHECK%"=="threshold" set "FPS=30"
if /I "%CHECK%"=="concepts" set "TEST=%TEST% -ValeStudy"
if /I "%CHECK%"=="church" set "TEST=%TEST% -OrraReview -OrraWalk"
if /I "%CHECK%"=="church" if /I "%~3"=="night" set "TEST=%TEST% -AuditNight"
for %%M in (walk reverse) do if /I "%CHECK%"=="%%M" set "TEST=-nullrhi -DunSmoke -Vale%CHECK%"
"%UE59_ROOT%\Engine\Binaries\Win64\UnrealEditor-Cmd.exe" "%CD%\BlackthornProject.uproject" %OPTIONS% "-DDC=(EnginePak=InstalledEnginePak,Local)" "-LocalDataCachePath=%CD%\DerivedDataCache" -NoZenAutoLaunch %AUDIO% -NoLogTimes -NoAssetRegistryCache -NoAnalytics -NoCrashDialog -NoShaderWorkerDebug -NoVSync %TEST% -UseFixedTimeStep -FPS=%FPS% -unattended -ForceRes "-UserDir=%CD%\Saved\Dev\Vale%CHECK%" "-abslog=%LOG%"
if errorlevel 1 goto :testfail
findstr /I /C:"Failed to compile Material /Game/" /C:"missing usage flag Nanite" /C:"Ensure condition failed" /C:"Fatal error" /C:"BLACKTHORN_MISSING" /C:"VALE_LANDING" /C:"VALE_LEG FAIL" "%LOG%" >nul && goto :testfail
findstr /C:"BLACKTHORN_KIT " "%LOG%" >nul || goto :testfail
for %%M in (walk reverse) do if /I "%CHECK%"=="%%M" (
    findstr /C:"VALE_WALK PASS" "%LOG%" || goto :testfail
    goto :passed
)
if /I "%CHECK%"=="church" (
    findstr /C:"ORRA_CHECK PASS" "%LOG%" || goto :testfail
    findstr /C:"ORRA_PAN " /C:"ORRA_STAIR " /C:"ORRA_LOAD " "%LOG%"
    goto :passed
)
if /I "%CHECK%"=="threshold" (
    findstr /C:"WYND_FILM PASS" "%LOG%" || goto :testfail
    goto :passed
)
if /I "%CHECK%"=="armory" (
    findstr /C:"WYND_ARMORY PASS" "%LOG%" || goto :testfail
    findstr /C:"WYND_PAN " /C:"WYND_LOAD " "%LOG%" || goto :testfail
    goto :passed
)
if /I "%CHECK%"=="homes" (
    findstr /C:"WYND_HOMES PASS 10 doors" "%LOG%" || goto :testfail
    findstr /C:"WYND_CHART PASS" "%LOG%" || goto :testfail
    findstr /C:"WYND_PAN " /C:"WYND_LOAD " "%LOG%" || goto :testfail
    goto :passed
)
if /I "%CHECK%"=="roam" (
    findstr /C:"VALE_ROAM PASS" "%LOG%" || goto :testfail
    findstr /C:"VALE_MIST " /C:"VALE_VAULT " /C:"VALE_RETREAT " "%LOG%"
    goto :passed
)
if /I "%CHECK%"=="audit" (
    findstr /C:"VALE_AUDIT blocked" /C:"VALE_AUDIT FAIL" "%LOG%" >nul && goto :testfail
    findstr /C:"VALE_AUDIT DONE" "%LOG%" || goto :testfail
    goto :passed
)
if /I "%CHECK%"=="bench" (
    findstr /C:"VALE_BENCH PASS" "%LOG%" >nul || goto :testfail
    findstr /C:"VALE_BENCH mean=" "%LOG%" || goto :testfail
    goto :passed
)
if /I "%CHECK%"=="film" (
    findstr /C:"Pass419" "%LOG%" >nul || goto :testfail
    goto :passed
)
findstr /C:"BLACKTHORN_START PASS" "%LOG%" >nul || goto :testfail
if /I "%CHECK%"=="concepts" (
    findstr /R /C:"VALE_VIEW .* FAIL" "%LOG%" >nul && goto :testfail
    findstr /C:"VALE_VIEW LedgeHaar PASS" "%LOG%" >nul || goto :testfail
    goto :passed
)
findstr /C:"BLACKTHORN_VISITS PASS" "%LOG%" >nul || goto :testfail
if /I "%CHECK%"=="study" goto :passed
for %%T in (VALE_WATER DUN_TEST DUN_SETTINGS DUN_LIGHTING BLACKTHORN_WEATHER BLACKTHORN_JUMP) do findstr /C:"%%T PASS" "%LOG%" >nul || goto :testfail
findstr /C:"DUN_INPUT map open=1" "%LOG%" >nul || goto :testfail
findstr /C:"DUN_INPUT map closed=1" "%LOG%" >nul || goto :testfail

:passed
echo Blackthorn Project %CHECK% passed.
popd
exit /b 0

:testfail
echo Check failed. See "%LOG%".
popd
exit /b 1

:failed
echo See README.md for build instructions.
pause
popd
exit /b 1
