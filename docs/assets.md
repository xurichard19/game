# Blackthorn Project asset credits

## Greywater Vale

The [Gothic map](design/Greywater-Gothic.html) establishes the layout and four intended views. The [concept gallery](design/README.md) preserves the four original AI-generated PNGs as visual references. They stay outside Unreal's content directory. The player sees three-dimensional models and terrain built by the project.

Thirteen [Blender modules](architecture.md#rebuilding-the-blender-models) generate 80 outdoor Vale meshes. The model names below map to packages under `Content/Workshop`.

| Module | Exports | Details |
| --- | --- | --- |
| [ValeKeep.py](../Tools/ValeKeep.py) | `ValeKeep`, `ValeKeepGate`, `ValeKeepWard`, `ValeGateL`, `ValeGateR`, `ValeTurret`, `ValeCrownA` through `C` | The first three share the gate threshold. The oak leaves pivot at (−0.59, ±2.323, 0) m. The separate round tower repeats down the cliff. Three worn stair sections share the same grade and rail sockets. |
| [ValeCathedral.py](../Tools/ValeCathedral.py) | `ValeOrra` with suffixes `West`, `Nave`, `Aisles`, `Bell`, `Spires`, `Cross`, `PortalL`, `PortalR`, plus `ValeFaceOrra` | The two portal leaves pivot on the west jambs at (0.13, ±2.69, 1.35) m. The remaining seven parts share the west door origin. The spires and lantern galleries stay visible across the gorge. |
| [ValeYard.py](../Tools/ValeYard.py) | `ValeYard` | Churchyard enclosure and weathered markers. Reuses cathedral and street carving routines. |
| [ValeHouses.py](../Tools/ValeHouses.py) | `ValeHouseA` through `G`, `ValeFaceA` through `G`, `ValeGallery`, `ValeDraper` | Each house and its fittings share a street datum. A and C have lit sconces. F is a drying loft and G is a two-storey croft. Keep the doorway positions in `Burgh.cpp` and chimney mouths in `Grounds.cpp` aligned when changing the plots. |
| [ValeStreet.py](../Tools/ValeStreet.py) | `ValePaveA`, `ValePaveB`, `ValeTreadA`, `ValeTreadB`, `ValeWall`, `ValeWallHigh`, `ValeGutterA`, `ValeGutterB`, `ValeWyndSteps` | Cambered paving with shallow ruts, kerb debris, coping stones and a seven-step course for the steepest climb. |
| [ValeWynd.py](../Tools/ValeWynd.py) | `ValeFace` with suffixes `Canopy`, `Crescent`, `Flax`, `Billets`, `Creel` | Stitched oilskin, drying flax, bound firewood and a woven basket. The crescent sign stays in the asset library and has no placement on High Wynd. |
| [ValeLanding.py](../Tools/ValeLanding.py) | `ValeLanding`, `ValeSkiff`, `ValeDavit`, `ValeLouver` | Timber landings, clinker boats, rope hoist and a louvred mill roof. |
| [ValeUnderwood.py](../Tools/ValeUnderwood.py) | `ValeBent`, `ValeBracken`, `ValeHeather`, `ValeDuff`, `ValeRoots`, `ValeSward`, `ValeSnag`, `ValeBogMyrtle`, `ValeNurseLog` | Wind-bent grass, bracken, heather, woodland litter, exposed roots, short fescue, broken pine trunks and sweet gale. |
| [ValeBridges.py](../Tools/ValeBridges.py) | `ValeMarketBridge`, `ValeHighArch`, `ValeMill` | Low crossing, Gothic span and wheel mill. The mill origin is at the waterline. |
| [ValeIron.py](../Tools/ValeIron.py) | `ValeRail`, `ValeMooring` | Forged rails along Crown Stair and iron-bound oak moorings fitted to quay height. |
| [ValeCrags.py](../Tools/ValeCrags.py) | `ValeCragA`, `ValeCragB`, `ValeCragC` | Original basalt outcrops. Blender joins fractured blocks and reduces the eroded surface before export. |
| [ValeTrade.py](../Tools/ValeTrade.py) | `ValeCart`, `ValeStall`, `ValeWell`, `ValeCooper`, `ValeWoodpile`, `ValeTrough`, `ValeShingle`, `ValeFaceDyeLine`, `ValeFaceHouseLine`, `ValeFaceWashday`, `ValeFaceRiddles` | Carts, covered pitches, wells, barrels, log stores, water troughs and hanging signs. |
| [ValeBanks.py](../Tools/ValeBanks.py) | `ValeRush`, `ValeDrift`, `ValeGravel` | Reed stands, fallen branches and shingle. Place at grade and align gravel with the terrain normal. |

[River shading](../Tools/M_River.hlsl) uses the scene's lighting and Lumen reflections. The lower half of red stores bridge shade, green tracks the open channel and blue stores the influence of the bank rocks. The upper half of red marks spray particles, with the three colour channels carrying their normals.

[Drifting mist](../Tools/M_Haar.hlsl) uses the volume texture `/Engine/EngineSky/VolumetricClouds/T_VolumeNoiseShape64` supplied with Unreal Engine 5.9.

The Vale kit uses [M_Inn.hlsl](../Tools/M_Inn.hlsl). Finishes 32 and 45 use vertical wall UVs for splash height and world coordinates for mould. Finish 45 also traces the rubble height map at close range. Finish 39 accumulates streaks on limewash. Finish 43 controls wet flags. Individual turret slates use 27. Large roof slopes use the scanned courses in 46. Finish 48 projects fractured rock across the cliffs in world space. Adjacent instances weather differently. The inn door, shutters and lantern also supply reusable modelling routines for the houses.

Finish 50 uses [M_Line](../Tools/M_Line.hlsl) and the existing inn twill. [LineWind](../Tools/LineWind.hlsl) reads the distance below the pegs, leaving the rope fixed. The separate material keeps vertex motion off the surrounding beams and walls. The dyed wool, sieves, washstand fittings and fallen pine use original geometry and existing textures.

### The keep

The three halls measure 48 × 24 m. The stair passages add 6 m on either side. [M_Keep](../Tools/M_Keep.hlsl) uses the existing rock, wood, lichen, twill and orchard textures. It also uses the CC0 Metal Plate 02 and Smooth Concrete Floor scans credited below for pitting and fine grain. BTK3 finishes 61–71 select embers, glaze, parchment, leather, food, embroidery, velvet, garnet, water, straw and bread.

| Module | Contents |
| --- | --- |
| [ValeFeast.py](../Tools/ValeFeast.py) | Entry hall, flagstones, hearth, chandeliers and trestle tables |
| [ValeTurnpike.py](../Tools/ValeTurnpike.py) | Vaulted stairs and lanterns. Rotate the dungeon flight through 180° and lower it 9 m. |
| [ValeAudience.py](../Tools/ValeAudience.py) | Great window, hammerbeam roof, arcade, gallery and entrance bay |
| [ValeSeat.py](../Tools/ValeSeat.py) | Throne, dais, runner, braziers and crowned sun heraldry |
| [ValeGaol.py](../Tools/ValeGaol.py) | Cell blocks, watch desk, rib vaults and sluice |

After exporting all five kits, run [KeepContacts.py](../Tools/KeepContacts.py) with Blender’s bundled Python and NumPy. It slices the actual geometry at several heights and blurs each silhouette according to its distance above the receiver. The RGB channels of `Saved/Dev/Workshop/KeepContacts.png` hold the feast hall, throne room and dungeon. Alpha holds the two table settings, desk and dais. Build `M_Keep` with `Tools/materials.py` to import the packed mask. Keep the placements in the bake aligned with `Keep.cpp`. When importing the meshes, pass `"-DDC=(EnginePak=InstalledEnginePak,Local)" "-LocalDataCachePath=$PWD\DerivedDataCache" -NoZenAutoLaunch` to the editor so that Play can reuse the mesh cache.

### St Orra’s interior

The interior meshes use [M_Orra](../Tools/M_Orra.hlsl) with the existing rock, strata, lichen, beam and twill textures. BTK3 finishes 51–59 select flame, luminous inlay, wax, stone, paving, woven cloth, stained glass, marble and aged bronze. The nave runs 80 m along +X from the west door. The 20 m crossing replaces two barrel vaults. The tomb starts at the foot of the stairs.

| Module | `ValeOrra` suffixes |
| --- | --- |
| [ValeSanctuary.py](../Tools/ValeSanctuary.py) | Pier, Arcade, Aisle, Vault, Dome, East, Narthex, CryptDoor |
| [ValeRites.py](../Tools/ValeRites.py) | Altar, Reredos, Baldachin, Pew, Missal, Pricket, Votive |
| [ValeProcession.py](../Tools/ValeProcession.py) | Marble, Intarsia, Opus, Spalls, Flags, Compass, Runner, Border |
| [ValeSepulchre.py](../Tools/ValeSepulchre.py) | Crypt, CryptStair, Shrine, Votives |

### High Wynd homes

Seven Blender modules produce 46 meshes, including four objects from Poly Haven. [M_Bothy.hlsl](../Tools/M_Bothy.hlsl) uses the project's rock, rubble, plaster, timber and twill alongside Amal Kumar's [Wood Planks](https://polyhaven.com/a/wood_planks) scan. The exporter bakes local visibility into BTK3 and follows the long axis of each timber. Finish 51 lights the coals and wicks, 52 models thin horn panes, 53 adds the worn pattern on the mat and 60 retains imported UVs.

| Module | Exports | Origin |
| --- | --- | --- |
| [ValeRooms.py](../Tools/ValeRooms.py) | `ValeRoom` with suffixes `Flags`, `Oak`, `Joists`, `Stone`, `Lime`, `Boards`, `Left`, `Mid`, `Right`, `Leaf`, `Pantry`, `Screen`, `Rug`, `Rushes`, `Ale`, `Dips`, `Ward` | The street wall faces +X. Side and rear panels face −X. The door turns about its iron pin. |
| [ValeHearth.py](../Tools/ValeHearth.py) | `ValeHearth`, `ValeHearthDress` | Both meet the wall at X = 0, facing −X. |
| [ValeHousehold.py](../Tools/ValeHousehold.py) | `ValeBoxBed`, `ValePallet`, `ValePegRail`, `ValeKist` | Floor centre, with the head of each bed at +X and the pegs against the wall. |
| [ValeTrades.py](../Tools/ValeTrades.py) | `ValeTrestle`, `ValeStool`, `ValeBench`, `ValeMeal`, `ValeMending`, `ValeDraughts`, `ValeLoom`, `ValeCoopery`, `ValeFishery` | The three table settings share the trestle centre at 0.78 m. The work racks face −X. |
| [ValeGarret.py](../Tools/ValeGarret.py) | `ValeGarretStair`, `ValeGarretDeck`, `ValeGarretFront` | The stair and deck share the ground floor origin. The window wall starts 3.16 m above it. |
| [ValeRemnants.py](../Tools/ValeRemnants.py) | `ValeWashTub`, `ValeHideFrame`, `ValeDryHerbs`, `ValeDryFish`, `ValeFlaxWheel`, `ValeGrainWeights`, `ValeNightLight` | The two lines hang from the underside of a joist. The tallow light mounts on a wall. |
| [ValeGoods.py](../Tools/ValeGoods.py) | `ValePail`, `ValeHamper`, `ValeSeaChest`, `ValeOnion` | Recentered on the base with the source scale and mapped surfaces intact. |

The Wynd police armory uses ten original meshes. [ValeArmory.py](../Tools/ValeArmory.py) and [ValeDisplay.py](../Tools/ValeDisplay.py) share the door origin. [ValeLockers.py](../Tools/ValeLockers.py) supplies the five lockers and reusable transit case. [ValeConsole.py](../Tools/ValeConsole.py) supplies the desk, chair and noticeboard.

The [four reusable display props](architecture.md#armory-props) use [M_Stores.hlsl](../Tools/M_Stores.hlsl) with ambientCG’s [Metal 009](https://ambientcg.com/view?id=Metal009) brushed metal maps. The cabinet and the props share Rob Tuytel’s [Metal Plate 02](https://polyhaven.com/a/metal_plate_02). [M_Armory.hlsl](../Tools/M_Armory.hlsl) uses Dimitrios Savva’s [Smooth Concrete Floor](https://polyhaven.com/a/smooth_concrete_floor) alongside the existing rock, plaster, plank and twill textures. All three new sets are [CC0](https://creativecommons.org/publicdomain/zero/1.0/). [WyndSources.py](../Tools/WyndSources.py) verifies the downloads. The nine 2K texture packages live under `Content/Scans`.

The [wooden bucket](https://polyhaven.com/a/wooden_bucket_01), [wicker basket](https://polyhaven.com/a/wicker_basket_01), [wooden crate](https://polyhaven.com/a/wooden_crate_02), [yellow onion](https://polyhaven.com/a/yellow_onion) and plank maps are [CC0 from Poly Haven](https://polyhaven.com/license). The bucket and crate retain the original open edges at the ends of fittings and inset panels. Materials use the 1K glTF diffuse, OpenGL normal and packed occlusion, roughness and metal maps. The separate plank scan uses 2K and DirectX normals.

PagDev released [Fireplace Sound loop](https://opengameart.org/content/fireplace-sound-loop) under [CC0](https://creativecommons.org/publicdomain/zero/1.0/). [WyndSources.py](../Tools/WyndSources.py) verifies the downloads and converts the stereo recording to a mono emitter. [WyndSound.py](../Tools/WyndSound.py) imports the looping sound. The latch, hinge and closing sounds are generated in [WyndFire.cpp](../Source/BlackthornProject/WyndFire.cpp).

## Landscape textures

The landscape and buildings use 26 textures restored by [DownloadScans.ps1](../Tools/DownloadScans.ps1). The [Poly Haven artists](https://polyhaven.com/) released these assets under the [CC0 1.0 public domain dedication](https://creativecommons.org/publicdomain/zero/1.0/). See [Poly Haven's license](https://polyhaven.com/license) for details.

| Source | Artists | Files used |
| --- | --- | --- |
| [Dark Rock 02](https://polyhaven.com/a/dark_rock_02) | Amal Kumar | 2K color, DirectX normal and ARM |
| [Mossy Stone Wall](https://polyhaven.com/a/mossy_stone_wall) | Amal Kumar | 2K color, DirectX normal and ARM |
| [Mossy Cobblestone](https://polyhaven.com/a/mossy_cobblestone) | Son Nguyễn | 2K color, DirectX normal and ARM |
| [Sparse Grass](https://polyhaven.com/a/sparse_grass) | Amal Kumar | 2K color, DirectX normal and ARM |
| [Grass Path 2](https://polyhaven.com/a/grass_path_2) | Rob Tuytel | 2K color, DirectX normal and ARM for tracks, gravel banks and the shallow ford |
| [Castle Wall Slates](https://polyhaven.com/a/castle_wall_slates) | Rob Tuytel | 4K color, DirectX normal, ARM and height for rubble walls |
| [Rock Face 03](https://polyhaven.com/a/rock_face_03) | Dario Barresi and Rico Cilliers | 4K color, DirectX normal and ARM for fractured stone |
| [Dark Wooden Planks](https://polyhaven.com/a/dark_wooden_planks) | Amal Kumar | 4K color, DirectX normal and ARM for timber in the Vale kit |
| [Overcast Soil (Pure Sky)](https://polyhaven.com/a/overcast_soil_puresky) | Jarod Guest and Sergej Majboroda | 8192 x 4096 equirectangular, tonemapped JPEG |

The color and sky textures use sRGB. DirectX normal maps and ARM maps use linear data. ARM stores ambient occlusion in red, roughness in green and metallic in blue.

## Restore the original JPEGs

The imported Unreal textures in `Content/Scans` are ready to play. Only restore the JPEGs if you need the source images to edit or reimport a texture.

From the project root, run this in PowerShell.

```powershell
.\Tools\DownloadScans.ps1
```

The [download script](../Tools/DownloadScans.ps1) saves missing JPEGs to `Saved/Dev/AssetCheck` and checks each download against Poly Haven's original MD5 checksum. Existing files stay untouched. The script leaves Unreal assets alone and requires no account or extra software.

## Forest and village sources

The forest, village and cliff materials bring the total to 58 imported textures in `Content/Scans`, including the branch texture rendered in Blender. [Conifers.py](../Tools/Conifers.py) combines scanned trunks with generated branches. [Workshop.py](../Tools/Workshop.py) also prepares the scanned fern clumps and moss-covered rocks. The project retains the original 42 workshop models alongside the Vale collection.

The original High Wynd house still uses `MoonInn`, `InnDoor`, `InnRoof`, `InnGarden`, `InnStores` and `InnWalk`. Other parts of the original workshop, including [Vesper.py](../Tools/Vesper.py) and the earlier inn sign, remain available for reuse. The following table covers their source scripts.

| Script | Models | Use |
| --- | --- | --- |
| [MoonInn.py](../Tools/MoonInn.py) and [InnBay.py](../Tools/InnBay.py) | `MoonInn`, `Supper`, `InnWalk` | Stonework, oriel, shutters, lantern, paving, wash stand and archived table |
| [InnDoor.py](../Tools/InnDoor.py) and [InnRoof.py](../Tools/InnRoof.py) | `InnDoor`, `InnRoof` | Studded plank doors, iron hardware, attic and slate roof |
| [InnGarden.py](../Tools/InnGarden.py) and [InnStores.py](../Tools/InnStores.py) | `InnGarden`, `InnStores` | Firewood, kindling pail, oak cask, hemp coil and tied sack |
| [Finery.py](../Tools/Finery.py) | `Crescent`, `Banner` | Tavern sign and Blackthorn standard |
| [WyndArch.py](../Tools/WyndArch.py) | `WyndArch`, `WyndRail` | Vaulted crossing and stone balustrade |
| [WyndMasonry.py](../Tools/WyndMasonry.py) | `WyndPost`, `WyndLantern` | Pierced brass lantern with opal glass and carved stone post |
| [WyndGarden.py](../Tools/WyndGarden.py) | `WyndIvy`, `WyndUrn`, `WyndTuft`, `WyndLeaves` | Ivy, heather, urn, gutter flowers and fallen leaves |

The archived inn table uses original geometry from [SupperLinen.py](../Tools/SupperLinen.py), [SupperSilver.py](../Tools/SupperSilver.py) and [SupperOrchard.py](../Tools/SupperOrchard.py). Blender generates a 1024 x 1024 wool repeat and a 1024 x 512 mask for the blush, pores and roughness of apple skin. The chairs reuse the existing Poly Haven oak maps. [M_Supper.hlsl](../Tools/M_Supper.hlsl) supplies the finishes, including the cobalt pattern on the plate.

The rest of the inn shares [M_Inn.hlsl](../Tools/M_Inn.hlsl). The wood, plaster, rock and lichen maps come from the existing scans. Blender calculates grain direction per timber and bakes the occlusion around the carvings. The roof, forecourt and props each have three levels of detail.

The following scans and surfaces are [CC0 assets from Poly Haven](https://polyhaven.com/license). The counts describe the source models before processing for Unreal.

| Source | Artists | Source material |
| --- | --- | --- |
| [Fir Tree 01](https://polyhaven.com/a/fir_tree_01) | Rob Tuytel and Rico Cilliers | Three mature firs, bark and needle textures |
| [Fern 02](https://polyhaven.com/a/fern_02) | Rob Tuytel and Rico Cilliers | Four fern clumps and a separate frond opacity mask |
| [Rock Moss Set 01](https://polyhaven.com/a/rock_moss_set_01) | Kless Gyzen | Six moss-covered rocks |
| [Forest Leaves 02](https://polyhaven.com/a/forest_leaves_02) | Rob Tuytel | Moss, twigs and fallen leaves, 3 m per tile |
| [Mossy Rock](https://polyhaven.com/a/mossy_rock) | Rob Tuytel | Lichen and exposed stone, 3 m per tile |
| [Dark Wooden Planks](https://polyhaven.com/a/dark_wooden_planks) | Amal Kumar | Weathered boards, 2 m per tile |
| [Worn Cracked Plaster](https://polyhaven.com/a/worn_cracked_plaster) | Amal Kumar | Aged plaster, 1.8 m per tile |
| [Roof Slates 02](https://polyhaven.com/a/roof_slates_02) | Rob Tuytel | Overlapping slate courses, 3 m per tile |

### Restore the forest and village sources

To edit these assets in Blender, run the [forest download script](../Tools/DownloadForest.ps1) from the project root. A complete download is about 573 MB. You can skip this step when playing the game.

```powershell
.\Tools\DownloadForest.ps1
```

The script restores 48 source files to `Saved/Dev/ForestSources`. It skips existing files and verifies each new file against Poly Haven's MD5 checksum. It leaves Unreal assets unchanged.

Each model folder contains a `.gltf` scene, a `.bin` mesh buffer and a `textures` folder. Keep those together when importing the scene into Blender. The fir shader converts OpenGL normals. Ferns and rocks use the supplied DirectX versions. The five standalone materials in the top-level folder use 2K color, DirectX normal and ARM maps.

## Greywater character studies

### Current sculpt review

Run `.\Play.cmd cast` to see the knight, sorcerer and both Rippers pause, walk and turn on High Wynd. Use **N** to switch between sunrise, night and overcast. The street preview adds a soft reflection from the cooper's frontage. It leaves the street collision unchanged and runs only in the preview.

In ordinary play, descend the church stairs to see six angels on each side of the crypt. Use `.\Play.cmd crypt` for a direct visit. An angel holds its whole pose while its bounds intersect the camera view. A brief delay after it leaves the frame keeps the statue from moving when the player glances along an edge. Unseen statues take short steps within their bays. The statues have no blocking collision.

[Watch the in-engine motion study](design/characters/HighWynd-Motion.mp4) or open [HighWynd-Rigged.blend](design/characters/HighWynd-Rigged.blend). The Blender timeline plays the idle and walk previews at 30 fps. Select an armature in the Outliner and choose its Idle or Walk action for an individual loop. The two angel rigs also have Crypt poses actions. Their joints can be posed in Blender independently of the camera rule in Unreal.

[Crypt aisle](design/characters/CryptAisle.png) · [Side view](design/characters/CryptRow.png)

[Sunrise](design/characters/WyndCast.png) · [Night](design/characters/WyndCastNight.png) · [Street approach](design/characters/WyndLane.png) · [Angels](design/characters/WyndAngels.png) · [Knight and sorcerer](design/characters/WyndPair.png) · [Ripper poses](design/characters/WyndWatch.png)

[HighWynd.blend](design/characters/HighWynd.blend) contains all six editable sculpts. Its [front view](design/characters/HighWynd.png) uses a level floor and an orthographic camera. The angel measures 2.40 m standing and reaches 2.55 m at the raised wings in pursuit. The Ripper stands 1.95 m tall and reaches 1.91 m when leaning. The knight measures 1.88 m to the helmet and the sorcerer 1.85 m to the hood.

The two studio cameras show the [Ripper's hair and expressions](design/characters/WyndHair.png) and the [sorcerer's stained robes](design/characters/WyndCloth.png).

[Procession.py](../Tools/Figures/Procession.py) assembles [Stature](design/characters/Stature.blend) and [Figures-v5](design/characters/Figures-v5.blend). It scales each root uniformly, fits dark hair to the Ripper's scalp and adds stains to the sorcerer's plum cloth. [Cast.py](../Tools/Figures/Cast.py) bakes those scales into the street meshes after projecting the knight's wear map. It also bakes short-range visibility. The character material uses the wear map and the existing Watchman concept sheet.

Use the [workshop environment](architecture.md#export) from the project root after building the editor module. Start at Cast.py to export an existing HighWynd scene. The first two commands regenerate the Blender studies.

~~~powershell
& $blender -b --factory-startup --python-exit-code 1 -P Tools/Figures/Stature.py
& $blender -b --factory-startup --python-exit-code 1 -P Tools/Figures/Procession.py -- --render --details
& $blender -b --factory-startup --python-exit-code 1 -P Tools/Figures/Cast.py
& $blender -b --factory-startup --python-exit-code 1 -P Tools/Figures/Rig.py
$author = @('-run=pythonscript', '-EnablePlugins=PythonScriptPlugin', '-nullrhi', '-unattended')
$env:BLACKTHORN_MATERIALS = 'M_Figures'
& $editor $project @author "-script=$PWD\Tools\materials.py"
$env:BLACKTHORN_MODELS = 'ValeKnight,ValeSorcerer,ValeBenediction,ValeLament,ValeWatchman,ValeWatcher'
& $editor $project @author "-script=$PWD\Tools\ImportWorkshop.py"
& $editor $project @author "-script=$PWD\Tools\Figures\ImportRigs.py"
Remove-Item Env:BLACKTHORN_MODELS,Env:BLACKTHORN_MATERIALS
.\Play.cmd castcheck 1440p
.\Play.cmd castcheck 1440p night
.\Play.cmd cryptcheck
.\Play.cmd castreel
& $blender -b --factory-startup --python-exit-code 1 -P Tools/Figures/Reel.py
~~~

[Rig.py](../Tools/Figures/Rig.py) validates the Blender point order against each BTK3 mesh before writing weights, rest joints and parent-relative transforms. [ImportRigs.py](../Tools/Figures/ImportRigs.py) uses the Unreal mesh descriptions to build the skeletal meshes, skeletons and sampled motion assets in `Content/Figures`. The game blends those samples on poseable mesh components. The two castcheck passes hold the reference poses for lighting review. The castreel pass checks the live walks, camera holds and movement outside the frame.

### Roadworn study

Open [Roadworn.blend](design/characters/Roadworn.blend) for the [knight and sorcerer](design/characters/Roadworn.png). Each figure has its own collection and root. Use Rendered shading with Cycles to see the finishes. Both are high-resolution static Blender studies in metres. They still need retopology, game UVs, texture baking, rigging and Unreal import.

- The [knight](design/characters/Knight-worn.png) wears a closed sallet with linked mail, a fluted cuirass and a madder wool tie. The [full figure](design/characters/Field-plate.png) shows the uneven mud line up the legs. Local deformations bend the plates and trim together. The packed wear map controls scratches and exposed edges. [Regalia.blend](design/characters/Regalia.blend) retains the [clean harness](design/characters/Knight.png).
- The [sorcerer](design/characters/Sorcerer.png) has layered purple robes, a veiled recess under the hood and a raised, desiccated hand. The hands use the CC0 MakeHuman HM08 base and male targets credited below. The armor, clothes, nails, fittings, wear map and surface shaders are original to the project. No additional asset downloads are needed.
- [Nightfall](design/characters/Nightfall.png) shows the two figures under cool light with a warm light near the hands. The lighting script leaves the saved studio intact.

[Figures-v5.blend](design/characters/Figures-v5.blend) keeps both Watchman poses and [both angel poses](design/characters/Angels-v5.png). The resting lids stay closed and dry. The pursuit sculpt has open marble eyes. Each pool follows the measured lower lid and the black streams taper into it. Compare the [studio close-up](design/characters/Lament-v5.png) with the [low-light view](design/characters/Vigil-v5.png).

Run from the project root in PowerShell with Blender 5.3. The final two commands refit the existing fourth study and render the result.

~~~powershell
$blender = "$env:ProgramFiles\Blender Foundation\Blender 5.3\blender.exe"
& $blender -b --factory-startup --python-exit-code 1 -P Tools/Figures/Regalia.py
& $blender -b docs/design/characters/Regalia.blend --python-exit-code 1 -P Tools/Figures/Roadworn.py
& $blender -b docs/design/characters/Roadworn.blend --python-exit-code 1 -P Tools/Figures/Nightfall.py
& $blender -b --factory-startup --python-exit-code 1 -P Tools/Figures/TearStudy.py
& $blender -b docs/design/characters/Figures-v5.blend --python-exit-code 1 -P Tools/Figures/Vigil.py
~~~

### Fourth study

[Figures-v4.blend](design/characters/Figures-v4.blend) keeps the angel's mouth relaxed in both poses. The resting figure has closed eyes. The pursuit figure has open marble eyes with glossy black tears flowing from the lower lids. The full poses appear in [Angels](design/characters/Angels-v4.png). The facial detail is visible in [Lament](design/characters/Lament-v4.png) and [Vigil](design/characters/Vigil-v4.png). The standing Watchman remains neutral. Compare the [original expression](design/characters/Neutral-Wynd.png) with the [grin](design/characters/Grin-v4.png) and [doorway view](design/characters/Wynd-v4.png). The grin uses the existing head, deformed lips and eyelids, individual teeth and adjusted facial hair. Both new expressions are static.

To regenerate this version and the low-light portrait from the project root, run the following in PowerShell.

~~~powershell
& "$env:ProgramFiles\Blender Foundation\Blender 5.3\blender.exe" -b --factory-startup --python-exit-code 1 -P Tools/Figures/Effigies.py -- --expressions
& "$env:ProgramFiles\Blender Foundation\Blender 5.3\blender.exe" -b docs/design/characters/Figures-v4.blend --python-exit-code 1 -P Tools/Figures/Vigil.py
~~~

### Third study

Open [Figures-v3.blend](design/characters/Figures-v3.blend) in Blender 5.3. The [lineup](design/characters/Figures-v3.png) is the default camera. The two angels and two Watchman poses are independent collections. The doorway pose is off to the right. Select a camera in the Outliner and press Ctrl + Numpad 0 to use it. The source scene includes both concept sheets as packed textures. The Watchman uses the colour portrait, while the marble heads use luminance masks for relief and shading.

| Study | Cameras and Cycles renders |
| --- | --- |
| Marble figures | [Angels](design/characters/Angels.png), [Benediction](design/characters/Benediction.png), [Lament](design/characters/Lament.png) |
| Watchman | [Watchman-v3](design/characters/Watchman-v3.png), [Wynd-v3](design/characters/Wynd-v3.png) |

The facial anatomy, hands and feet derive from the same CC0 anatomy listed below. The curls, feather groups, tunics and other cloth are editable meshes. The expressions are separate sculpts. The scene has overlapping parts, subdivision modifiers and a live mouth cut. It is intended for visual review before retopology, rigging or Unreal import.

Run the following from the project root to replace the third study and its six PNGs. Save hand edits separately first. The script sets the appropriate aspect ratio for each portrait. It uses CPU Cycles by default. Append `-- --gpu` to use an available OptiX device.

~~~powershell
& "$env:ProgramFiles\Blender Foundation\Blender 5.3\blender.exe" -b --factory-startup --python-exit-code 1 -P Tools/Figures/Effigies.py
~~~

The [crypt-light study](design/characters/Vigil.png) uses the Lament camera, a cool overhead source and a low warm light. Render it separately from the saved studio file. This command leaves the studio lighting unchanged on disk.

~~~powershell
& "$env:ProgramFiles\Blender Foundation\Blender 5.3\blender.exe" -b docs/design/characters/Figures-v3.blend --python-exit-code 1 -P Tools/Figures/Vigil.py
~~~

### Earlier studies

[Refine.py](../Tools/Figures/Refine.py) builds [the second study](design/characters/Figures-v2.blend) and its own previews. The first version follows.

[Figures.blend](design/characters/Figures.blend) contains two marble angel poses and two Watchman poses. The fourth collection, the doorway pose, sits to the right of the main camera. Select its root in the Outliner and frame the selection to find it. The Watchman uses a packed copy of [the concept sheet](design/characters/Watchman.png) for facial colour. The poses are static studies with separate mesh and curve parts.

Run Blender 5.3 from the project root to regenerate the scene and five PNGs. This replaces the generated studies, so save hand edits under a different name first.

~~~powershell
& "$env:ProgramFiles\Blender Foundation\Blender 5.3\blender.exe" -b --factory-startup --python-exit-code 1 -P Tools/Figures/Characters.py
~~~

The anatomy in Tools/Figures comes from MakeHuman's [HM08 base](https://github.com/makehumancommunity/makehuman/blob/master/makehuman/data/3dobjs/base.obj) and [macro targets](https://github.com/makehumancommunity/makehuman/tree/master/makehuman/data/targets/macrodetails) caucasian-female-young, caucasian-male-young and caucasian-male-old. All four files carry the September 2020 [CC0 dedication](https://creativecommons.org/publicdomain/zero/1.0/). Original notices are retained. The generator blends shapes, extracts parts, poses them and modifies facial geometry. The clothing, hair, wings and fittings are generated locally.

## High Wynd sidearm sounds

The sidearm and knife cues in `Content/Audio` combine original synthesis with [CC0](https://creativecommons.org/publicdomain/zero/1.0/) effects from OpenGameArt.

- [Hollywood-style pistol silencer sound effect](https://opengameart.org/content/hollywood-style-pistol-silencer-sound-effect) by bart provides the short pop in `WyndShotA`, `WyndShotB` and `WyndShotC`. Each take has its own attack, metallic accent and air burst. A synthesized bass pulse and a diffuse room response give the pop weight and a soft decay.
- [Gun reload sounds](https://opengameart.org/content/gun-reload-sounds) by SpringySpringo provides `gunreload1.wav`. The three accents in `WyndReload` follow the 1.55-second animation.
- [Gun Reload Sound Effects](https://opengameart.org/content/gun-reload-sound-effects) by Brian MacIntosh provides `clipload1.wav` and `clipload2.wav` for `WyndPickup`, the reload and the shot variations.
- [75 CC0 breaking / falling / hit sfx](https://opengameart.org/content/75-cc0-breaking-falling-hit-sfx) by rubberduck supplies `bfh1_wood_hit_03` and `bfh1_metal_hit_01`, `04` and `06` for the shots. `WyndContact` uses the first and last metal hits with `bfh1_metal_falling_03`. `WyndImpact` uses `bfh1_hit_01`, `bfh1_rock_hit_01` and `bfh1_rock_breaking_02`.

`WyndSwishA` and `WyndSwishB` are synthesized from three bands of filtered noise. The pitch drops as the sound passes the listener. The swishes crest about 0.18 seconds into the animation, just before contact.

Run `Tools/SidearmSound.py` first in Blender 5.3 to download, verify and mix the sources to mono WAV files under `Saved/Dev/WyndSources`. Then pass the same script to the [Unreal Python commandlet](architecture.md) to import and verify the nine SoundWave assets. Use `Tools/ActionSound.py` for both steps to rebuild only the three shot variations, swishes and contact.

## Knight movement sounds

`WyndHarness` layers small metallic contacts over a soft swish to suggest moving mail. `WyndClasp` pairs a rubbing sound with a muted plate tap. Both use rubberduck’s [CC0 sound collection](https://opengameart.org/content/75-cc0-breaking-falling-hit-sfx). The clips are `bfh1_metal_falling_05`, `bfh1_metal_hit_01`, `bfh1_metal_hit_06` and `bfh1_misc_04`.

Run `Tools/HarnessSound.py` in Blender 5.3 and then in the Unreal Python commandlet to rebuild only these two movement cues.
