# Blackthorn Project asset credits

The original masonry, paths, grass and sky use 11 textures from [Poly Haven](https://polyhaven.com/). The artists released these assets under the [CC0 1.0 public domain dedication](https://creativecommons.org/publicdomain/zero/1.0/). See [Poly Haven's license](https://polyhaven.com/license) for details.

| Source | Artists | Files used |
| --- | --- | --- |
| [Dark Rock 02](https://polyhaven.com/a/dark_rock_02) | Amal Kumar | 2K color, DirectX normal and ARM |
| [Mossy Stone Wall](https://polyhaven.com/a/mossy_stone_wall) | Amal Kumar | 2K color, DirectX normal and ARM |
| [Mossy Cobblestone](https://polyhaven.com/a/mossy_cobblestone) | Son Nguyễn | 2K color, DirectX normal and ARM |
| [Sparse Grass](https://polyhaven.com/a/sparse_grass) | Amal Kumar | 2K color |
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

The forest, village and cliff materials bring the total to 43 imported textures in `Content/Scans`, including the branch texture rendered in Blender. The [model workflow](architecture.md#rebuilding-the-blender-models) combines scans and original geometry into 42 Unreal models in `Content/Workshop`. The rose window, shutters and moon sign in Vesper Close are original Blender pieces.

High Wynd uses fifteen original models. Two more, the crescent sign and supper table, remain available for reuse. `Tools/Workshop.py` runs the following Blender scripts during asset preparation.

| Script | Models | Use |
| --- | --- | --- |
| [MoonInn.py](../Tools/MoonInn.py) and [InnBay.py](../Tools/InnBay.py) | `MoonInn`, `Supper`, `InnWalk` | Stonework, oriel, shutters, lantern, paving, wash stand and archived table |
| [InnDoor.py](../Tools/InnDoor.py) and [InnRoof.py](../Tools/InnRoof.py) | `InnDoor`, `InnRoof` | Studded plank doors, iron hardware, attic and slate roof |
| [InnGarden.py](../Tools/InnGarden.py) and [InnStores.py](../Tools/InnStores.py) | `InnGarden`, `InnStores` | Firewood, kindling pail, oak cask, hemp coil and tied sack |
| [Finery.py](../Tools/Finery.py) | `Crescent`, `Banner` | Tavern sign and Blackthorn standard |
| [WyndArch.py](../Tools/WyndArch.py) | `WyndArch`, `WyndRail` | Vaulted crossing and stone balustrade |
| [WyndMasonry.py](../Tools/WyndMasonry.py) | `WyndPost`, `WyndLantern` | Pierced brass lantern and carved stone post |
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
