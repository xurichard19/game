# Blackthorn Project

First-person exploration game set in Greywater Vale, a deserted Scottish town.

C++ · Unreal Engine 5.9 · Blender + Python · Procedural Mesh Component · Lumen · DirectX 12

[Watch the walkthrough (14s)](docs/views/GreywaterWalk.mp4) · [Map](docs/views/ValeChart.jpg) · [Concept art](docs/design/README.md)

[![Sunrise over Greywater Vale from Market Bridge](docs/views/greywater/market-bridge.jpg)](docs/views/GreywaterWalk.mp4)

| ![Stone steps beneath the timber gallery](docs/views/greywater/high-wynd.jpg)<br>High Wynd | ![Lanterns along the river at night](docs/views/greywater/quay.jpg)<br>The Quay |
| :---: | :---: |
| ![Castle turrets above the valley at sunrise](docs/views/greywater/crown-stair.jpg)<br>**Crown Stair** | ![St Orra’s spires above the mist](docs/views/greywater/the-ledge.jpg)<br>**The Ledge** |
| ![The bridge leading to St Orra’s](docs/views/greywater/high-arch.jpg)<br>**High Arch** | ![Woodland trail through the firs](docs/views/greywater/fir-wood.jpg)<br>**Fir Wood** |

## Play on Windows

Run `Play.cmd` for fullscreen or `.\Play.cmd windowed` for windowed mode. The first launch builds the game and prepares shaders.

| Controls | Action |
| --- | --- |
| WASD / Mouse | Move / Look |
| Shift / Space | Sprint / Jump |
| C | Toggle crouch. Press while sprinting to slide, then press again to stand. |
| E | Enter or leave at a marked doorway |
| M / H | Open the map / Toggle the minimap |
| N | Cycle through sunrise, night and overcast |
| Esc | Adjust weather, sensitivity and walking speed |

Click a location on the map to fast travel. At [High Wynd](docs/architecture.md#high-wynd-homes), walk up to one of the ten street doors and face it until the prompt appears. Press **E** to enter. The door behind you leads back to the same spot on the steps.

[Walk through the Moon Inn with sound](docs/views/WyndWalk.mp4). The inn, cooper’s house, weaver’s house and net loft have stairs on the right leading to furnished upper rooms.

For the hidden [police armory](docs/views/greywater/armory.jpg), travel to High Wynd, turn just over a quarter turn left and approach the iron-ringed door downhill from the Moon Inn. Press **E** when **Enter the armory** appears.

<details>
<summary>Build from source</summary>

Install Unreal Engine 5.9, MSVC x64, the Windows SDK and the .NET Framework SDK. Set `UE59_ROOT` if Unreal is installed outside the default directory.

After changing C++, run this from the project root in PowerShell.

```powershell
$ue = if ($env:UE59_ROOT) { $env:UE59_ROOT } else { "$env:ProgramFiles\Epic Games\UE_5.9" }
& "$ue\Engine\Build\BatchFiles\Build.bat" BlackthornProjectEditor Win64 Development "-Project=$PWD\BlackthornProject.uproject" -WaitMutex -NoHotReloadFromIDE
if ($LASTEXITCODE -eq 0) { .\Play.cmd }
```

</details>

[Architecture](docs/architecture.md) · [Roadmap](docs/roadmap.md) · [Asset credits](docs/assets.md)
