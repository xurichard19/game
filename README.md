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

Run `.\Play.cmd cast` to [watch the characters walk High Wynd](docs/assets.md#current-sculpt-review) or `.\Play.cmd crypt` to visit the twelve statues in St Orra's crypt. The angels freeze while in view. Press **N** to compare the outdoor lighting and **H** to hide the minimap.

| Controls | Action |
| --- | --- |
| WASD / Mouse | Move / Look |
| Shift / Space | Sprint / Jump |
| C | Hold to crouch silently. Tap while sprinting for a 0.7-second slide, or keep holding to stay low. Press Space or tap C again at any point to cancel and steer immediately. |
| E | Mount the horse beside you at Market Bridge, dismount on clear ground, use a doorway or take an item at the armory prompt |
| On horseback | W to walk, Shift + W to sprint, A/D or left/right arrows to steer, S to back up, mouse to aim, Space to jump. Weapons use the same controls as on foot. |
| Horseshoe marker | Find the horse on the map and minimap. It wanders near the bridge until ridden, then near the last dismount. |
| 1 / 2 / 3 | Select primary / pistol / knife |
| Mouse wheel | Scroll up toward the primary or down toward the knife. Stops at either end. |
| Left click | Tap for one shot or swing. Hold for automatic fire with a primary or to chain knife swings. |
| R / Q | Reload / Stow or draw the selected item |
| M / H | Open the map / Toggle the minimap |
| N | Cycle through sunrise, night and overcast |
| Esc | Adjust weather, sensitivity and walking speed |

Click a location on the map to fast travel. At a door, face it and press **E** to swing it open. You can wait, walk through or turn back. Walk out the same way without pressing **E** again.

The castle, St Orra's and the 53 homes in [High Wynd](docs/architecture.md#high-wynd-homes) and [Vesper Close](docs/architecture.md#vesper-close) share the outdoor map. At St Orra's, follow the aisle to the compass and turn right. The crypt door opens onto two flights of stone steps beneath the church.

All 43 houses in Vesper Close open with **E**. Watch the corners as you leave the crossing. The Ripper slips away as you approach his house, about 65 m southeast of the map pin. Follow the lane past the smokehouse to a low copper lantern on the right doorpost. Inside, stand at the near end of the wooden hatch, look down and press **E** to open it. You can walk down into the workshop and back up.

The inn, cooper's house, weaver's house and net loft have stairs on the right leading to furnished upper rooms. The [earlier Moon Inn walkthrough](docs/views/WyndWalk.mp4) shows the old door animation.

For the hidden [police armory](docs/views/greywater/armory.jpg), travel to High Wynd, turn just over a quarter turn left and approach the iron-ringed door downhill from the Moon Inn. Press **E** when **Enter the armory** appears.

The back wall holds suppressed ARs on the left, suppressed SMGs in the middle and knives above pistols on the right. Press **E** to collect an item. The AR and SMG share slot **1**. Taking the other primary returns the old one to its original bracket. Your inventory and counts persist through doors and map travel until the session ends.

The first stationary shot lands on the centre dot. The crosshair opens during quick follow-ups and widens further in motion. It closes again as you settle. Each item has its own count, unlimited refills and an automatic reload when empty.

| Drawn item | Shots | Movement speed | Reload |
| --- | ---: | ---: | ---: |
| Knife or empty hands | — | 100% | — |
| Pistol | 12 | 96% | 1.55 s |
| Suppressed SMG | 24 | 92% | 1.82 s |
| Suppressed AR | 30 | 82% | 2.12 s |

A knife swing can scratch a surface under the centre dot up to about 1.67 m from the camera. The marks fade and deal no damage.

[Watch the SMG, AR and Market Bridge sprint at 60 fps](docs/views/WyndPrimary.mp4) · [Watch the knife and pistol](docs/views/WyndSidearm.mp4)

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
