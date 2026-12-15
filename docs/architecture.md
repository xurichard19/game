# Blackthorn Project at runtime

This prototype is a local Windows application using Unreal Engine 5.9. All measurements in the layout use metres. North is +X and east is +Y. The player can move 500 metres to either side of the map origin.

## What happens at launch

```mermaid
flowchart TD
    A["Start Play"] --> B["Build the estate"]
    B --> C["Terrain and trees"]
    B --> D["Castle and gardens"]
    B --> E["Sunrise and fog"]
    C --> F["Spawn on High Wynd"]
    D --> F
    E --> F
    F --> G["First-person controls"]
    G --> K["Esc opens settings"]
    K --> L["Set light, weather and controls"]
    L --> M["Save and resume"]
    M --> G
    G --> H["Open the estate map"]
    H --> I{"Clear landing?"}
    I -->|Yes| J["Move to landing"]
    I -->|No| H
    J --> G
```

Unreal loads the engine's Entry map. Our game mode builds the world when play begins. The map in the editor is initially empty. The C++ layout sets positions and builds the main structures. Blender supplies reusable models in `Content/Workshop`.

Blackthorn opens in first person on High Wynd. The spawn and the V shortcut both use `Survey::WyndSpawn()` and `Survey::WyndView()`. B still takes you to the original stair overlook.

| File in Source/BlackthornProject | Responsibility |
| --- | --- |
| `GroundsMode.cpp` | Creates the estate, spawns the first-person character and gives the controller possession |
| `Survey.h` | One description of the roads, land height, castle footprint and north-up map projections |
| `Masonry.h` and `GroundsMesh.h` | Collect triangles into batches. Assign collision surfaces a geometry-based identity |
| `Grounds.cpp` | Composes the estate and changes the sky, key light, ambient fill and mist together on N |
| `Landscape.cpp` | Builds terrain, trees, hedges, grass, boulders, paving and outer limits |
| `Castle.cpp` | Places stone halls, tracery, towers, gatehouse, garden walls, lamps and abandoned carts |
| `Staircase.cpp` | Places the step blocks, ivy, rail and cliffs over a continuous invisible walking surface |
| `Citadel.cpp` | Builds the high church, flying buttresses, stone ledges, outer turrets and the Crown rooftop terrace |
| `Workshop.cpp` | Imports Blender geometry in editor builds and places groups of repeated models in the world |
| `Burgh.cpp` | Builds the town, canal and five bridges. Vesper Close has a separate set of plots and an open bell passage |
| `HighWynd.cpp` | Places the inn, houses, arch and upper walk. A smooth collision surface supports the individual paving stones |
| `Weather.cpp` | Draws rain around the walker and checks for overhead cover |
| `Controls.h` | Shares slider ranges, defaults and screen coordinates between the menu and input code |
| `Explorer.cpp` | Handles movement, saved preferences, environmental sound, landing validation and test runs |
| `SurveyHUD.cpp` | Draws the settings panel, shaded maps and the player arrow |

The world is generated once per launch with repeatable seeds. Decorative details share mesh sections. Ground, paving and solid obstacles participate in collision. This small prototype keeps the whole site in memory.

## Controls

The controller has three states. Walking uses raw mouse motion, with 0.09 degrees per count at 100%. Walking speed defaults to 500 cm/s, and Left Shift doubles the configured value. Space initiates one jump from the ground. The initial vertical speed is 335 cm/s. Releasing and pressing Space again in midair has no effect. The settings panel and map each release the cursor and stop movement. Esc returns from either overlay to walking. Leaving settings saves both sliders, time of day and weather to the `CastleGrounds.Controls` section of the local Unreal game user settings file.

## Map travel

The gold labels call the same landing functions as B, C, F, G, T and V. Fir Wood and Old Town use ordinary ground checks with a fixed view on arrival. The Crown uses a single surveyed landing point and verifies that there is a walkable terrace at the correct height. The jump guards along the parapet do not obstruct the view. H toggles the minimap. The small chart covers 340 metres and follows the player. The open chart covers the entire kilometre. Both show north at the top. A point on the open map becomes a world location using the inverse projection in `Survey.h`.

The controller rejects points outside the estate or inside a castle or canal footprint. It traces vertically to find the uppermost solid surface, checks its ground tag and slope, then tests room for a standing character. A failed check leaves the map open. On success, the walker stops, moves to the new position, looks back toward the castle and closes the map.

## Lighting and weather

Esc offers three weather settings independent of the time of day. **After rain** is the default and leaves the paving wet. **Light rain** and **Downpour** use one mesh with 530 or 1,900 streaks respectively. The mesh follows the camera while the drops fall in world space. An upward trace checks for cover after 40 cm of movement. Under cover, nearby drops fade and the rain sound softens.

N and the Day / Night buttons call the same controller function. The game mode changes the direction, colour and intensity of one light, updates the two fog layers, changes the cloud dome and recaptures the skylight. The direction of each visible disc is the opposite of the light direction, defined in `Grounds.cpp` and `Tools/M_Sky.hlsl`. These are two fixed states. At the top of the stair the camera focuses on nearby stone. The effect fades out on the descent. On the Crown the focus shifts to distant roofs.

On High Wynd two short-range spotlights cast shadows at the inn and bridge. The smaller lamps use unshadowed fill lights and emissive glass. A post-process volume limits screen-space indirect lighting and higher quality reflections to the lane. The reflections can fade when the light source goes offscreen. No global Lumen or virtual shadow map setting is needed.

The paving shares 17 vertices per stone across its 24 triangles. One collision surface carries the walker. The renderer drops the detailed paving beyond 98 metres and retains the continuous bed below. The ivy, planted urns and carved posts share instanced meshes. `WYND_LOAD` measures the street geometry step, excluding the subsequent shared mesh loads. Use the engine's `LogLoad` entries to compare full map and engine startup times.

## Materials

The estate meshes pass material type and road coverage in UV0. The shader projects measured stone and paving maps in world coordinates, blends in grass and rock, and varies surface roughness for pooled water. The imported scans live in `Content/Scans`. See [asset credits and source restoration](assets.md). Separate foliage meshes use UV0 for a masked boxwood texture. The sky projects a cloud panorama, and the glass uses a separate emissive shader.

Shader sources and the optional editor authoring script live in `Tools`. The source images in `Tools/Surfaces` are generated artwork. The project loads their imported copies from `Content/Surfaces` and compiled materials from `Content/Materials`. The script imports missing textures. If you replace an existing source image, reimport its texture in the editor.

To regenerate after editing a shader, close the editor and run the following from the project root using the engine path from the README.

```powershell
& "$ue\Engine\Binaries\Win64\UnrealEditor-Cmd.exe" "$PWD\BlackthornProject.uproject" -run=pythonscript "-script=$PWD\Tools\materials.py" -EnablePlugins=PythonScriptPlugin -nullrhi -unattended
```

## Rebuilding the Blender models

The [asset credits](assets.md) list the third-party source files. The steps below are for updating art. Play uses the existing Unreal assets and never runs the authoring scripts.

1. Close the Unreal editor and build the editor module after changing any C++ import code. From the root of the project, use the `$ue` path from the README. Restore missing originals with `.\Tools\DownloadForest.ps1` and `.\Tools\DownloadScans.ps1`.
2. Generate the branch texture and model collection with Blender. The example uses Blender 5.3. The first command renders the branch texture. Skip that command for geometry-only changes if the texture is already present.

```powershell
$blender = "$env:ProgramFiles\Blender Foundation\Blender 5.3\blender.exe"
& $blender --background --factory-startup --disable-autoexec --python-exit-code 1 --python .\Tools\Conifers.py -- bake
& $blender --background --factory-startup --disable-autoexec --python-exit-code 1 --python .\Tools\Workshop.py
```

3. Run the material command above if shaders changed or materials are missing. When replacing the branch image, reimport `Saved/Dev/Silva/PineBranch.png` into its existing texture. Then create the Unreal static meshes.

```powershell
& "$ue\Engine\Binaries\Win64\UnrealEditor-Cmd.exe" "$PWD\BlackthornProject.uproject" -run=pythonscript "-script=$PWD\Tools\ImportWorkshop.py" -EnablePlugins=PythonScriptPlugin -nullrhi -unattended
```

`Tools/Keep.py` models the gatehouse details, windows, canopy, cornices, cressets and urns. `Tools/Conifers.py` combines scanned trunks with generated branches and a 2048 × 2048 needle atlas. `Tools/Workshop.py` adds the carved ravens and prepares the fern and rock scans. It exports one intermediate `.btk` file per model and writes a gallery scene to `Saved/Dev/Workshop/Blackthorn.blend`. The scripts regenerate that scene, so save any manual edits separately. Final shading and placement happen in Unreal.

The editor importer converts metres to centimetres and preserves triangle material slots, tint and UVs. Each tree gets four levels of detail. At runtime the estate groups repeated meshes into hierarchical instances and uses simplified collision for trunks and boulders. A standalone editor game waits for material compilation on startup to prevent unmasked foliage on a cold cache.

### Inn table and exterior

To rebuild the archived supper table, append `-- --supper-only` to the Blender workshop command. It writes `Supper.blend`, `Supper.btk`, `WyndTwill.png` and `OrchardSkin.png` under `Saved/Dev/Workshop`. Set `BLACKTHORN_MATERIALS=M_Supper,M_Glass` and `BLACKTHORN_MODELS=Supper` for the two Unreal commands. Reimport the twill and skin textures in the editor if their source patterns changed.

Blender settles the cloth and traces short rays to estimate how much light reaches each vertex. The BTK2 stream adds one visibility byte per vertex. Its RGB channels in Unreal store the finish, variation and visibility, with UV0 reserved for the surface pattern. The table and chairs share one material and three levels of detail. Neither the cloth solver nor the ray sampler runs during play.

To rebuild the inn exterior alone, use `-- --inn-only` in Blender. The resulting `MoonInn.blend` includes the six installed meshes. The old table and crescent sign are separate assets and no longer appear on High Wynd. Set `BLACKTHORN_MATERIALS=M_Inn` and `BLACKTHORN_MODELS=MoonInn,InnDoor,InnGarden,InnRoof,InnStores,InnWalk` in the environment for the two Unreal commands. Clear those filters before a full rebuild.

BTK3 extends BTK2 with a finish byte after each triangle's slot and RGB tint. The importer keeps the tint in vertex colour and the surface coordinates in UV0. UV1 carries the finish number and baked visibility. This lets the meshes share a single material while keeping differences between the stone, glazing and metal. The storefront uses simple collision shapes for the steps and objects at walking height.

`Tools/Vesper.py` creates the open rose window, hanging crescent and shuttered casement with the same carving tools as the keep. The close reuses these models via the existing instance groups. Street coordinates are distances along and across a five percent slope. The road, thresholds, arrival marker and ground all use that local frame. Lanterns along the close have a short lighting radius and fade from 66 to 98 metres.

## Checks for a build

Run the offscreen inspection from the project root with the editor module compiled.

```powershell
.\Play.cmd inspect 1440p
```

The launcher checks `Saved/Logs/Inspection.log` for these results alongside the movement, landing, map, controls, lighting and asset checks.

| Expected log entry | What it checks |
| --- | --- |
| `BLACKTHORN_START PASS` | The walker starts on the ground at High Wynd with the intended view |
| `BLACKTHORN_WYND PASS` | V returns to High Wynd and the walker reaches the far side of the arch on foot |
| `BLACKTHORN_BRIDGE PASS` | The walker climbs the return stair from the valley side, turns and reaches the middle of the bridge |
| `BLACKTHORN_WEATHER PASS` | The keyboard selects Light rain, a click selects Downpour and the saved setting reloads |
| `BLACKTHORN_PASSAGE PASS` | The walker crosses Vesper Close and reaches the chapter house |

The inspection visits all six landmarks, checks the High Wynd map label, tests a jump and sweeps the Crown parapet. It uses a temporary settings file. Find `HighWynd.png`, `HighWyndNight.png`, `BeyondArch.png`, `Bridge.png`, `Drizzle.png`, `Rain.png` and the other captures in `Saved/Inspection/Saved/Screenshots/WindowsEditor`.

For a repeatable rendering comparison, run the High Wynd benchmark separately. At frame 120 it starts timing a 360-frame nighttime pan. `WYND_BENCH` reports average wall time and the 95th and 99th percentile frame times in milliseconds. Substitute `-WyndStudy` for `-WyndBench` to take four quick stills of the lighting, inn and paving. For the Old Town benchmark use `-TownBench` and look for `TOWN_BENCH`.

Use `-SupperBench` for the same test from the former table position. The log label is `SUPPER_BENCH`. Use `-SupperStudy` for the normal player views at sunrise and night, followed by lower, narrower views around the wash stand. The filenames for this test still match the old table captures. These flags only apply with `-DunInspect`.

Use `-InnBench` for a pan facing the inn from across the lane. The log label is `INN_BENCH`. Use `-InnStudy` for fourteen fixed views of the exterior, including a raised inspection camera for the roof. Individual studies use different lens angles to frame the details.

```powershell
& "$ue\Engine\Binaries\Win64\UnrealEditor-Cmd.exe" "$PWD\BlackthornProject.uproject" -game -windowed -ResX=2560 -ResY=1440 -ForceRes -RenderOffscreen -DunInspect -WyndBench -NoVSync -NoSound -NoScreenMessages -UseFixedTimeStep -FPS=60 -unattended "-abslog=$PWD\Saved\Logs\Bench.log"
Select-String -Path .\Saved\Logs\Bench.log -Pattern 'WYND_BENCH|TOWN_BENCH|SUPPER_BENCH|INN_BENCH'
```

For a fast collision test, use the engine path from the README and run this without rendering. The last check holds sprint and forward for the length of the staircase. Look for `BLACKTHORN_FLIGHT PASS` after the character has reached the valley floor.

```powershell
& "$ue\Engine\Binaries\Win64\UnrealEditor-Cmd.exe" "$PWD\BlackthornProject.uproject" -game -nullrhi -NoSound -unattended -DunSmoke -UseFixedTimeStep -FPS=60 "-abslog=$PWD\Saved\Logs\Traverse.log"
Select-String -Path .\Saved\Logs\Traverse.log -Pattern 'BLACKTHORN_FLIGHT|(?:DUN|BLACKTHORN)_\w+ FAIL'
```

For portrait framing, add `-BlackthornPortrait` and set a 900 by 1600 window when running the editor directly in game mode. Compare the [day](views/OverlookPortrait.png) and [night](views/OverlookNightPortrait.png) captures. The fixed clock makes movement tests repeatable. It does not measure real-time frame rates. See the [roadmap](roadmap.md) for the separate visual playtest.
