# Blackthorn Project

A first-person walk across one square kilometre of deserted castle grounds in a fictional Scottish landscape. Start beside the inn on High Wynd. Follow the wet cobbles through the Gothic arch, then turn back up the staircase on the valley side for the [view from the bridge](docs/views/Bridge.png).

![A quiet house on High Wynd](docs/views/YardClose.png)

Turn left at the starting point. Beside the [iron-bound doors](docs/views/YardDoor.jpg), someone has stacked [split wood](docs/views/YardWood.jpg) under a low shelter. An earthenware basin sits on the [wash stand](docs/views/YardBench.jpg). A tied sack leans against the [cask by the drain](docs/views/YardStores.jpg).

Press **V** to return to the inn, **N** for the night view above and **H** to hide the minimap. See the [same doorway at sunrise](docs/views/YardDay.jpg) or [look along the street](docs/views/MoonInn.png). Press **T** to explore the market lane leading to the [chapter house](docs/views/ChapterHouse.png). Press **B** for the stair 134 metres above the valley.

[The Crown](docs/views/Crown.png) · [Rooftop walk](docs/views/Gallery.png) · [Fir Wood](docs/views/Forest.png) · [Old Town](docs/views/OldTown.png) · [Gatehouse](docs/views/Portal.png) · [Map](docs/views/Chart.png) · [Settings](docs/views/Settings.png)

## Play on Windows

Open **Play.cmd** to start fullscreen at your desktop resolution. Use `.\Play.cmd windowed` for a 1600 × 900 window or `.\Play.cmd windowed 1440p` for a 2560 × 1440 window. The existing `.\Play.cmd 1440p` shortcut requests fullscreen. The first launch can take longer while Unreal prepares shaders. Opening **BlackthornProject.uproject** starts the editor. Press Play to generate the world.

| Control | Action |
| --- | --- |
| Mouse and WASD | Look and walk |
| Left Shift | Sprint at twice walking speed |
| Space | Jump while on the ground |
| V | Return to High Wynd by the inn |
| C | Visit the Crown, the highest walkable terrace |
| B | Return to the stair overlook |
| G | Return to the grounds on the south road |
| F | Travel to a clearing in Fir Wood |
| T | Travel to Vesper Close in Old Town |
| N | Switch between foggy sunrise and a clearer moonlit night |
| H | Hide or restore the minimap |
| M | Open or close the estate map |
| Left click on the map | Travel to open ground or a gold destination |
| Right click on the map | Close the map |
| Esc | Open settings, resume, or close the map |

In **Settings**, drag the sliders for sensitivity (10-300%) and walking speed (2-8 m/s). Choose **Day** or **Night** and set the weather to **After rain**, **Light rain** or **Downpour**. Tab and the arrow keys also work. **Resume** or **Esc** saves settings. **Defaults** restores 100% sensitivity, 5 m/s, Day and After rain.

The sun and moon stay fixed. Preferences persist between launches. Position resets to High Wynd. Reach the Crown by fast travel. Building interiors remain closed and the distant viaduct is scenery.

![Ferns and scanned rock outcrops below the firs](docs/views/Forest.png)

## Build from source

The local prototype runs with the compiled editor module. A fresh checkout needs Epic's Windows build of UE 5.9, the MSVC x64 compiler, Windows SDK and the .NET Framework SDK for Unreal's editor build checks. Set `UE59_ROOT` if the engine is outside its default folder. Run this from the project root in PowerShell after changing C++ files.

```powershell
$ue = if ($env:UE59_ROOT) { $env:UE59_ROOT } else { "$env:ProgramFiles\Epic Games\UE_5.9" }
& "$ue\Engine\Build\BatchFiles\Build.bat" BlackthornProjectEditor Win64 Development "-Project=$PWD\BlackthornProject.uproject" -WaitMutex -NoHotReloadFromIDE
if ($LASTEXITCODE -eq 0) { .\Play.cmd }
```

The imported mesh, material and texture assets are included. Playing requires no asset accounts, Blender or standalone Python. See [asset credits](docs/assets.md), [architecture and checks](docs/architecture.md) and [roadmap](docs/roadmap.md).
