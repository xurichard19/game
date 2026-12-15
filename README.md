# Blackthorn Project

A first-person walk across one square kilometre of abandoned castle grounds in a fictional Scottish landscape. Start on the wet stone stair 134 metres above the valley. The Crown, a higher terrace around the central spire, looks out over the canal and Old Town.

![Moonlight on the citadel staircase in Unreal Engine](docs/views/OverlookNight.png)

[The Crown](docs/views/Crown.png) · [Rooftop walk](docs/views/Gallery.png) · [Fir Wood](docs/views/Forest.png) · [Old Town](docs/views/OldTown.png) · [Gatehouse](docs/views/Portal.png) · [Map](docs/views/Chart.png) · [Settings](docs/views/Settings.png)

## Play on Windows

Open **Play.cmd** from this folder. It launches Unreal Engine 5.9 in a 1600 × 900 window. To request 2560 × 1440, run `.\Play.cmd 1440p` from PowerShell in the project folder. The first launch can take longer while Unreal prepares shaders. Opening **BlackthornProject.uproject** starts the editor. Press Play to generate the world.

| Control | Action |
| --- | --- |
| Mouse and WASD | Look and walk |
| Left Shift | Sprint at twice walking speed |
| Space | Jump while on the ground |
| C | Visit the Crown, the highest walkable terrace |
| B | Return to the stair overlook |
| G | Return to the grounds on the south road |
| F | Travel to a clearing in Fir Wood |
| T | Travel to a street in Old Town |
| N | Switch between foggy sunrise and a clearer moonlit night |
| H | Hide or restore the minimap |
| M | Open or close the estate map |
| Left click on the map | Travel to open ground or a gold destination |
| Right click on the map | Close the map |
| Esc | Open settings, resume, or close the map |

In **Settings**, drag the sliders for sensitivity (10–300%) and walking speed (2–8 m/s). Click **Day** or **Night** to preview the light immediately. Tab and the arrow keys also work. **Resume** or **Esc** saves settings. **Defaults** restores 100% sensitivity, 5 m/s and Day.

The sun and moon stay fixed. Preferences persist between launches. Position resets to the stair overlook. The Crown is reached by fast travel. Building interiors remain closed.

![Ferns and scanned rock outcrops below the firs](docs/views/Forest.png)

## Build from source

The local prototype runs with the compiled editor module. A fresh checkout needs Epic's Windows build of UE 5.9, the MSVC x64 compiler, Windows SDK and the .NET Framework SDK for Unreal's editor build checks. Set `UE59_ROOT` if the engine is outside its default folder. Run this from the project root in PowerShell after changing C++ files.

```powershell
$ue = if ($env:UE59_ROOT) { $env:UE59_ROOT } else { "$env:ProgramFiles\Epic Games\UE_5.9" }
& "$ue\Engine\Build\BatchFiles\Build.bat" BlackthornProjectEditor Win64 Development "-Project=$PWD\BlackthornProject.uproject" -WaitMutex -NoHotReloadFromIDE
if ($LASTEXITCODE -eq 0) { .\Play.cmd }
```

The imported mesh, material and texture assets are included. Playing requires no asset accounts, Blender or standalone Python. See [asset credits](docs/assets.md), [architecture and checks](docs/architecture.md) and [roadmap](docs/roadmap.md).
