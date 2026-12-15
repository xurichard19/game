# Blackthorn Project at runtime

This prototype is a local Windows application using Unreal Engine 5.9. All measurements in the layout use metres. North is +X and east is +Y. The player can move 500 metres to either side of the map origin.

## What happens at launch

```mermaid
flowchart TD
    A["Start Play"] --> B["Build the estate"]
    B --> C["Terrain and trees"]
    B --> D["Castle and gardens"]
    B --> E["Sunrise and fog"]
    C --> F["Spawn at the overlook"]
    D --> F
    E --> F
    F --> G["First-person controls"]
    G --> K["Esc opens settings"]
    K --> L["Set light and controls"]
    L --> M["Save and resume"]
    M --> G
    G --> H["Open the estate map"]
    H --> I{"Clear landing?"}
    I -->|Yes| J["Move to landing"]
    I -->|No| H
    J --> G
```

Unreal loads the engine's Entry map. Our game mode builds the world when play begins. The map in the editor is initially empty. The C++ layout sets positions and builds the main structures. Blender supplies reusable models in `Content/Workshop`.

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
| `Burgh.cpp` | Builds streets, houses, canal, quays, five bridges and lantern positions |
| `Controls.h` | Shares slider ranges, defaults and screen coordinates between the menu and input code |
| `Explorer.cpp` | Handles movement, saved preferences, environmental sound, landing validation and test runs |
| `SurveyHUD.cpp` | Draws the settings panel, shaded maps and the player arrow |

The world is generated once per launch with repeatable seeds. Decorative details share mesh sections. Ground, paving and solid obstacles participate in collision. This small prototype keeps the whole site in memory.

## Controls

The controller has three states. Walking uses raw mouse motion, with 0.09 degrees per count at 100%. Walking speed defaults to 500 cm/s, and Left Shift doubles the configured value. Space initiates one jump from the ground. The initial vertical speed is 335 cm/s. Releasing and pressing Space again in midair has no effect. The settings panel and map each release the cursor and stop movement. Esc returns from either overlay to walking. Leaving settings saves both sliders and the selected time of day to the `CastleGrounds.Controls` section of the local Unreal game user settings file.

## Map travel

The gold labels call the same landing functions as B, C, F, G and T. Fir Wood and Old Town use ordinary ground checks with a fixed view on arrival. The Crown uses a single surveyed landing point and verifies that there is a walkable terrace at the correct height. The jump guards along the parapet do not obstruct the view. H toggles the minimap. The small chart covers 340 metres and follows the player. The open chart covers the entire kilometre. Both show north at the top. A point on the open map becomes a world location using the inverse projection in `Survey.h`.

The controller rejects points outside the estate or inside a castle or canal footprint. It traces vertically to find the uppermost solid surface, checks its ground tag and slope, then tests room for a standing character. A failed check leaves the map open. On success, the walker stops, moves to the new position, looks back toward the castle and closes the map.

## Lighting

N and the Day / Night buttons both call the same controller function. The game mode changes the direction, colour and intensity of one light, updates the two fog layers, changes the cloud dome and recaptures the skylight. The direction of each visible disc is the opposite of the light direction, defined in `Grounds.cpp` and `Tools/M_Sky.hlsl`. These are two fixed states. Street lights illuminate a subset of the lamps without casting individual shadows. At the top of the stair the camera focuses on nearby stone. The effect fades out on the descent. On the Crown the focus shifts to distant roofs.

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

## Checks for a build

With the editor module compiled, run the following from the project root. The inspection launches the game offscreen and exits automatically. It checks blocked landings, travel, movement, map controls, Esc, slider dragging, raw mouse response and settings persistence. The inspection writes a temporary settings file, drops the cache, reads the file back and removes it. The run also verifies movement down the stair, tests the jump and landing, sweeps a player capsule around all eight edges of the Crown, checks the parapet at jump height, visits all five landmarks, switches lighting by mouse and keyboard and checks that the saved light agrees with the active game mode. Captures of the two overlooks, terrace, firs, Old Town, gatehouse, stairs, citadel, grounds, map and settings go to `Saved/Inspection/Saved/Screenshots/WindowsEditor`. The log is in `Saved/Logs/Inspection.log`.

```powershell
.\Play.cmd inspect 1440p
```

For a fast collision test, use the engine path from the README and run this without rendering. The last check holds sprint and forward for the length of the staircase. Look for `BLACKTHORN_FLIGHT PASS` after the character has reached the valley floor.

```powershell
& "$ue\Engine\Binaries\Win64\UnrealEditor-Cmd.exe" "$PWD\BlackthornProject.uproject" -game -nullrhi -NoSound -unattended -DunSmoke -UseFixedTimeStep -FPS=60 "-abslog=$PWD\Saved\Logs\Traverse.log"
Select-String -Path .\Saved\Logs\Traverse.log -Pattern 'BLACKTHORN_FLIGHT|(?:DUN|BLACKTHORN)_\w+ FAIL'
```

For portrait framing, add `-BlackthornPortrait` and set a 900 by 1600 window when running the editor directly in game mode. Compare the [day](views/OverlookPortrait.png) and [night](views/OverlookNightPortrait.png) captures. The fixed clock makes movement tests repeatable. It does not measure real-time frame rates. See the [roadmap](roadmap.md) for the separate visual playtest.
