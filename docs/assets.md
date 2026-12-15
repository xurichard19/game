# Blackthorn Project asset credits

## Greywater Vale

The [Gothic map](design/Greywater-Gothic.html) establishes the layout and four intended views. The [concept gallery](design/README.md) preserves the four original AI-generated PNGs as visual references. They stay outside Unreal's content directory. The player sees three-dimensional models and terrain built by the project.

Thirteen [Blender modules](architecture.md#rebuilding-the-blender-models) generate 80 outdoor Vale meshes. The model names below map to packages under `Content/Workshop`.

| Module | Exports | Details |
| --- | --- | --- |
| [ValeKeep.py](../Tools/ValeKeep.py) | `ValeKeep`, `ValeKeepGate`, `ValeKeepWard`, `ValeTurret`, `ValeCrownA` through `C` | The first three share the gate threshold. The separate round tower repeats down the cliff. Three worn stair sections share the same grade and rail sockets. |
| [ValeCathedral.py](../Tools/ValeCathedral.py) | `ValeOrra` with suffixes `West`, `Nave`, `Aisles`, `Bell`, `Spires`, `Cross`, plus `ValeFaceOrra` | All seven parts share the west door origin. The spires and lantern galleries stay visible across the gorge. The fine glazing, door bosses and leaf capitals cull separately. |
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

### St Orra’s interior

The 25 original meshes use [M_Orra](../Tools/M_Orra.hlsl) with the existing rock, strata, beam and twill textures. BTK3 finishes 51–57 select flame, luminous inlay, wax, stone, paving, woven cloth and stained glass. Each room has its own origin. The nave runs along +X from the west door. The tomb starts at the foot of the stairs.

| Module | `ValeOrra` suffixes |
| --- | --- |
| [ValeSanctuary.py](../Tools/ValeSanctuary.py) | Pier, Arcade, Aisle, Vault, East, Narthex, CryptDoor |
| [ValeRites.py](../Tools/ValeRites.py) | Altar, Reredos, Reliquary, Pew, BannerA, BannerB, Pricket, Votive, Censer, Swag |
| [ValeProcession.py](../Tools/ValeProcession.py) | Flags, Compass, Runner, Border |
| [ValeSepulchre.py](../Tools/ValeSepulchre.py) | Crypt, CryptStair, Shrine, Votives |

### High Wynd homes

These four original Blender modules produce 31 meshes. [M_Bothy.hlsl](../Tools/M_Bothy.hlsl) uses the project's existing CC0 rock, rubble, plaster and timber scans and its woven twill. The exporter bakes local visibility into BTK3 and follows the long axis of each timber. Finish 51 lights the coals and wicks, 52 models thin horn panes and 53 adds the worn pattern on the mat.

| Module | Exports | Origin |
| --- | --- | --- |
| [ValeRooms.py](../Tools/ValeRooms.py) | `ValeRoom` with suffixes `Flags`, `Oak`, `Joists`, `Stone`, `Lime`, `Boards`, `Left`, `Mid`, `Right`, `Pantry`, `Screen`, `Rug`, `Rushes`, `Ale`, `Dips`, `Ward` | The street wall faces +X. Side and rear panels face −X. |
| [ValeHearth.py](../Tools/ValeHearth.py) | `ValeHearth`, `ValeHearthDress` | Both meet the wall at X = 0, facing −X. |
| [ValeHousehold.py](../Tools/ValeHousehold.py) | `ValeBoxBed`, `ValePallet`, `ValePegRail`, `ValeKist` | Floor centre, with the head of each bed at +X and the pegs against the wall. |
| [ValeTrades.py](../Tools/ValeTrades.py) | `ValeTrestle`, `ValeStool`, `ValeBench`, `ValeMeal`, `ValeMending`, `ValeDraughts`, `ValeLoom`, `ValeCoopery`, `ValeFishery` | The three table settings share the trestle centre at 0.78 m. The work racks face −X. |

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
