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
if /I "%~1"=="primary" set "CHECK=primary"
if /I "%~1"=="horsecheck" set "CHECK=horsecheck"
if /I "%~1"=="villagecheck" set "CHECK=villagecheck"
if /I "%~1"=="hollows" set "CHECK=hollows"
if /I "%~1"=="hollowwalk" set "CHECK=hollowwalk"
if /I "%~1"=="regentcheck" set "CHECK=regentcheck"
for %%M in (inspect study concepts film walk reverse bench turns roam audit homes armory sidearm echo threshold church keep castcheck castreel stairreel cryptcheck vespercheck cellarcheck) do if /I "%~1"=="%%M" set "CHECK=%%M"
if defined CHECK set "MODE=-windowed"
if /I "%~1"=="windowed" set "MODE=-windowed"
if /I "%MODE%"=="-windowed" set "SIZE=-ResX=1600 -ResY=900"
for %%M in (bench turns film) do if /I "%CHECK%"=="%%M" set "SIZE=-ResX=1920 -ResY=1080"
if /I "%~1"=="1440p" set "SIZE=-ResX=2560 -ResY=1440"
if /I "%~2"=="1440p" set "SIZE=-ResX=2560 -ResY=1440"
if /I "%CHECK%"=="horsecheck" if /I "%~2"=="1080p" set "SIZE=-ResX=1920 -ResY=1080"
if /I "%CHECK%"=="villagecheck" if /I "%~2"=="1080p" set "SIZE=-ResX=1920 -ResY=1080"
if /I "%CHECK%"=="hollows" if /I "%~2"=="1080p" set "SIZE=-ResX=1920 -ResY=1080"
if /I "%CHECK%"=="regentcheck" if /I "%~2"=="1080p" set "SIZE=-ResX=1920 -ResY=1080"
rem Use the current desktop size instead of reusing the last window's dimensions.
if not defined SIZE for /f "tokens=1,2" %%X in ('powershell.exe -NoProfile -NonInteractive -Command "Add-Type -AssemblyName System.Windows.Forms; $b=[System.Windows.Forms.Screen]::PrimaryScreen.Bounds; Write-Output ('{0} {1}' -f $b.Width,$b.Height)"') do set "SIZE=-ResX=%%X -ResY=%%Y"
rem Gameplay loads packages by path. Keep asset discovery and Python for the editor and import tools.
set "OPTIONS=-game %MODE% %SIZE% -NoSplash -NoLiveCoding -NoScreenMessages -NoP4 -AssetGatherAll=false -DisablePython"
if /I "%~1"=="cast" set "OPTIONS=%OPTIONS% -ValeCast"
if /I "%~1"=="villagers" set "OPTIONS=%OPTIONS% -ValeVillagers"
if /I "%~1"=="wynd" set "OPTIONS=%OPTIONS% -WyndVillage"
if /I "%~1"=="horse" set "OPTIONS=%OPTIONS% -ValeHorse"
if /I "%~1"=="regent" set "OPTIONS=%OPTIONS% -RegentVisit"
if /I "%~1"=="stairs" set "OPTIONS=%OPTIONS% -ValeCast -WyndSteps"
if /I "%~1"=="crypt" set "OPTIONS=%OPTIONS% -ValeCrypt"
if /I "%~1"=="vesper" set "OPTIONS=%OPTIONS% -ValeVesper"
if defined CHECK goto :inspect
start "" "%EDITOR%" "%CD%\BlackthornProject.uproject" %OPTIONS% "-DDC=(EnginePak=InstalledEnginePak,Local)" "-LocalDataCachePath=%CD%\DerivedDataCache"
popd
exit /b 0

:inspect
set "RUN=Vale%CHECK%"
if /I "%CHECK%"=="villagecheck" for %%M in (night film bench wynd wyndnight wyndfilm wyndtest wyndbench) do if /I "%~3"=="%%M" set "RUN=Valevillage%%M"
if /I "%CHECK%"=="horsecheck" if /I "%~3"=="night" set "RUN=Valehorsenight"
if /I "%CHECK%"=="horsecheck" if /I "%~3"=="bench" set "RUN=Valehorsebench"
if /I "%CHECK%"=="horsecheck" if /I "%~3"=="visit" set "RUN=Valehorsevisit"
if /I "%CHECK%"=="horsecheck" if /I "%~3"=="wind" set "RUN=Valehorsewind"
if /I "%CHECK%"=="horsecheck" if /I "%~3"=="wynd" set "RUN=Valehorsewynd"
if /I "%CHECK%"=="horsecheck" if /I "%~3"=="bridge" set "RUN=Valehorsebridge"
if /I "%CHECK%"=="horsecheck" if /I "%~3"=="bridge" for %%M in (night feet film) do if /I "%~4"=="%%M" set "RUN=Valehorsebridge%%M"
if /I "%CHECK%"=="horsecheck" if /I "%~3"=="ride" set "RUN=Valehorseride"
if /I "%CHECK%"=="horsecheck" if /I "%~3"=="ride" if /I "%~4"=="night" set "RUN=Valehorseridenight"
if /I "%CHECK%"=="horsecheck" if /I "%~3"=="ride" if /I "%~4"=="stride" set "RUN=Valehorsestride"
if /I "%CHECK%"=="horsecheck" if /I "%~3"=="ride" if /I "%~4"=="profile" set "RUN=Valehorseprofile"
if /I "%CHECK%"=="horsecheck" if /I "%~3"=="ride" for %%M in (arms rifle compact roads stay reins) do if /I "%~4"=="%%M" set "RUN=Valehorse%%M"
if /I "%CHECK%"=="horsecheck" if /I "%~3"=="wynd" if /I "%~4"=="night" set "RUN=Valehorsewyndnight"
if /I "%CHECK%"=="horsecheck" if /I "%~3"=="wynd" if /I "%~4"=="feet" set "RUN=Valehorsewyndfeet"
if /I "%CHECK%"=="castcheck" if /I "%~3"=="night" set "RUN=Valecastnight"
if /I "%CHECK%"=="stairreel" if /I "%~3"=="night" set "RUN=Valestairnight"
if /I "%CHECK%"=="vespercheck" if /I "%~3"=="night" set "RUN=Valevespernight"
if /I "%CHECK%"=="hollows" if /I "%~3"=="night" set "RUN=Valehollowsnight"
set "LOG=%CD%\Saved\Logs\%RUN%.log"
set "TEST=-RenderOffscreen -DunInspect -Vale%CHECK%"
set "AUDIO=-NoSound"
set "FPS=60"
if /I "%CHECK%"=="villagecheck" (
    set "FPS=30"
    set "OPTIONS=%OPTIONS% -ModelContextProtocolPort=8071"
    set "TEST=-RenderOffscreen -DunInspect -ValeVillagers -VillageStills"
    if /I "%~3"=="night" set "TEST=-RenderOffscreen -DunInspect -ValeVillagers -VillageStills -AuditNight"
    if /I "%~3"=="film" set "TEST=-RenderOffscreen -DunInspect -ValeVillagers"
    if /I "%~3"=="bench" set "TEST=-RenderOffscreen -DunInspect -ValeVillagers -VillageBench"
    if /I "%~3"=="wynd" set "TEST=-RenderOffscreen -DunInspect -WyndVillage -VillageStills"
    if /I "%~3"=="wyndnight" set "TEST=-RenderOffscreen -DunInspect -WyndVillage -VillageStills -AuditNight"
    if /I "%~3"=="wyndtest" set "TEST=-nullrhi -DunInspect -WyndVillage -VillageFeet"
    if /I "%~3"=="wyndfilm" set "TEST=-RenderOffscreen -DunInspect -WyndVillage"
    if /I "%~3"=="wyndbench" set "TEST=-RenderOffscreen -DunInspect -WyndVillage -VillageBench"
)
if /I "%CHECK%"=="hollows" set "TEST=%TEST% -HollowsCheck"
if /I "%CHECK%"=="hollows" if /I "%~3"=="night" set "TEST=%TEST% -AuditNight"
if /I "%CHECK%"=="hollows" if /I "%~3"=="bench" set "TEST=%TEST% -HollowsTiming"
if /I "%CHECK%"=="hollowwalk" set "TEST=-nullrhi -DunInspect -HollowsCheck -HollowsWalk"
if /I "%CHECK%"=="regentcheck" (
    set "TEST=-RenderOffscreen -DunInspect -RegentCheck"
    if /I "%~3"=="night" set "TEST=-RenderOffscreen -DunInspect -RegentCheck -AuditNight"
    if /I "%~3"=="cart" set "TEST=-nullrhi -DunInspect -RegentCheck -RegentTrail=0"
    if /I "%~3"=="cleft" set "TEST=-nullrhi -DunInspect -RegentCheck -RegentTrail=1"
    if /I "%~3"=="ward" set "TEST=-nullrhi -DunInspect -RegentCheck -RegentTrail=2"
    if /I "%~3"=="basin" set "TEST=-nullrhi -DunInspect -RegentCheck -RegentBasin"
    if /I "%~3"=="dynamics" set "TEST=-nullrhi -DunInspect -RegentCheck -RegentDynamics"
    if /I "%~3"=="stance" (
        set "TEST=-RenderOffscreen -DunInspect -RegentCheck -RegentPortrait -RegentTrail=2"
        if /I "%~4"=="cart" set "TEST=-RenderOffscreen -DunInspect -RegentCheck -RegentPortrait -RegentTrail=0"
        if /I "%~4"=="cleft" set "TEST=-RenderOffscreen -DunInspect -RegentCheck -RegentPortrait -RegentTrail=1"
    )
    if /I "%~3"=="fists" (
        set "TEST=-RenderOffscreen -DunInspect -RegentCheck -RegentFists"
        if /I "%~4"=="evade" set "TEST=-nullrhi -DunInspect -RegentCheck -RegentFists -RegentEvade"
        if /I "%~4"=="sidestep" set "TEST=-nullrhi -DunInspect -RegentCheck -RegentFists -RegentDodgeKick"
        if /I "%~4"=="pitch" set "TEST=-RenderOffscreen -DunInspect -RegentCheck -RegentFists -RegentPitch"
        if /I "%~4"=="eyes" (
            set "TEST=-RenderOffscreen -DunInspect -RegentCheck -RegentFists -RegentFilm -RegentEyes"
            set "AUDIO=-DeterministicAudio -AudioCallbackBufferFrameSize=400"
        )
        if /I "%~4"=="night" set "TEST=-RenderOffscreen -DunInspect -RegentCheck -RegentFists -AuditNight"
        if /I "%~4"=="film" (
            set "TEST=-RenderOffscreen -DunInspect -RegentCheck -RegentFists -RegentFilm"
            set "AUDIO=-DeterministicAudio -AudioCallbackBufferFrameSize=400"
        )
    )
    if /I "%~3"=="film" (
        set "TEST=-RenderOffscreen -DunInspect -RegentCheck -RegentFilm"
        set "AUDIO=-DeterministicAudio -AudioCallbackBufferFrameSize=400"
    )
    set "FPS=30"
    if /I "%~3"=="fists" if /I "%~4"=="evade" set "FPS=60"
    if /I "%~3"=="fists" if /I "%~4"=="pitch" set "FPS=120"
)
if /I "%CHECK%"=="horsecheck" (
    set "FPS=30"
    if /I "%~3"=="night" set "TEST=%TEST% -AuditNight"
    if /I "%~3"=="film" set "TEST=%TEST% -HorseFilm"
    if /I "%~3"=="wind" set "TEST=%TEST% -HorseWind"
    if /I "%~3"=="bench" set "TEST=%TEST% -HorseBench -HorseReference=%~4"
    if /I "%~3"=="visit" set "TEST=%TEST% -ValeHorse"
    if /I "%~3"=="ride" set "TEST=%TEST% -HorseRide"
    if /I "%~3"=="ride" if /I "%~4"=="night" set "TEST=%TEST% -HorseRide -AuditNight"
    if /I "%~3"=="ride" if /I "%~4"=="film" set "TEST=%TEST% -HorseRide -HorseFilm"
    if /I "%~3"=="ride" if /I "%~4"=="stride" set "TEST=%TEST% -HorseRide -HorseStride"
    if /I "%~3"=="ride" if /I "%~4"=="profile" set "TEST=%TEST% -HorseRide -HorseStride -HorseProfile"
    if /I "%~3"=="ride" if /I "%~4"=="roads" set "TEST=-nullrhi -DunInspect -Valehorsecheck -HorseRide -HorseRoads"
    if /I "%~3"=="ride" if /I "%~4"=="stay" set "TEST=-nullrhi -DunInspect -Valehorsecheck -HorseRide -HorseStay"
    if /I "%~3"=="ride" if /I "%~4"=="reins" (
        set "FPS=60"
        set "AUDIO=-DeterministicAudio"
        set "TEST=%TEST% -HorseRide -HorseArms -HorseStride -HorseMix -AudioCallbackBufferFrameSize=400"
        if /I "%~5"=="film" set "TEST=%TEST% -HorseRide -HorseArms -HorseStride -HorseMix -AudioCallbackBufferFrameSize=400 -HorseFilm"
    )
    if /I "%~3"=="ride" for %%M in (arms rifle compact) do if /I "%~4"=="%%M" (
        set "FPS=60"
        set "AUDIO=-DeterministicAudio"
        set "TEST=%TEST% -HorseRide -Horse%%M -HorseMix -HorseSound -AudioCallbackBufferFrameSize=400"
        if /I "%~5"=="film" set "TEST=%TEST% -HorseRide -Horse%%M -HorseMix -HorseSound -AudioCallbackBufferFrameSize=400 -HorseFilm"
    )
    for %%M in (bridge wynd) do if /I "%~3"=="%%M" (
        set "TEST=%TEST% -HorseWynd"
        if /I "%~4"=="night" set "TEST=%TEST% -HorseWynd -AuditNight"
        if /I "%~4"=="film" set "TEST=%TEST% -HorseWynd -HorseFilm"
        if /I "%~4"=="feet" set "TEST=%TEST% -HorseWynd -HorseFeet -HorseFilm"
    )
)
if /I "%CHECK%"=="castcheck" set "TEST=%TEST% -ValeCast -ValeAudit -AuditRoute=Tools/Figures/CastRoute.txt"
if /I "%CHECK%"=="castcheck" if /I "%~3"=="night" set "TEST=%TEST% -AuditNight"
if /I "%CHECK%"=="cryptcheck" set "TEST=%TEST% -ValeCrypt -ValeAudit -AuditRoute=Tools/Figures/CryptRoute.txt"
if /I "%CHECK%"=="castreel" (
    set "TEST=%TEST% -ValeCast"
    set "FPS=30"
)
if /I "%CHECK%"=="stairreel" (
    set "TEST=%TEST% -ValeCast -ValeCastReel -WyndSteps"
    set "FPS=30"
)
if /I "%CHECK%"=="stairreel" if /I "%~3"=="night" set "TEST=%TEST% -AuditNight -FigureStills"
if /I "%CHECK%"=="cellarcheck" set "TEST=%TEST% -ValeVesper -ValeHomes"
if /I "%CHECK%"=="cellarcheck" set "AUDIO=-DeterministicAudio -AudioCallbackBufferFrameSize=400"
if /I "%CHECK%"=="cellarcheck" if /I "%~3"=="film" set "TEST=%TEST% -CellarFilm"
if /I "%CHECK%"=="vespercheck" (
    set "TEST=%TEST% -ValeVesper -ValeHomes"
)
if /I "%CHECK%"=="vespercheck" if /I "%~3"=="film" set "TEST=%TEST% -VesperFilm"
if /I "%CHECK%"=="vespercheck" if /I "%~3"=="night" set "TEST=%TEST% -AuditNight -FigureStills"
for %%M in (stairreel castreel vespercheck) do if /I "%CHECK%"=="%%M" if /I "%~3"=="stills" set "TEST=%TEST% -FigureStills"
if /I "%CHECK%"=="threshold" set "TEST=%TEST% -ValeHomes"
if /I "%CHECK%"=="armory" set "TEST=%TEST% -ValeHomes"
if /I "%CHECK%"=="threshold" set "AUDIO=-DeterministicAudio"
if /I "%CHECK%"=="roam" set "AUDIO=-DeterministicAudio"
if /I "%CHECK%"=="threshold" set "FPS=30"
if /I "%CHECK%"=="echo" (
    set "TEST=%TEST% -ValeHomes -AudioCallbackBufferFrameSize=400"
    set "AUDIO=-DeterministicAudio"
)
for %%M in (sidearm primary) do if /I "%CHECK%"=="%%M" (
    set "TEST=%TEST% -ValeHomes"
    if /I "%~2"=="reel" set "TEST=%TEST% -ValeHomes -ValeReel -AudioCallbackBufferFrameSize=400"
    set "AUDIO=-DeterministicAudio"
    if /I not "%~2"=="reel" set "FPS=30"
)
if /I "%CHECK%"=="primary" if /I "%~2"=="steady" (
    set "TEST=%TEST% -ValeSteady"
    set "FPS=60"
)
if /I "%CHECK%"=="concepts" set "TEST=%TEST% -ValeStudy"
if /I "%CHECK%"=="church" set "TEST=%TEST% -OrraReview -OrraWalk"
if /I "%CHECK%"=="church" if /I "%~3"=="night" set "TEST=%TEST% -AuditNight"
if /I "%CHECK%"=="keep" if /I "%~3"=="night" set "TEST=%TEST% -AuditNight"
for %%M in (walk reverse) do if /I "%CHECK%"=="%%M" set "TEST=-nullrhi -DunSmoke -Vale%CHECK%"
set "TIMING=-UseFixedTimeStep -FPS=%FPS%"
if /I "%CHECK%"=="turns" set "TIMING="
if /I "%CHECK%"=="villagecheck" if /I "%~3"=="bench" set "TIMING="
if /I "%CHECK%"=="villagecheck" if /I "%~3"=="wyndbench" set "TIMING="
"%UE59_ROOT%\Engine\Binaries\Win64\UnrealEditor-Cmd.exe" "%CD%\BlackthornProject.uproject" %OPTIONS% "-DDC=(EnginePak=InstalledEnginePak,Local)" "-LocalDataCachePath=%CD%\DerivedDataCache" -NoZenAutoLaunch %AUDIO% -NoLogTimes -NoAssetRegistryCache -NoAnalytics -NoCrashDialog -NoShaderWorkerDebug -NoVSync %TEST% %TIMING% -unattended -ForceRes "-UserDir=%CD%\Saved\Dev\%RUN%" "-abslog=%LOG%"
if errorlevel 1 goto :testfail
findstr /I /C:"Failed to compile Material /Game/" /C:"missing usage flag Nanite" /C:"Ensure condition failed" /C:"Fatal error" /C:"BLACKTHORN_MISSING" /C:"VALE_LANDING" /C:"VALE_LEG FAIL" "%LOG%" >nul && goto :testfail
findstr /C:"BLACKTHORN_KIT " "%LOG%" >nul || goto :testfail
if /I "%CHECK%"=="villagecheck" (
    findstr /C:"VILLAGE_WALK FAIL" "%LOG%" >nul && goto :testfail
    if /I "%~3"=="wyndbench" (
        findstr /C:"VILLAGE_COST bodies=0" "%LOG%" || goto :testfail
        findstr /C:"VILLAGE_COST bodies=1" "%LOG%" || goto :testfail
        goto :passed
    )
    if /I "%~3"=="bench" (
        findstr /C:"VILLAGE_COST bodies=0" "%LOG%" || goto :testfail
        findstr /C:"VILLAGE_COST bodies=3" "%LOG%" || goto :testfail
    ) else (
        findstr /C:"VILLAGE_WALK PASS" "%LOG%" || goto :testfail
    )
    goto :passed
)
if /I "%CHECK%"=="regentcheck" (
    findstr /C:"REGENT_CHECK PASS" "%LOG%" || goto :testfail
    findstr /C:"REGENT_CHECK FAIL" "%LOG%" >nul && goto :testfail
    for %%P in (cart cleft ward) do if /I "%~3"=="%%P" (
        findstr /C:"REGENT_PIVOT PASS" "%LOG%" || goto :testfail
        findstr /C:"REGENT_GUARD PASS" "%LOG%" || goto :testfail
        findstr /C:"REGENT_PLANT PASS" "%LOG%" || goto :testfail
        findstr /C:"REGENT_RETURN PASS" "%LOG%" || goto :testfail
    )
    goto :passed
)
for %%M in (hollows hollowwalk) do if /I "%CHECK%"=="%%M" (
    findstr /C:"HOLLOWS_BUILD " /C:"HOLLOW_PROBES " /C:"HOLLOW_WATER " /C:"HOLLOW_TIME " "%LOG%"
    findstr /C:"HOLLOWS_CHECK PASS" "%LOG%" || goto :testfail
    goto :passed
)
if /I "%CHECK%"=="horsecheck" (
    findstr /C:"HORSE_REVIEW PASS" "%LOG%" || goto :testfail
    goto :passed
)
if /I "%CHECK%"=="cellarcheck" (
    findstr /C:"CELLAR_REVIEW PASS" "%LOG%" || goto :testfail
    goto :passed
)
if /I "%CHECK%"=="vespercheck" (
    findstr /C:"VESPER_REVIEW PASS" "%LOG%" || goto :testfail
    goto :passed
)
if /I "%CHECK%"=="cryptcheck" (
    findstr /C:"CRYPT_CAST statues=12" "%LOG%" || goto :testfail
    findstr /C:"VALE_AUDIT blocked" /C:"VALE_AUDIT FAIL" /C:"FIGURE_JOINT_MISMATCH" "%LOG%" >nul && goto :testfail
    findstr /C:"VALE_AUDIT DONE stops=6" "%LOG%" || goto :testfail
    goto :passed
)
if /I "%CHECK%"=="stairreel" (
    findstr /C:"WYND_IK " /C:"WYND_STAIRS" "%LOG%"
    findstr /C:"WYND_STAIR_REEL PASS" "%LOG%" || goto :testfail
    goto :passed
)
if /I "%CHECK%"=="castreel" (
    findstr /C:"FIGURE_REEL PASS" "%LOG%" || goto :testfail
    findstr /C:"FIGURE_JOINT_MISMATCH" /C:"FIGURE_CHANGED" "%LOG%" >nul && goto :testfail
    findstr /C:"FIGURE_REVIEW " /C:"CRYPT_CAST " "%LOG%"
    goto :passed
)
if /I "%CHECK%"=="castcheck" (
    findstr /C:"VALE_AUDIT blocked" /C:"VALE_AUDIT FAIL" "%LOG%" >nul && goto :testfail
    findstr /C:"VALE_AUDIT DONE stops=5" "%LOG%" >nul || goto :testfail
    for %%M in (ValeBenediction ValeLament ValeKnight ValeSorcerer ValeWatchman ValeWatcher) do findstr /C:"WYND_CAST %%M " "%LOG%" || goto :testfail
    goto :passed
)
for %%M in (walk reverse) do if /I "%CHECK%"=="%%M" (
    findstr /C:"VALE_WALK PASS" "%LOG%" || goto :testfail
    goto :passed
)
if /I "%CHECK%"=="church" (
    findstr /C:"ORRA_CHECK PASS" "%LOG%" || goto :testfail
    findstr /C:"ORRA_PAN " /C:"ORRA_STAIR " /C:"ORRA_LOAD " "%LOG%"
    goto :passed
)
if /I "%CHECK%"=="keep" (
    findstr /C:"KEEP_CHECK PASS" "%LOG%" || goto :testfail
    findstr /C:"KEEP_PAN " /C:"KEEP_STAIR " /C:"KEEP_LOAD " "%LOG%"
    goto :passed
)
if /I "%CHECK%"=="threshold" (
    findstr /C:"WYND_FILM PASS" "%LOG%" || goto :testfail
    goto :passed
)
if /I "%CHECK%"=="echo" (
    findstr /C:"WYND_ECHO_" "%LOG%"
    findstr /C:"WYND_ECHO PASS" "%LOG%" || goto :testfail
    goto :passed
)
if /I "%CHECK%"=="primary" (
    findstr /C:"WYND_PRIMARY PASS" "%LOG%" || goto :testfail
    findstr /C:"WYND_PRIMARY_CHECK" /C:"WYND_LOAD " "%LOG%"
    goto :passed
)
if /I "%CHECK%"=="sidearm" (
    findstr /C:"WYND_SIDEARM PASS" "%LOG%" || goto :testfail
    findstr /C:"WYND_LOAD " /C:"WYND_ITEM " "%LOG%"
    goto :passed
)
if /I "%CHECK%"=="armory" (
    findstr /C:"WYND_ARMORY PASS" "%LOG%" || goto :testfail
    findstr /C:"WYND_PAN " /C:"WYND_LOAD " "%LOG%" || goto :testfail
    goto :passed
)
if /I "%CHECK%"=="homes" (
    findstr /C:"WYND_HOMES PASS " "%LOG%" || goto :testfail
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
if /I "%CHECK%"=="turns" (
    findstr /C:"VALE_TURNS PASS" "%LOG%" || goto :testfail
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
