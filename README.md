# Blackthorn Project

Explore Greywater Vale, a deserted Scottish castle town built into both sides of a gorge. The first-person walk covers one square kilometre. Begin on Market Bridge and look upstream for the waterwheel, the narrow High Arch, the keep to the west and St Orra's three stone spires to the east.

![Market Bridge and the upper wards](docs/views/ValeMarket.jpg)

[Watch the 14-second walk](docs/views/GreywaterWalk.mp4) or [compare 24 views from earlier builds](docs/design/Compare.html). The gallery includes the four original paintings. The [interactive region map](docs/design/Greywater-Gothic.html) shows the original plan.

Follow the gold route on the [map](docs/views/ValeChart.jpg) west through [High Wynd](docs/views/ValeWynd.jpg). The old inn stands on the left below the covered gallery. Climb the hairpins to the keep and turn up the Crown Stair for [the view over the town](docs/views/ValeCrown.jpg). Continue north off the summit terrace and take the right fork at the saddle. The path curves under a rock overhang facing St Orra's. To go straight there, press **M**, choose **The Ledge** and press **N** to choose the light.

![High Wynd under overcast skies with the new gallery, recessed windows and lantern over the steps](docs/views/HighWyndOvercast.png)

For this view, press **M**, select **High Wynd** and cycle **N** to Overcast. Walk up past the draper's cart and look back at the light on the wet paving. Switch to Night to see how the lamp under the gallery picks out the stair turn.

Back in the castle ward, cross [High Arch](docs/views/ValeArch.jpg) to visit the cathedral. Take the old trail through [Fir Wood](docs/design/Compare.html#Forest) into the [eastern fields](docs/design/Compare.html#EastFields). Downstream, the channel widens into the shallows at [South Ford](docs/design/Compare.html#Shore).

These 1440p captures show the [moonlit river](docs/views/ValeMoon.jpg), [quayside](docs/views/ValeQuay.jpg), [timber gallery](docs/views/ValeGallery.jpg), [castle gate](docs/views/ValeGate.jpg) and [Crown Stair at night](docs/views/ValeDescent.jpg).

## Play on Windows

Open **Play.cmd** to start fullscreen at your desktop resolution. Use `.\Play.cmd windowed` for a 1600 × 900 window or `.\Play.cmd windowed 1440p` for a 2560 × 1440 window. The existing `.\Play.cmd 1440p` shortcut requests fullscreen. The first launch can take longer while Unreal prepares shaders. Opening **BlackthornProject.uproject** starts the editor. Press Play to generate the world.

| Control | Action |
| --- | --- |
| Mouse and WASD | Look and walk |
| Left Shift | Sprint at twice walking speed |
| Space | Jump from the ground, including over low walls and bridge parapets |
| N | Cycle through Sunrise, Night and Overcast |
| H | Hide or restore the minimap |
| M | Open or close the estate map |
| Left click on the map | Travel to open ground or a gold destination |
| Right click on the map | Close the map |
| Esc | Open settings, resume, or close the map |

In **Settings**, drag the sliders for sensitivity (10-300%) and walking speed (2-8 m/s). Choose **Sunrise**, **Night** or **Overcast** and set the weather to **After rain**, **Light rain** or **Downpour**. Tab and the arrow keys also work. **Resume** or **Esc** saves settings. **Defaults** restores 100% sensitivity, 5 m/s, Sunrise and After rain.

The sun and moon stay fixed. Preferences persist between launches. Position resets to Market Bridge. All eight named destinations are accessible on foot. Both bridges are walkable and the buildings remain closed.

## Mist at the boundary

Head out along any road that leaves the chart. The landscape, minimap and full map disappear into a bank of mist. Turn back before it closes in to retrace your steps. Continue through and you emerge walking inland on a different road. Your lighting and weather stay the same. See the [mist crossing](docs/views/Mist.mp4).

On Market Bridge, face the river between two lamps, walk forward and press **Space** just before reaching the low stone parapet. You can [jump over it into the water](docs/views/BridgeJump.mp4). The lamp posts and tall walls are solid.

On a bridge, line up between the lamps and jump about two metres before the parapet at a normal walking pace. You can drop into the river below either span. For a gentler route into the water, use the ford.

## South Ford

Open the map with **M**, select **South Ford** and walk forward to wade across the shallow [shingle bed](docs/views/ValeShore.jpg). Watch the wakes spread downstream as you move. Jump and look down for the returning splash. A short [silent gameplay clip](docs/views/SouthFord.mp4) shows the crossing.

The river slows your pace. The channel has a submerged walking surface, so you can stand in deeper water without swimming. For a way out of the steep gorge, select **South Ford** or **Market Bridge** on the map.

![Ferns and scanned rock outcrops below the firs](docs/views/ValeForest.jpg)

## Build from source

The local prototype runs with the compiled editor module. A fresh checkout needs Epic's Windows build of UE 5.9, the MSVC x64 compiler, Windows SDK and the .NET Framework SDK for Unreal's editor build checks. Set `UE59_ROOT` if the engine is outside its default folder. Run this from the project root in PowerShell after changing C++ files.

```powershell
$ue = if ($env:UE59_ROOT) { $env:UE59_ROOT } else { "$env:ProgramFiles\Epic Games\UE_5.9" }
& "$ue\Engine\Build\BatchFiles\Build.bat" BlackthornProjectEditor Win64 Development "-Project=$PWD\BlackthornProject.uproject" -WaitMutex -NoHotReloadFromIDE
if ($LASTEXITCODE -eq 0) { .\Play.cmd }
```

The imported mesh, material and texture assets are included. Playing requires no asset accounts, Blender or standalone Python. See [asset credits](docs/assets.md), [architecture and checks](docs/architecture.md) and [roadmap](docs/roadmap.md).
