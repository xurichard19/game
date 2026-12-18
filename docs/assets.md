# Blackthorn Project asset credits

## Greywater Vale

The [Gothic map](design/Greywater-Gothic.html) establishes the layout and four intended views. The [concept gallery](design/README.md) preserves the four original AI-generated PNGs as visual references. They stay outside Unreal's content directory. The player sees three-dimensional models and terrain built by the project.

Thirteen [Blender modules](architecture.md#rebuilding-the-blender-models) generate 80 outdoor Vale meshes. The model names below map to packages under `Content/Workshop`.

| Module | Exports | Details |
| --- | --- | --- |
| [ValeKeep.py](../Tools/ValeKeep.py) | `ValeKeep`, `ValeKeepGate`, `ValeKeepWard`, `ValeGateL`, `ValeGateR`, `ValeTurret`, `ValeCrownA` through `C` | The first three share the gate threshold. The oak leaves pivot at (−0.59, ±2.323, 0) m. The separate round tower repeats down the cliff. Three worn stair sections share the same grade and rail sockets. |
| [ValeCathedral.py](../Tools/ValeCathedral.py) | `ValeOrra` with suffixes `West`, `Nave`, `Aisles`, `Bell`, `Spires`, `Cross`, `PortalL`, `PortalR`, plus `ValeFaceOrra` | The two portal leaves pivot on the west jambs at (0.13, ±2.69, 1.35) m. The remaining seven parts share the west door origin. The spires and lantern galleries stay visible across the gorge. |
| [ValeYard.py](../Tools/ValeYard.py) | `ValeYard` | Churchyard enclosure and weathered markers. Reuses cathedral and street carving routines. |
| [ValeChurchyard.py](../Tools/ValeChurchyard.py) | `ValeReliquary`, `ValePaveCourt` | The iron canopy sits on the table tomb. The continuous courts use broad flags without road kerbs. |
| [ValeQuayside.py](../Tools/ValeQuayside.py) | `ValeFace` with suffixes `Herring`, `Mooring`, `Return`, `Shambles`, `PulleyLine` | Net spars, fenders, shutters, herb stalls and drying lines. The cloth shares the Wynd wind material. |
| [ValeWayside.py](../Tools/ValeWayside.py) | `ValeBellGable`, `ValeLintKiln`, `ValeMarch`, `ValeFieldGate`, `ValeHurdle` | Original field masonry and joinery. The standing walls face +X. Gate and fence lengths run along Y. [Waysides.cpp](../Source/BlackthornProject/Waysides.cpp) seats them on the terrain. |
| [ValeHouses.py](../Tools/ValeHouses.py) | `ValeHouseA` through `G`, `ValeFaceA` through `G`, `ValeGallery`, `ValeDraper` | Each house and its fittings share a street datum. A and C have lit sconces. F is a drying loft and G is a two-storey croft. Keep the doorway positions in `Burgh.cpp` and chimney mouths in `Grounds.cpp` aligned when changing the plots. |
| [ValeStreet.py](../Tools/ValeStreet.py) | `ValePaveA`, `ValePaveB`, `ValeTreadA`, `ValeTreadB`, `ValeWall`, `ValeWallHigh`, `ValeGutterA`, `ValeGutterB`, `ValeWyndSteps` | Cambered paving with shallow ruts, kerb debris, coping stones and a seven-step course for the steepest climb. |
| [ValeWynd.py](../Tools/ValeWynd.py) | `ValeFace` with suffixes `Canopy`, `Crescent`, `Flax`, `Billets`, `Creel` | Stitched oilskin, drying flax, bound firewood and a woven basket. The crescent sign stays in the asset library and has no placement on High Wynd. |
| [ValeLanding.py](../Tools/ValeLanding.py) | `ValeLanding`, `ValeSkiff`, `ValeDavit`, `ValeLouver` | Timber landings, clinker boats, rope hoist and a louvred mill roof. |
| [ValeUnderwood.py](../Tools/ValeUnderwood.py) | `ValeBent`, `ValeBracken`, `ValeHeather`, `ValeDuff`, `ValeRoots`, `ValeSward`, `ValeSnag`, `ValeBogMyrtle`, `ValeNurseLog`, `ValeWhin`, `ValeFoxglove` | Wind-bent grass, bracken, heather, woodland litter, exposed roots, short fescue, broken pine trunks sweet gale, gorse and foxgloves. |
| [ValeBridges.py](../Tools/ValeBridges.py) | `ValeMarketBridge`, `ValeHighArch`, `ValeMill` | Low crossing, Gothic span and wheel mill. The mill origin is at the waterline. |
| [ValeIron.py](../Tools/ValeIron.py) | `ValeRail`, `ValeMooring` | Forged rails along Crown Stair and iron-bound oak moorings fitted to quay height. |
| [ValeCrags.py](../Tools/ValeCrags.py) | `ValeCragA`, `ValeCragB`, `ValeCragC`, `ValeShelfA`, `ValeShelfB`, `ValeSpall` | Basalt outcrops, fractured ledges and rockfall. Blender joins fractured blocks and reduces the eroded surface before export. |
| [ValeSpeleothem.py](../Tools/ValeSpeleothem.py) | `ValeCragBed`, `ValeCragTalus`, `ValeCragOrgan`, `ValeCragCandles`, `ValeCragPendants`, `ValeCragCurtain` | Original limestone beds, collapse debris, fluted stalagmites, stalactite clusters and sheets of flowstone. |
| [ValeMereLantern.py](../Tools/ValeMereLantern.py) | `ValeMereLantern` | Original portable oil lantern with a pivoting handle, horn panels, vented cap and wick. The light sits 16 cm above the base on the east shore of Black Mere. |
| [ValeBellHollows.py](../Tools/ValeBellHollows.py) and [ValeHollowRail.py](../Tools/ValeHollowRail.py) | `ValeHollowBell`, `ValeHollowWindlass`, `ValeHollowShrine`, `ValeHollowRail`, `ValeHollowTally` | Retired cave props. The original casting, hoist, votive stand, rail and desk remain in the workshop archive. |
| [ValeCrofts.py](../Tools/ValeCrofts.py) | `ValeHouseH`, `ValeHouseI`, `ValeFaceDairy`, `ValeFaceFleece`, `ValeFaceLouvre` | Original dairy and wool loft on the G footprint with separate implements and a louvred drying bay for rear lanes. |
| [ValeTrade.py](../Tools/ValeTrade.py) | `ValeCart`, `ValeStall`, `ValeWell`, `ValeCooper`, `ValeWoodpile`, `ValeTrough`, `ValeShingle`, `ValeFaceDyeLine`, `ValeFaceHouseLine`, `ValeFaceWashday`, `ValeFaceRiddles` | Carts, covered pitches, wells, barrels, log stores, water troughs and hanging signs. |
| [ValeBanks.py](../Tools/ValeBanks.py) | `ValeRush`, `ValeDrift`, `ValeGravel` | Reed stands, fallen branches and shingle. Place at grade and align gravel with the terrain normal. |

[River shading](../Tools/M_River.hlsl) uses the scene's lighting and Lumen reflections. The lower half of red stores bridge shade, green tracks the open channel and blue marks foam from rocks, piers and the waterfall. The upper half of red marks spray particles, with the three colour channels carrying their normals.

[Falls](../Tools/M_Falls.hlsl) shades the two drops, windblown spray and impact foam. The spray shares the engine volume texture used by the drifting mist. Rebuild `/Game/Materials/M_Falls` with [FallsMaterial.py](../Tools/FallsMaterial.py) in the Unreal Python commandlet with rendering enabled.

[Drifting mist](../Tools/M_Haar.hlsl) uses the volume texture `/Engine/EngineSky/VolumetricClouds/T_VolumeNoiseShape64` supplied with Unreal Engine 5.9.

The Vale kit uses [M_Inn.hlsl](../Tools/M_Inn.hlsl). Finishes 32 and 45 use vertical wall UVs for splash height and world coordinates for mould. Finish 45 also traces the rubble height map at close range. Finish 39 accumulates streaks on limewash. Finish 43 controls wet flags. Individual turret slates use 27. Large roof slopes use the scanned courses in 46. Finish 48 projects fractured rock across the cliffs in world space. Adjacent instances weather differently. The inn door, shutters and lantern also supply reusable modelling routines for the houses.

Finish 50 uses [M_Line](../Tools/M_Line.hlsl) and the existing inn twill. [LineWind](../Tools/LineWind.hlsl) reads the distance below the pegs, leaving the rope fixed. The separate material keeps vertex motion off the surrounding beams and walls. The dyed wool, sieves, washstand fittings and fallen pine use original geometry and existing textures.

### The keep

The keep, its furniture and its textiles are original Blender models. Edit the modules below and rebuild them with [Workshop.py](../Tools/Workshop.py). The editable scenes are saved in `Saved/Dev/Workshop`. Scans supply surface colour and relief. The geometry, heraldry and wear patterns are authored here.

Each central hall measures 48 × 24 m. With the stairs, residential ranges and corner towers the house spans about 75 m from west to east. The [room tour](design/Keep.html) follows the three playable storeys and the west cliff. BTK3 finishes 61–71 select embers, glaze, parchment, leather, food, embroidery, velvet, garnet, water, straw and bread.

[M_Keep](../Tools/M_Keep.hlsl) and its moving standard variant share 4K diffuse and DirectX normal maps from Poly Haven. [KeepScans.py](../Tools/KeepScans.py) checks the file lengths and hashes in each asset manifest. The source photographs and processing are available under [CC0](https://polyhaven.com/license). The keep retains the shared 2K occlusion and roughness maps and the existing wood, rock face, lichen and orchard textures.

[Bell Hollows](../Tools/M_Hollows.hlsl) reuses the 4K Dark Rock 02 maps with Rock Face 03 and the 2K Rocky Trail scans listed below. The [pool shader](../Tools/M_HollowsPool.hlsl) generates drip and footfall rings procedurally.

| Scan | Credit | Use |
| --- | --- | --- |
| [Rough Linen](https://polyhaven.com/a/rough_linen) | colormass and Rico Cilliers | The weave follows the dye and seams of the cloth. Unreal resizes the 4096 × 4105 source to a 4096 × 4096 mipmapped texture. |
| [Dark Rock 02](https://polyhaven.com/a/dark_rock_02) | Amal Kumar | Relief on stone blocks and steps |
| [Smooth Concrete Floor](https://polyhaven.com/a/smooth_concrete_floor) | Dimitrios Savva | Fine aggregate in dressed stone |
| [Metal Plate 02](https://polyhaven.com/a/metal_plate_02) | Rob Tuytel | Hammer marks, oxidation and worn gilding |

[KeepCloth.py](../Tools/KeepCloth.py) settles cut panels around their attachments during the Blender build. It drives the bedding, hangings, curtain linings, table runners, kitchen and cellar textiles, gaol blankets and exposed pennants. The embroidered standards also follow the shared [hanging cloth simulation](../Source/BlackthornProject/KeepDraft.h) in play. Only those instances use [StandardWind](../Tools/StandardWind.hlsl).

| Module | Contents |
| --- | --- |
| [ValeFeast.py](../Tools/ValeFeast.py) | Entrance arch, flagstones, chandeliers and trestle tables over the gate. Each table includes pegged benches, folded linens, slipware and the remains of the meal. |
| [ValeGrandHall.py](../Tools/ValeGrandHall.py) | Paired suspended candle crowns, aisle inlay and gate wall |
| [ValeGrandGallery.py](../Tools/ValeGrandGallery.py) | Gothic balustrade, cornice, coffered bridges and vaulted aisles around the open court |
| [ValeRoyalScreen.py](../Tools/ValeRoyalScreen.py) | Stained rose, carved throne backdrop, candle stands, draped curtains and the west stair screen |
| [ValeTurnpike.py](../Tools/ValeTurnpike.py) | Vaulted stairs and lanterns. Rotate the dungeon flight through 180° and lower it 9 m. |
| [ValeVise.py](../Tools/ValeVise.py) | Two handed vaulted passages and a shared turnpike stair. The private stairs at the high end of the hall lead to the upper apartments. The treads, bent oak rail and lantern smoke follow the dimensions in [Turnpike.h](../Source/BlackthornProject/Turnpike.h) and the winding stair layer of M_Keep. |
| [ValeAudience.py](../Tools/ValeAudience.py) | Great window, hammerbeam roof, arcade, gallery and entrance bay |
| [ValeSeat.py](../Tools/ValeSeat.py) | Throne with a tufted velvet back, gilded oak mouldings and a rose-cut garnet. Also the dais, runner, braziers and crowned sun heraldry. |
| [ValeGaol.py](../Tools/ValeGaol.py) | Warded cells, recessed barred lights, watch desk, groin vaults and sluice. Two crosswalls separate the ward doors from the cellar traffic. |
| [ValeHouseholdKeep.py](../Tools/ValeHouseholdKeep.py) | Two kitchens for baking and roasting, brew vessels, buttery, scullery, constable’s office, a relief of the valley and the steward’s accounts. |
| [ValeChambers.py](../Tools/ValeChambers.py) | The upper suites, robing room, solar, private chapel, library, charter closet and bath. The figure on the chessboard, the tied harts in the hangings and the marked register are modelled in relief. |
| [ValeTurrets.py](../Tools/ValeTurrets.py) | Eight sets of tower fittings, one stone shell, three approaches and the vaulted link to the west postern. |
| [KeepUse.py](../Tools/KeepUse.py) | The banquet setting, battered table edges, fragments of glazed pottery, cloth repairs, spilled tallow and rail bindings use the parent modules’ finishes. |
| [KeepWear.py](../Tools/KeepWear.py) | The `HouseContacts` texture stores one channel of soft contact shadow per occupied storey. Alpha carries a tile of split and chipped stone. The offline bake reads actual room transforms, including scaled benches and rotated chairs. |
| [ValeUndercroft.py](../Tools/ValeUndercroft.py) | Double-faced walls, open doorways and fitted counters across the existing pier grid. Cask bays, tithe stores and property offices share a six-metre module. |
| [ValeYardCourt.py](../Tools/ValeYardCourt.py) | West postern, corbelled gallery, lanterns, stairs, scaffold, block, blood, rock bed and abutments. The opening is at (21, −38.6, −9) m in hall space. Turn the complete kit 180° around the sill. |
| [ValeCliffWork.py](../Tools/ValeCliffWork.py) | Derrick, torn standards, hanging lines, cliff ledges and ruined landing. The shrine, ledger, bells, wreath, personal effects and weathering share the same origin. Two original [perched ravens](../Tools/ValeRavens.py) use finish 90 on the west pier and the hoist. |
| [ValeOssuary.py](../Tools/ValeOssuary.py) | The scree shelf uses [ValeBones.py](../Tools/ValeBones.py) for 28 skeletons with separately placed skulls and [ValeWithered.py](../Tools/ValeWithered.py) for the one headless figure. The anatomy, ragged clothing, debris and terrain are original geometry. |
| [ValeHeadsman.py](../Tools/ValeHeadsman.py) and [HeadsmanRig.py](../Tools/HeadsmanRig.py) | The [portrait](design/characters/ThreeStrangers-v8.blend) supplies the Executioner. The rig has 25 bones. Each globe has its own pivot and both lids pivot on the head independently of the globe. The glove and carried prop share HandR. CourtWatch solves the shoulder and wrist against the stage in play. The Blender action and the 180-frame idle use the same rest coordinates. |
| [CourtRegalia.py](../Tools/CourtRegalia.py) and [CourtPatina.py](../Tools/CourtPatina.py) | Original court ornament and procedural wear. The two faces have separate painted masks for oxide, dried blood, scratches and surface relief. The workshop packs the texture into [CourtWatch.blend](design/characters/CourtWatch.blend) and exports it for the keep material. |
| [CourtDrag.cpp](../Source/BlackthornProject/CourtDrag.cpp) | Original spatial scrape synthesized from slip speed, irregular grain and plank crossings. A single local wear mask records the same contact on the planks. |

The [approach to Dunadd](https://www.historicenvironment.scot/visit/all/kilmartin-glen-dunadd-fort/history-and-stories/) informed the rock spur. The private lodgings at [Doune](https://www.historicenvironment.scot/visit/all/doune-castle/history-and-stories/) and the [plan of Warkworth’s great tower](https://www.english-heritage.org.uk/siteassets/home/visit/places-to-visit/warkworth-castle/school-visits/warkworth-castle_teachers-resource-pack_-ks2--ks3.pdf#page=11) informed the later medieval household. [Conwy](https://cadw.gov.wales/more-about-castell-conwy) informed the spiral stairs and the increasing privacy of the upper rooms. [Warkworth’s vaulted service chambers](https://www.english-heritage.org.uk/visit/places/warkworth-castle-and-hermitage/history/description/) informed the division of the lower floor. Greywater keeps its own Gothic architecture. The new models and effects use the project’s existing materials and original geometry.

After exporting the keep kits, run [KeepContacts.py](../Tools/KeepContacts.py) with Blender’s bundled Python and NumPy. It slices the actual geometry at several heights and blurs each silhouette according to its distance above the receiver. The RGB channels of `Saved/Dev/Workshop/KeepContacts.png` hold the audience floor, gallery and dungeon. Alpha holds the two table settings, desk, dais, cliff paving and scaffold. The two new squares on the right use separate floor heights. Finishes 72–82 cover the cut end grain, blood, skin, jute, eyes, leather, rock, vegetation, sky and water. Finishes 83–89 cover bone, burial cloth, silt, scree, skin, debris and plants. The ridges use the existing Fir Wood pines. The separate `BoneContacts.png` mask records three contact shadow radii in RGB and the elevation of the sloping ground in alpha. Bake both with `Tools/KeepContacts.py` after exporting `ValeCliffWork` and `ValeOssuary`. Build `M_Keep` with `Tools/materials.py` to import the masks. Keep the centre aisle and tabletop placements in the bake aligned with `Keep.cpp`. For the outer ranges export `KeepPlan.csv` and run `Tools/KeepWear.py` as described in the [keep review](architecture.md#keep-review). Bake only the fixed objects on the platform. The moving figure casts its own shadow. When importing the meshes, pass `"-DDC=(EnginePak=InstalledEnginePak,Local)" "-LocalDataCachePath=$PWD\DerivedDataCache" -NoZenAutoLaunch` to the editor so that Play can reuse the mesh cache.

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

The 43 houses in Vesper Close share the Wynd kit, scanned materials and Poly Haven household goods. The Close has its own fixtures and a workshop beneath one house. Only the Vesper rooms supply the `CloseSill` parameter to [M_Bothy.hlsl](../Tools/M_Bothy.hlsl). It anchors damp on the lower courses, mud at the entrance and soot beneath the joists. The outer house has heavier mould around the flags and the stairwell.

| Module | Exports | Origin |
| --- | --- | --- |
| [ValeClose.py](../Tools/ValeClose.py) | `ValeCloseTread`, `ValeCloseSill`, `ValeCloseShards`, `ValeCloseBlock`, `ValeCloseLath`, `ValeCloseLeaf` | Tracks start at the doorway. The damp skirting and broken lath face −X from the wall. The block and broken bowl sit on the floor. The straight pull door shares the Wynd hinge pin. |
| [ValeLinen.py](../Tools/ValeLinen.py) | `ValeWashLine`, `ValeRagBale` | The line hangs along Y from the underside of a joist. Each tied bundle sits on its base. |
| [ValePeat.py](../Tools/ValePeat.py) | `ValeCloseFire` | Shares the hearth origin and flame positions with `ValeHearthDress`. |
| `ValeTenants.py` | `ValeCobblerTools`, `ValeKilnWare`, `ValeSaltCatch`, `ValeFlaxWork` | Original trade settings share the trestle surface and candle position. |
| `ValeHouseCellar.py`, `ValeRooms.py` | `ValeHouseCellar`, `ValeBareFront` | The street shell has an open foundation. The casement and door frame inside have no household ornaments. |
| `ValeShutters.py` | `ValeShutterL`, `ValeShutterR` | Each slatted oak blind turns around a vertical iron hinge. The left leaf seats first, then the right covers the joint. The sockets and stops are part of `ValeBareFront`. |
| `ValeCellar.py` | `ValeHatchDeck`, `ValeHatchLeaf`, `ValeHatchStair`, `ValeCellar` | The sill sets floor zero. The door pin runs along local X. A pair of leaves covers the 3.47 m by 1.76 m opening. The floor below is at −3.32 m. |
| `ValeButchery.py` | `ValeButcherTable`, `ValeButcherChair`, `ValeButcherHooks`, `ValeButcherBones`, `ValeButcherShelf`, `ValeButcherDrain` | Original workshop models use the existing bone studies and ironwork. The hanging rail mounts to the bottom of a ceiling beam. |

Use `-- --vale ValeClose ValeLinen ValePeat ValeTenants ValeHouseCellar ValeRooms ValeShutters ValeCellar ValeButchery` with `Workshop.py`. For `ImportWorkshop.py`, set `BLACKTHORN_MODELS` to a comma-separated list of the changed exports above. Rebuild `M_Bothy` when its inputs change.

The Wynd police armory uses ten original display and room meshes. Each primary also exports a separate view mesh and animated insert with a shared origin. [ValeArmory.py](../Tools/ValeArmory.py) and [ValeDisplay.py](../Tools/ValeDisplay.py) share the door origin. [ValeLockers.py](../Tools/ValeLockers.py) supplies the five lockers and reusable transit case. [ValeConsole.py](../Tools/ValeConsole.py) supplies the desk, chair and noticeboard.

[ValeCompact.py](../Tools/ValeCompact.py) and [ValeLongCase.py](../Tools/ValeLongCase.py) generate the unbranded close-up models and their matching wall displays. The compact pairs a ribbed shell with polished black metal (finish 95). The AR combines satin bronze (94), dark trim and a glass rim (93). [ValeHands.py](../Tools/ValeHands.py) builds the knight’s layered gloves and sleeves, including separate support poses for each primary and a relaxed reach pose for transitions. The supplied images and clips served as visual references. The meshes are original.

[ValeSidearm.py](../Tools/ValeSidearm.py) uses the same black finish on the unbranded pistol with softer graphite and textured grip surfaces. [ValeKnife.py](../Tools/ValeKnife.py) pairs dark trim with satin steel (96). Both are original meshes shared between the display and first-person view. The two right glove sculpts each have a matching release pose. The leather, mail and overlapping cuff plates stay connected at a common wrist pivot.

The [four reusable display props](architecture.md#armory-props) use [M_Stores.hlsl](../Tools/M_Stores.hlsl) with ambientCG’s [Metal 009](https://ambientcg.com/view?id=Metal009) brushed metal maps. The cabinet and the props share Rob Tuytel’s [Metal Plate 02](https://polyhaven.com/a/metal_plate_02). [M_Armory.hlsl](../Tools/M_Armory.hlsl) uses Dimitrios Savva’s [Smooth Concrete Floor](https://polyhaven.com/a/smooth_concrete_floor) alongside the existing rock, plaster, plank and twill textures. All three new sets are [CC0](https://creativecommons.org/publicdomain/zero/1.0/). [WyndSources.py](../Tools/WyndSources.py) verifies the downloads. The nine 2K texture packages live under `Content/Scans`.

The [wooden bucket](https://polyhaven.com/a/wooden_bucket_01), [wicker basket](https://polyhaven.com/a/wicker_basket_01), [wooden crate](https://polyhaven.com/a/wooden_crate_02), [yellow onion](https://polyhaven.com/a/yellow_onion) and plank maps are [CC0 from Poly Haven](https://polyhaven.com/license). The bucket and crate retain the original open edges at the ends of fittings and inset panels. Materials use the 1K glTF diffuse, OpenGL normal and packed occlusion, roughness and metal maps. The separate plank scan uses 2K and DirectX normals.

PagDev released [Fireplace Sound loop](https://opengameart.org/content/fireplace-sound-loop) under [CC0](https://creativecommons.org/publicdomain/zero/1.0/). [WyndSources.py](../Tools/WyndSources.py) verifies the downloads and converts the stereo recording to a mono emitter. [WyndSound.py](../Tools/WyndSound.py) imports the looping sound. The latch, hinge and closing sounds are generated in [WyndFire.cpp](../Source/BlackthornProject/WyndFire.cpp).

## Landscape textures

The landscape and buildings use 32 textures restored by [DownloadScans.ps1](../Tools/DownloadScans.ps1). The [Poly Haven artists](https://polyhaven.com/) released these assets under the [CC0 1.0 public domain dedication](https://creativecommons.org/publicdomain/zero/1.0/). See [Poly Haven's license](https://polyhaven.com/license) for details.

| Source | Artists | Files used |
| --- | --- | --- |
| [Dark Rock 02](https://polyhaven.com/a/dark_rock_02) | Amal Kumar | 2K color, DirectX normal and ARM |
| [Mossy Stone Wall](https://polyhaven.com/a/mossy_stone_wall) | Amal Kumar | 2K color, DirectX normal and ARM |
| [Mossy Cobblestone](https://polyhaven.com/a/mossy_cobblestone) | Son Nguyễn | 2K color, DirectX normal and ARM |
| [Sparse Grass](https://polyhaven.com/a/sparse_grass) | Amal Kumar | 2K color, DirectX normal and ARM |
| [Aerial Grass Rock](https://polyhaven.com/a/aerial_grass_rock) | Rob Tuytel | 2K color, DirectX normal and ARM for exposed turf and ledges, 15 m per tile |
| [Rocky Trail](https://polyhaven.com/a/rocky_trail) | Amal Kumar | 2K color, DirectX normal and ARM for loose stone beside ruts, 2 m per tile |
| [Grass Path 2](https://polyhaven.com/a/grass_path_2) | Rob Tuytel | 2K color, DirectX normal and ARM for tracks, gravel banks and the shallow ford |
| [Castle Wall Slates](https://polyhaven.com/a/castle_wall_slates) | Rob Tuytel | 4K color, DirectX normal, ARM and height for rubble walls |
| [Rock Face 03](https://polyhaven.com/a/rock_face_03) | Dario Barresi and Rico Cilliers | 4K color, DirectX normal and ARM for fractured stone and Bell Hollows |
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

Use `Workshop.py -- --conifers-only` to rebuild the four firs with the existing needle texture. The scan wraps continuously over the flared root collar and up the trunk. The trunk and limbs share one opaque section. The importer checks that all four levels keep a separate needle mask.

The forest, village and cliff materials share textures in `Content/Scans`, including the branch texture rendered in Blender. [Conifers.py](../Tools/Conifers.py) combines scanned trunks with generated branches. [Workshop.py](../Tools/Workshop.py) also prepares the scanned fern clumps and moss-covered rocks. The project retains the original 42 workshop models alongside the Vale collection.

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

### Three strangers

Open [GreywaterCast-v4.blend](design/characters/GreywaterCast-v4.blend) in Blender 5.3 for the [six-figure lineup](design/characters/ThreeStrangers-v8-Scale.png). Keep it beside [ThreeStrangers-v8.blend](design/characters/ThreeStrangers-v8.blend) and [HighWynd-v4.blend](design/characters/HighWynd-v4.blend). The small lineup file links the editable collections in those two files by relative path. Choose **Heights**, **Day** or **Night** from the view-layer selector. The latter two switch the Ripper and angel together under fixed light. The mage stands between the angel and the Executioner in all three views. His dark purple robe and hood come from the 1.85 m Sorcerer in High Wynd.

[Chapel portraits](design/characters/ThreeStrangers-v8-Outcasts.png) · [Front](design/characters/ThreeStrangers-v8.png) · [Back](design/characters/ThreeStrangers-v8-Reverse.png) · [High Wynd](design/characters/HighWynd-v4.png)

- **Hollow Knight.** The [armour study](design/characters/ThreeStrangers-v8-Armour.png) shows a 2.85 m figure measured to the top of the lowered helmet. Its raised visor opens onto an empty shell. [Hollow.py](../Tools/Figures/Hollow.py) builds the plate, torn mantle and supporting harness over [Stature.blend](design/characters/Stature.blend). [Reliquary.py](../Tools/Figures/Reliquary.py) shapes the platinum and gilded surfaces, chipped laurel engraving, dents and pitting along exposed edges. [HollowBreaches.py](../Tools/Figures/HollowBreaches.py) cuts one hole in the breastplate and the other in the exposed gold shoulder plate. Both holes have turned edges and an open cavity behind them. [Threadbare.py](../Tools/Figures/Threadbare.py) cuts long splits and smaller worn patches into the mantle and follows the torn edges with loose yarn and broken gilt binding.
- **Executioner.** The [build comparison](design/characters/ThreeStrangers-v6-Build.png) shows V5 on the left and V6 on the right, both 1.95 m to the top of the hood. V8 keeps the V6 Executioner. The [anatomy](../Tools/Figures/HeadsmanAnatomy.py) and [face](../Tools/Figures/HeadsmanVisage.py) use the local CC0 MakeHuman HM08 base and male targets. [HeadsmanHood.py](../Tools/Figures/HeadsmanHood.py) fits the burlap sack to the eyes and packs the woven texture. [HeadsmanSkin.py](../Tools/Figures/HeadsmanSkin.py) adds pigmentation and scars. [HeadsmanBody.py](../Tools/Figures/HeadsmanBody.py) and [HeadsmanFinish.py](../Tools/Figures/HeadsmanFinish.py) build the apron, fittings and bloodstain mask. To inspect the [hood fitting](design/characters/ThreeStrangers-v6-Fitting.png), switch to camera 09 and toggle **Hood | hide to reveal face** under **III / Executioner**. Camera 10 frames the eye openings.
- **Ripper.** [WatchmanFinish.py](../Tools/Figures/WatchmanFinish.py) keeps the original [High Wynd](design/characters/HighWynd.blend) facial projection, eyes, teeth, brows and goatee in [both expressions](design/characters/HighWynd-v4-Watchman.png). The later scalp groom and [tailored clothing](design/characters/HighWynd-v4-Habits.png) remain. [WatchmanPose.py](../Tools/Figures/WatchmanPose.py) staggers his feet, turns his shoulders and braces his hand against the hidden jamb. The [lean study](design/characters/HighWynd-v4-Lean.png) shows the 1.85 m night pose from the front, at the corner and in profile. He stands 1.95 m upright.
- **Plague Doctor.** The 1.95 m [physician](../Tools/Figures/Pestilence.py) retains the [stitched beak and smoked lenses](../Tools/Figures/PhysicMask.py) and [fitted cape and sleeves](design/characters/ThreeStrangers-v4-Physician.png). The supplied photograph guided his tailoring and pose.
- **Marble angel.** [LamentFinish.py](../Tools/Figures/LamentFinish.py) retains the [closed and open eyes](design/characters/HighWynd-v2-Vigil.png) and [carved wings](design/characters/HighWynd-v2-Wings.png) of the previous study. The figure measures 2.40 m at rest and 2.55 m to the raised wings in pursuit.

Use frames 1, 61, 121 and 181 in ThreeStrangers-v8 for the front, profile, back and opposite profile during its ten-second turntable. Cameras 03 and 13 through 16 cover the Knight. Use camera 15 for the breastplate and shoulder and camera 16 at frame 121 for the back of the mantle.

The seated Hollow Knight in Black Mere comes from this studio. Run [Regent.py](../Tools/Figures/Regent.py) in background Blender from the project root, then [RegentImport.py](../Tools/Figures/RegentImport.py) in the Unreal Python commandlet. It builds `ValeRegent` and a 27-joint rig with independent elbow plates, knee plates, tassets, gauntlets and mantle. [RegentPose.cpp](../Source/BlackthornProject/RegentPose.cpp) animates the bind pose. Export [ValeRegentBlade](../Tools/ValeRegentBlade.py) with `Workshop.py -- --vale ValeRegentBlade` and import it with `BLACKTHORN_MODELS=ValeRegentBlade`. Keep the primary grip at the origin, the pommel on +Z and the point 1.65 m below the grip.

Previous studies include [V1](design/characters/ThreeStrangers.blend), [V2](design/characters/ThreeStrangers-v2.blend), [V3](design/characters/ThreeStrangers-v3.blend), [V4](design/characters/ThreeStrangers-v4.blend), [V5](design/characters/ThreeStrangers-v5.blend), [V6 before the two openings and cape tears](design/characters/ThreeStrangers-v6.blend), [V7 with both holes in the chest](design/characters/ThreeStrangers-v7.blend), the [previous lean](design/characters/HighWynd-v3.blend), the [first lineup](design/characters/GreywaterCast.blend), [second lineup](design/characters/GreywaterCast-v2.blend) and [third lineup](design/characters/GreywaterCast-v3.blend).

Run the scripts from the project root in this order. [WyndPortraits.py](../Tools/Figures/WyndPortraits.py) reads the original packed sculpts. [Triptych.py](../Tools/Figures/Triptych.py) saves the three-character studio before loading the nighttime Ripper into the temporary [chapel set](../Tools/Figures/UnderBells.py). [GreywaterCast.py](../Tools/Figures/GreywaterCast.py) links the two studies and checks the three view layers on reopening. [HeadsmanReview.py](../Tools/Figures/HeadsmanReview.py) measures arm sections and photographs the V5 and V6 Executioners with the same lens.

~~~powershell
& $blender -b --factory-startup --python-exit-code 1 -P Tools/Figures/WyndPortraits.py -- --render --watchman --costumes --lean --verify
& $blender -b --factory-startup --python-exit-code 1 -P Tools/Figures/Triptych.py -- --review --render --rear --armour --fit --outcasts
& $blender -b --factory-startup --python-exit-code 1 -P Tools/Figures/GreywaterCast.py -- --render
& $blender -b --factory-startup --python-exit-code 1 -P Tools/Figures/HeadsmanReview.py
~~~

### Current sculpt review

Run `.\Play.cmd cast` to see the knight, sorcerer and both Rippers walk from the inn, turn back, climb seven courses of High Wynd and descend. Run `.\Play.cmd stairs` to start by the [stair climb and descent](design/characters/HighWynd-Stairs.mp4). Use **N** to switch between sunrise, night and overcast. The street preview adds a soft reflection from the cooper's frontage. It leaves the street collision unchanged and runs only in the preview.

In ordinary play, descend the church stairs to see six angels on each side of the crypt. Use `.\Play.cmd crypt` for a direct visit. Each statue starts upright with its eyes closed and a distinct gesture. It waits for a first sighting and holds its whole pose while its bounds intersect the camera view. After a brief delay outside the frame, it can shift within its bay and lift its gaze while retaining the same gesture. The statues have no blocking collision.

[Watch the in-engine motion study](design/characters/HighWynd-Motion.mp4) or open [HighWynd-Rigged.blend](design/characters/HighWynd-Rigged.blend). The Blender timeline plays the idle and walk previews at 30 fps. Select a walking character's armature and choose Idle or Walk for an individual loop. Its High Wynd action includes travel, stops, turns and the return trip. On the Benediction armature, frames 2 through 13 of the Crypt poses action show the twelve resting poses in pairs from the stairs to the shrine.

[Four walks in profile](design/characters/HighWynd-Footwork.mp4) · [Twelve resting poses](design/characters/CryptPoses.png) · [Crypt aisle](design/characters/CryptAisle.png) · [Side view](design/characters/CryptRow.png)

[Sunrise](design/characters/WyndCast.png) · [Night](design/characters/WyndCastNight.png) · [Street approach](design/characters/WyndLane.png) · [Angels](design/characters/WyndAngels.png) · [Knight and sorcerer](design/characters/WyndPair.png) · [Ripper poses](design/characters/WyndWatch.png)

[HighWynd.blend](design/characters/HighWynd.blend) contains all six editable sculpts. Its [front view](design/characters/HighWynd.png) uses a level floor and an orthographic camera. The angel measures 2.40 m standing and reaches 2.55 m at the raised wings in pursuit. The Ripper stands 1.95 m tall and reaches 1.91 m when leaning. The knight measures 1.88 m to the helmet and the sorcerer 1.85 m to the hood.

The two studio cameras show the [Ripper's hair and expressions](design/characters/WyndHair.png) and the [sorcerer's stained robes](design/characters/WyndCloth.png).

[VesperFace.py](../Tools/Figures/VesperFace.py) fits the Ripper’s grin to the upright Watchman’s head joint. `Tools/Figures/VesperGaze.py` fits his neutral portrait to the street rig and builds the moving eyes shared by both poses. Run both with Blender from the project root, set `BLACKTHORN_MODELS` to `ValeVesperFace,ValeVesperCalm,ValeVesperEye` and use `ImportWorkshop.py`. For just the eyes, pass `-- --eye-only` to the gaze script and import only `ValeVesperEye`. The cornea picks up reflections from the scene. Check the hazel irises and lid shadows under both skies and at the hatch.

The upright portrait has its own tapered mouth corners. The rest of the sculpt is shared. `VesperStalker.cpp` synthesizes the pivot steps, overhead run, iron hinges and closing wood. `VesperWindow.cpp` times those sounds to the boots and blinds.

[Procession.py](../Tools/Figures/Procession.py) assembles [Stature](design/characters/Stature.blend) and [Figures-v5](design/characters/Figures-v5.blend). It scales each root uniformly, fits dark hair to the Ripper's scalp and adds stains to the sorcerer's plum cloth. [Cast.py](../Tools/Figures/Cast.py) bakes those scales into the street meshes after projecting the knight's wear map. It also bakes short-range visibility. The character material uses the wear map and the existing Watchman concept sheet.

Use the [workshop environment](architecture.md#export) from the project root after building the editor module. Start at Cast.py to export an existing HighWynd scene. The first two commands regenerate the Blender studies.

~~~powershell
& $blender -b --factory-startup --python-exit-code 1 -P Tools/Figures/Stature.py
& $blender -b --factory-startup --python-exit-code 1 -P Tools/Figures/Procession.py -- --render --details
& $blender -b --factory-startup --python-exit-code 1 -P Tools/Figures/Cast.py
& $blender -b --factory-startup --python-exit-code 1 -P Tools/Figures/Rig.py
& $blender -b --factory-startup --python-exit-code 1 -P Tools/Figures/CryptStudy.py
& $blender -b --factory-startup --python-exit-code 1 -P Tools/Figures/WalkStudy.py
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
.\Play.cmd stairreel
& $blender -b --factory-startup --python-exit-code 1 -P Tools/Figures/Reel.py -- --stairs
.\Play.cmd stairreel 900p night
~~~

[Rig.py](../Tools/Figures/Rig.py) validates the Blender point order against each BTK3 mesh before writing weights, rest joints and parent-relative transforms. [Footsteps.py](../Tools/Figures/Footsteps.py) solves the legs against fixed footprints and checks planted soles throughout the route. [Devotions.py](../Tools/Figures/Devotions.py) defines the gestures for each pair of crypt bays. [ImportRigs.py](../Tools/Figures/ImportRigs.py) builds the skeletal meshes, skeletons and sampled motion assets in `Content/Figures`. Unreal uses the same samples for the component's travel and the joint poses. The two castcheck passes hold the reference poses for lighting review. The castreel pass checks the live walks, camera holds and movement outside the frame.

#### Walking performances

The knight and both Ripper sculpts use different sections of Carnegie Mellon take [38_04](https://github.com/una-dinosauria/cmu-mocap/blob/master/data/038/38_04.bvh). The sorcerer uses the slower [36_02](https://github.com/una-dinosauria/cmu-mocap/blob/master/data/036/36_02.bvh). The data used in this project was obtained from [mocap.cs.cmu.edu](https://mocap.cs.cmu.edu/). The database was created with funding from NSF EIA-0196217. CMU permits use in games and animation and prohibits selling the data itself, including converted copies. [Bruce Hahne's BVH conversion](https://github.com/una-dinosauria/cmu-mocap/blob/master/READMEFIRST.txt) adds no restrictions.

[WalkTakes.npz](../Tools/Figures/WalkTakes.npz) contains the filtered movement tracks needed to rebuild the walks. To regenerate the tracks, put `38_04.bvh` and `36_02.bvh` in `Saved/Dev/WalkReference` and run [Capture.py](../Tools/Figures/Capture.py) from the project root with Python and NumPy before running Rig.py. Footsteps.py fits the recorded motion to each costume and skeleton. The Blender action shows the original level walk. Unreal extends its uphill return over the actual street.

#### Foot placement on the Wynd

ImportRigs.py samples the top faces of ValePaveA, ValePaveB and ValeWyndSteps into `Content/Figures/WyndFooting.uasset` at 2 cm intervals. Rebuild that package after changing the source stones. At street creation, [FigureFooting.cpp](../Source/BlackthornProject/FigureFooting.cpp) uses the placed modules' transforms to fit a support plane under each boot. It places one foot per tread, plans the turn, and looks ahead to lower the hips before a drop. At playback it solves both legs against these contacts and adjusts the toe bends and robe. This targets the static High Wynd paving. The player's smooth collision ramp and the statues' camera checks remain separate.

The two reel checks sample each complete route at 60 Hz. Look for four `WYND_IK` passes with seven rises and seven drops, followed by `WYND_STAIR_REEL PASS` in the stair review. The night pass records matching stills every second.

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

The armory cues in `Content/Audio` combine original synthesis with [CC0](https://creativecommons.org/publicdomain/zero/1.0/) effects from OpenGameArt.

- [Hollywood-style pistol silencer sound effect](https://opengameart.org/content/hollywood-style-pistol-silencer-sound-effect) by bart provides the short pop in `WyndShotA`, `WyndShotB` and `WyndShotC`. Each take has its own attack, metallic accent and air burst. A synthesized bass pulse and a diffuse room response give the pop weight and a soft decay.
- [Gun reload sounds](https://opengameart.org/content/gun-reload-sounds) by SpringySpringo provides `gunreload1.wav`. The three accents in `WyndReload` follow the 1.55-second animation.
- [Gun Reload Sound Effects](https://opengameart.org/content/gun-reload-sound-effects) by Brian MacIntosh provides `clipload1.wav` and `clipload2.wav` for `WyndPickup`, the reload and the shot variations.
- [75 CC0 breaking / falling / hit sfx](https://opengameart.org/content/75-cc0-breaking-falling-hit-sfx) by rubberduck supplies `bfh1_wood_hit_03` and `bfh1_metal_hit_01`, `04` and `06` for the shots. `WyndContact` uses the first and last metal hits with `bfh1_metal_falling_03`. `WyndImpact` uses `bfh1_hit_01`, `bfh1_rock_hit_01` and `bfh1_rock_breaking_02`.

`WyndSwishA` and `WyndSwishB` are synthesized from three bands of filtered noise. The pitch drops as the sound passes the listener. The swishes crest about 0.18 seconds into the animation, just before contact.

For the current surface responses run `Tools/WyndContactSound.py` in Blender, then in the Unreal Python commandlet. It synthesises the three variations each of `WyndImpactStone`, `WyndImpactWood` and `WyndImpactMetal` from seeded noise, decaying tones and short reflections. These are original project sounds. The earlier `WyndImpact` remains in the source bank.

Use `Tools/WyndAutomaticSound.py` in Blender and then in Unreal to build the ten primary cues. The four `WyndCompact` and four `WyndRifle` shots use the same credited CC0 pop, clicks, wood and metal hits above with new noise layers, synthesised transients and room responses. `WyndCompactReload` and `WyndRifleReload` use the same CC0 reload, click and impact sources with distinct timing and cloth layers.

Run [WyndEcho.py](../Tools/WyndEcho.py) in Blender and then in the Unreal Python commandlet to rebuild the 11 direct shots and their 12 stereo returns together. The script uses the credited recordings above. It mixes each family's opening transients with original, seeded impulse responses for the armory, homes, street and countryside. The stereo files contain only reflected sound. Rebuild them after changing the direct mix.

Run `Tools/SidearmSound.py` first in Blender 5.3 to download, verify and mix the sources to mono WAV files under `Saved/Dev/WyndSources`. Then pass the same script to the [Unreal Python commandlet](architecture.md) to import and verify the nine SoundWave assets. Use `Tools/ActionSound.py` for both steps to rebuild only the three shot variations, swishes and contact.

## Knight movement sounds

`WyndHarness` layers small metallic contacts over a soft swish to suggest moving mail. `WyndClasp` pairs a rubbing sound with a muted plate tap. Both use rubberduck’s [CC0 sound collection](https://opengameart.org/content/75-cc0-breaking-falling-hit-sfx). The clips are `bfh1_metal_falling_05`, `bfh1_metal_hit_01`, `bfh1_metal_hit_06` and `bfh1_misc_04`.

Run `Tools/HarnessSound.py` in Blender 5.3 and then in the Unreal Python commandlet to rebuild only these two movement cues.

## Reusable Greywater NPC bases

[ValeBases.blend](design/characters/ValeBases.blend) contains six independent Blender 5.3 collection assets. See the [lineup](design/characters/ValeBases.png). In a new file, use File → Append → ValeBases.blend → Collection and choose one character. Disable Instance Collections for direct edits. Zero the rig location to center the character. The horse has a presentation rotation around Z. Save variants separately because rebuilding replaces the master.

The five human bodies share 13,380 vertex indices, UVs and a 22-bone hierarchy. Rest proportions vary. Refit garments after transferring them. Edit the Body mesh for a likeness and adjust the separate eyes, brows and hair to match. The dark foundation is a material assignment on Body. Shirt, collar, buttons, belt, clasp, breeches and boots are separate meshes. Make shared materials single-user before recoloring one character. The bay horse has a separate 21-bone hierarchy, voxel-remeshed body, mane, tail and hooves. These are Blender authoring bases with initial weights. Check deformation and clipping in actual actions before retopology or game export.

Rebuild from the project root with Blender 5.3 using `blender -b --factory-startup --python-exit-code 1 -P Tools/Figures/ValeBases.py`. The [generator](../Tools/Figures/ValeBases.py) uses the HM08 assets credited above and two additional MakeHuman [macro targets](https://github.com/makehumancommunity/makehuman/tree/master/makehuman/data/targets/macrodetails), caucasian-female-old and caucasian-male-child. Both retain their September 2020 CC0 notices in Tools/Figures. Ages are approximate blends. The horse, clothing and accessories are generated locally.

### Greywater villagers

[ValeVillagers.blend](design/characters/ValeVillagers.blend) contains three standalone Blender 5.3 collection assets. Compare the [full-length lineup](design/characters/ValeVillagers.png) with the [three portraits](design/characters/ValeVillagers-Faces.png). The original six bases remain in ValeBases.

| Portrait | Work clothes |
| --- | --- |
| [Iain, 67](design/characters/Iain.png) | Felt cap, pinned and patched shoulder mantle, moss wool and a hemp girdle |
| [Donnchadh, 42](design/characters/Donnchadh.png) | Faded madder tunic, laced neck, leather purse and spiral leg wraps |
| [Mairi, 22](design/characters/Mairi.png) | Linen kerchief, woad-blue gown and a mended work apron |

Append a collection and clear the armature's location and rotation to centre a new variant. Use Cycles rendered shading to see the skin, hair and cloth. Camera 01 shows the group, cameras 02–04 frame the individual faces and camera 05 shows the back. The portrait renders use a 6:7 frame. Each body retains the HM08 topology and UVs, plus a separate fitted facial UV layer and a mask for skin under the clothes.

The [clothing close-ups](design/characters/ValeVillagers-Cloth.png) use cameras 06–08. Iain’s mantle hangs from a ring pin, Donnchadh’s sleeves gather at the inner elbow and Mairi’s apron pulls up at the knot. The folds are modelled in the resting garments. The `Exposure` colour attribute controls soil, edge wear and crease shading in its red, green and blue channels. Hide the separate `Dried clay`, `Caught straw`, `Grass husks` and `Hemp lint` objects for a cleaner variant. The embedded `VillageTailor.py` builds the folds, patches, loose threads and debris from fixed seeds.

The anatomy uses the CC0 MakeHuman base and age targets credited above. The packed facial colour reference was generated with OpenAI image generation for this project. The eyes, hair strands, garments, fastenings and fabric finishes were built in Blender. The build scripts are embedded as text blocks. The sculpt library retains the shared 22-bone base with its fitting weights.

#### Walking and resting

Watch the [Market Bridge walk](design/characters/ValeVillagers-Motion.mp4) or inspect the [game meshes in studio light](design/characters/ValeVillagers-Materials.png). [The motion library](design/characters/ValeVillagers-Motion.blend) has three independent rigs. Each has four in-place actions sampled at 30 Hz. In Blender, select the armature and switch actions in the Action Editor. Idle and Walk loop. StepOff leaves the standing pose and Settle returns to it.

| Unreal asset prefix | Speed (m/s) | Distance per four steps (m) | Walk | StepOff / Settle | Idle | Triangles at LOD 0 / 1 / 2 / 3 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| ValeIain | 0.712 | 2.018 | 85 | 53 / 53 | 260 | 90,009 / 22,502 / 11,250 / 5,625 |
| ValeDonnchadh | 1.257 | 2.682 | 64 | 40 / 40 | 228 | 74,759 / 18,688 / 9,343 / 4,671 |
| ValeMairi | 1.079 | 2.409 | 67 | 42 / 42 | 242 | 66,139 / 16,533 / 8,264 / 4,133 |

Durations count frame intervals. The end key closes each loop. One walk cycle covers two strides, with individual timings for each foot. The ankle path, push-off, weight shift and shoulder motion use the CMU 36_02 and 38_04 recordings credited above. Each heel stays fixed as the sole rolls down. The knee bends and the hips settle over the planted leg before the trailing foot rolls over its ball and toe. Iain keeps both feet on the ground together longer and his swinging boot travels lower. The first and last steps use the same planted footprints as the resting pose.

To check for sliding, sample the skinned boots in world space at 60 Hz with the listed travel speed on level ground. Track each sole vertex that stays within 2 mm of the ground for two consecutive samples. The largest horizontal shift per sample in the steady walks fell from 4.02 to 0.83 mm for Iain, 2.41 to 0.95 mm for Donnchadh and 5.77 to 1.10 mm for Mairi. This measures motion in the exported poses before the bridge adjustment.

The hands clear the moving clothes during the bake. The eyes, lids, shawl, skirt, apron, veil, ties and pouches have their own tracks. The Wynd adds knee and hem corrections to the level-ground cloth tracks. The fabric has no live wind or collision response.

All three use one opaque two-sided material with two shared streaming 4096 × 4096 textures. `T_VillageCloth` stores colour and `T_VillageRelief` packs the two tangent-space normal components and roughness. Each uses BC7 compression. Each character has one mesh section per level and at most four joint influences per vertex.

Pair each `_Body` in `/Game/Figures` with its own `_Idle`, `_StepOff`, `_Walk` and `_Settle`. Drive the walk by distance, scaling playback by actual speed divided by the listed speed. For the exact joins use the phase and travel curves in `VillageWalk.cpp`. The opening and closing clips each cover one stride. The bridge sequence travels five, seven and six strides respectively, so the two men enter Settle half a cycle later than Mairi relative to the walk loop.

#### Villagers among the lower burgh houses

Run `.\Play.cmd villagers` to face the first block of houses. Mairi starts here, Donnchadh midway up the street and Iain on the upper residential block. Their 176.5 m route begins beyond the bridge approach and turns back before the bend into High Wynd. All three change pace, ease around bends, take breaks and favour open ground away from the others' planned stops. They can yield to a player in their path and turn back if the way stays blocked.

During a close pass a villager may carry on, glance across or finish the current steps and pause. The eyes, head, neck and upper body turn toward the player's viewpoint and ease back as the player leaves. A villager can also notice someone standing still. A sight check, a cooldown and one decision per encounter keep them from repeatedly staring. The three remain nonblocking and have no dialogue or combat behaviour.

`VillageStreet.cpp` follows the residential streets in `Survey.cpp`, including one flight of individual stone steps. The game samples the paving and junction triangles when planning footsteps. It uses separate foot placements for heel strike and toe roll while the player keeps continuous collision. After changing the paving, regenerate `WyndFooting` with `UFigurePaving::BakePaving`. For the bridge and the individual treads, run `Tools/Figures/VillageImport.py` in Unreal with `VILLAGE_STAGE=floor` to rebuild `VillageFooting`.

`VillagePatrol.cpp` streams the three rigs when the player first comes within 86 m of the route, which can leave a short delay on arrival. They stay resident for the level. The game skips off-camera poses, limits updates to 30 Hz beyond 8 m and 15 Hz beyond 16 m, and hides bodies at 38 m. Walking pauses outside the 86 m area. Only nearby encounters need sight checks, at most once every 160 ms per villager.

Run `.\Play.cmd villagecheck 1080p wyndtest` for the 20-minute group simulation, player encounters and a separate walk up and down the full route with each rig. The closest two villagers stayed 27.17 m apart in this simulation. The closest measured steps were 9.24 m inside town from the end of Market Bridge and 45.06 m from the High Wynd travel point. The test samples the soles at 60 Hz and recorded no measurable planted slip, with up to 5.03 mm of penetration during movement.

Watch the [daylight walkthrough of the three residential blocks](design/characters/ValeVillagers-Houses.mp4). Use `wyndfilm` in place of `wyndtest` to record the route, `wynd` for daylight stills or `wyndbench` for the repeated approach with one villager visible and hidden.

The December 17 stair benchmark used Unreal 5.9 offscreen on an RTX 4060, before the lower end of the route moved to the first houses. Both conditions keep the three rigs resident and repeat the same approach to Iain. In the hidden condition the game skips posing and drawing him. Each result covers 600 frames after warmup. At 1080p the three packages streamed in 1.18 s with 0.91 ms of final setup.

| Output | Average FPS hidden | Average FPS visible | Median frame time hidden / visible | 95th percentile hidden / visible |
| --- | ---: | ---: | ---: | ---: |
| 1920 × 1080 | 63.59 | 62.69 | 15.71 / 15.97 ms | 20.00 / 19.02 ms |
| 2560 × 1440 | 56.74 | 56.06 | 17.63 / 17.83 ms | 18.28 / 18.57 ms |

#### Offline rig comparison

The original three-person bridge sequence is reserved for the offline animation comparison. Interactive play uses the houses route.

`VillageFooting` samples the visible Market Bridge paving every 2 cm. The preview checks five points along each boot and adjusts the pelvis and knees as weight passes from one foot to the other. It keeps the leg lengths and boot angles from the clip, allows 1 mm for sole compression and leaves player collision unchanged. This adjustment applies only to the bridge preview. Rebuild the surface with `VILLAGE_STAGE=floor` if the bridge mesh changes.

Run `.\Play.cmd villagecheck 1080p` for stills, then append `night`, `film` or `bench` for the matching night shots, 450-frame sequence or uncapped warm comparison. The benchmark repeats the same camera path with all three visible and hidden, discarding startup and the first 30 frames of each block. It measures ongoing frame cost with the assets resident. Initial load is logged separately under `VILLAGE_WALK`.

The December 17 bridge test used Unreal 5.9 in offscreen game mode on an RTX 4060. Each test measured 600 frames per condition. Loading the three villagers and the paving data took 517–528 ms at startup in the two benchmark runs. The preview keeps the full mesh until about 5.7 metres to preserve the hair and beard during a close pass. These results cover this bridge shot with three characters. Small differences can vary between runs.

| Output | Average FPS hidden | Average FPS visible | Median frame time hidden / visible | 95th percentile hidden / visible |
| --- | ---: | ---: | ---: | ---: |
| 1920 × 1080 | 94.66 | 93.56 | 10.53 / 10.65 ms | 11.19 / 11.30 ms |
| 2560 × 1440 | 82.05 | 82.24 | 11.88 / 12.06 ms | 14.23 / 13.12 ms |

The 450-frame day and night runs both reported a maximum estimated gap of 0.00 mm and a maximum depth of 1.62 mm at the planted soles. `VILLAGE_CONTACT` checks the boot probes when the source clip places a sole within 1 mm of level ground. It does not test every point on the boot or the moving skirt.

To rebuild, extract the six Python text blocks from the motion library to `Tools/Figures` alongside `WalkTakes.npz`. Run `blender -b docs/design/characters/ValeVillagers.blend -P Tools/Figures/VillageSkin.py` from the project root. Run `Tools/Figures/VillageImport.py` with the Unreal Python commandlet, then repeat in a new process with `VILLAGE_STAGE=verify` to read back the compressed bone tracks. The static Workshop copies supply the source points for the skeletal importer.

### Greywater Bay horse study

[ValeHorse.blend](design/characters/ValeHorse.blend) adds a separate high-resolution horse asset. Append the Greywater Bay collection to work at the origin. The Studio collection holds the [full-body camera](design/characters/ValeHorse.png) and [portrait camera](design/characters/ValeHorse-Head.png). Use rendered shading to see the Bay vertex colors. Paint that attribute on Horse | Body to change the coat and markings. The mane, forelock, tail, fetlock hair, face fittings and hoof layers are separate meshes. The original lineup remains in ValeBases.blend.

[ValeHorse.py](../Tools/Figures/ValeHorse.py) reuses the 21-bone horse definition in ValeBases.py. Run from the project root with Blender 5.3 using `blender -b --factory-startup --python-exit-code 1 -P Tools/Figures/ValeHorse.py`. Add `-- --draft` for smaller review renders. Geometry and procedural finishes are generated locally. The dense sculpt and swept hair are for authoring. Retopologize, transfer weights, bake coat detail and check the gait before runtime use.

### Greywater Bay V3 | Winter coat

Open [ValeHorse-v3.blend](design/characters/ValeHorse-v3.blend) in Blender 5.3. Use Cycles Rendered shading for the strand colors and sheen. The Studio collection has cameras for the [whole horse](design/characters/ValeHorse-v3.png), [portrait](design/characters/ValeHorse-v3-Head.png), [eye](design/characters/ValeHorse-v3-Eye.png), [muzzle](design/characters/ValeHorse-v3-Muzzle.png) and opposite side. The saved file opens in solid shading to keep navigation light.

Append the collection named **Greywater Bay | Winter coat** without instancing to edit a copy. Choose an individual Curves object in the Outliner and use Sculpt Mode to comb it. The face, torso, legs and mane follow the skinned body through its original UV map. Preserve UVMap and the rest position attribute when changing the sculpt. The tail, forelock, eyelashes, whiskers and longer foot hairs follow bones on the existing rig. Bay stores the skin color. Each curve's Fibre attribute stores its own tint, so repainting the skin alone will leave the hairs unchanged.

[GreywaterGroom.py](../Tools/Figures/GreywaterGroom.py) starts from the local V2 Blender study and creates the additional sculpt detail, eyes and hair without external assets. Rebuild from the project root with Blender 5.3.

```powershell
& $blender -b --factory-startup --python-exit-code 1 -P Tools/Figures/GreywaterGroom.py -- --render --lips --gpu
```

Omit `--gpu` to use the CPU. Add `--draft` for a lower-density study under Saved. The dense curves are for authoring and close inspection. Prepare a separate retopologized mesh, baked coat maps and lower-cost hair for Unreal. The rig has been checked in test poses. The groom has no dynamic simulation or gait validation.

### Greywater Bay V4 | Riding horse

[ValeHorse-v4.blend](design/characters/ValeHorse-v4.blend) contains the **Greywater Bay | Riding horse** collection. The [comparison](design/characters/ValeHorse-v4-Compare.png) shows the V3 and V4 sculpts from left to right, at matching scale without hair. Review the [finished horse](design/characters/ValeHorse-v4.png), [profile](design/characters/ValeHorse-v4-Side.png), [opposite three-quarter view](design/characters/ValeHorse-v4-Front.png), [head](design/characters/ValeHorse-v4-Head.png), [eye](design/characters/ValeHorse-v4-Eye.png) and [muzzle](design/characters/ValeHorse-v4-Muzzle.png) in Cycles.

[GreywaterBuild.py](../Tools/Figures/GreywaterBuild.py) fits the V3 geometry, strands and joint locations to revised landmarks. The head turns slightly left and the far legs stand closer together along the road. The 21 bone names and hierarchy remain the same. The rest transforms have changed. Use the V4 skeleton for posing. The Volume group controls the Muscle transitions smoothing modifier and carries no skin weights. Keep that modifier ahead of Pose. All four soles are at ground level in the saved pose.

The external proportion references were the [Mint horse collection](https://mint.gg/free-3d-models/collection/horses/realistic), particularly the [Dapple Gray](https://mint.gg/free-3d-models/dapple-gray-horse) and [Black Stallion](https://mint.gg/free-3d-models/black-stallion-horse), offered under [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/). The downloaded meshes were compared in clay renders. The V4 file uses the project's own geometry and groom. No reference mesh is needed to rebuild.

```powershell
& $blender -b --factory-startup --python-exit-code 1 -P Tools/Figures/GreywaterBuild.py -- --gpu --render --eye --muzzle --compare
```

Use `--draft` to save lower-resolution reviews and the working file in Saved. Omit `--gpu` for CPU rendering. Keep V3 in place as the source. V4 is a separate Blender master and still needs runtime optimization and gait checks before use in the game.

### Greywater Bay V5 | Roadworn horse

[ValeHorse-v5.blend](design/characters/ValeHorse-v5.blend) contains the **Greywater Bay | Roadworn** collection. The revised skull, lids, nostrils and lip line share the V4 body mesh, UVs and 21-bone rig. The head dips at the poll and the forelock falls across the blaze. Inspect the [portrait](design/characters/ValeHorse-v5-Head.png), [front angle](design/characters/ValeHorse-v5-Gate.png), [eye](design/characters/ValeHorse-v5-Eye.png) and [muzzle](design/characters/ValeHorse-v5-Muzzle.png) in Cycles.

The [full horse](design/characters/ValeHorse-v5.png), [profile](design/characters/ValeHorse-v5-Side.png), [off side](design/characters/ValeHorse-v5-Front.png) and [muddy feet](design/characters/ValeHorse-v5-Road.png) show the wear pattern. Colour on the hide and individual hairs carries the dirt stains. The hoof shader adds wet soil. Hide **Road | Splashed clay** and **Road | Caught meadow grass** to remove the raised debris separately. Both meshes use the existing rig.

[GreywaterWear.py](../Tools/Figures/GreywaterWear.py) builds from the local V4 file in Blender 5.3. It uses the existing groom and generates the wear and debris with fixed seeds. No additional third-party assets are required. Run from the project root.

```powershell
& $blender -b --factory-startup --python-exit-code 1 -P Tools/Figures/GreywaterWear.py -- --gpu --render --eye --muzzle --road
```

Add `--clean` to build a separate `ValeHorse-v5-Clean.blend` with the revised head and no road dirt or debris. Add `--draft` for previews in Saved. The Blender master retains 1,053,756 strands. The pose checks cover the neck, head, front leg and tail. Unreal still needs a lighter mesh, baked coat and gait tests.

### Greywater Bay V6 | Resting muzzle

[ValeHorse-v6.blend](design/characters/ValeHorse-v6.blend) contains the **Greywater Bay | Roadworn V6** collection. The [comparison](design/characters/ValeHorse-v6-Compare.png) shows V5 on the left and V6 on the right at the same scale. Check the [nostril folds from the front](design/characters/ValeHorse-v6-Nose.png), [lips in profile](design/characters/ValeHorse-v6-Lips.png) and [whisker pads](design/characters/ValeHorse-v6-Muzzle.png). The [portrait](design/characters/ValeHorse-v6-Head.png), [front angle](design/characters/ValeHorse-v6-Gate.png) and [full horse](design/characters/ValeHorse-v6.png) show the fit with the rest of V5.

The sculpt follows three photographs. [Mike Erskine’s Unsplash close-up](https://unsplash.com/photos/close-up-of-a-brown-horses-muzzle-with-green-background-znsz9BEfT9o) under the [Unsplash License](https://unsplash.com/license) informed the lower lip and chin. [PickPik’s public-domain close-up](https://www.pickpik.com/horse-snout-nostril-mouth-close-up-one-animal-93237) guided the mouth creases and whiskers. The [front view on Wag!](https://images.wagwalkingweb.com/media/articles/horse/epistaxis-/epistaxis-.jpg) guided the nostril spacing and inner folds. All three were visual references only. No photographs or third-party textures are distributed with the model.

[GreywaterMuzzle.py](../Tools/Figures/GreywaterMuzzle.py) takes the road-worn V5 and recovers the smooth working surface from the original `ValeHorse.blend`. It preserves the V5 mesh topology and UVs, refits the whiskers and adds **Coat | Muzzle velvet**. Both sources are needed for rebuilding. The saved V6 file is self-contained.

```powershell
& $blender -b --factory-startup --python-exit-code 1 -P Tools/Figures/GreywaterMuzzle.py -- --render --compare
```

Run in Blender 5.3 from the project root. Add `--draft` for previews in Saved or `--gpu` for OptiX. The closed lips are a resting sculpt. V6 keeps the original 21 bones and has no separate jaw or lip controls.

### Greywater Bay V7 | Gaits

[Watch the gaits](design/characters/ValeHorse-v7-Gaits.mp4) or open [ValeHorse-v7.blend](design/characters/ValeHorse-v7.blend) and press **Space** to play the walk. The file opens in Pose Mode. Pick an action on **Horse | Rig** in the Action Editor below the viewport. Each gait has an **In place** loop and a **Travel** action that advances the root along −X. Set the end frame for the chosen loop as listed below. The key just after the last frame closes the stride. Leave it out of repeated playback.

| Gait | Loop at 30 fps | Stride | Speed | Hoof contacts in order |
| --- | --- | --- | --- | --- |
| Walk | 1–32 | 1.60 m | 1.50 m/s | Left hind, left fore, right hind, right fore |
| Trot | 1–22 | 2.08 m | 2.84 m/s | Left hind with right fore, right hind with left fore |
| Canter L | 1–20 | 2.64 m | 3.96 m/s | Right hind, left hind with right fore, left fore |
| Canter R | 1–20 | 2.64 m | 3.96 m/s | Left hind, right hind with left fore, right fore |

The 33-bone rig has 21 visible controls. The horse's left side is teal (−Y) and the right side is orange (+Y). The leg suffixes now follow those anatomical sides. Move the hoof outlines with **G** and roll them about the toes with **R**. Rings at the fetlocks adjust the cannon angles and small diamonds adjust the pasterns. Two-bone IK solves the elbows and stifles. Keep manual edits within the reach of each limb. Move **Switch** to bend the lower tail. The text block **Greywater Bay | Start here** contains the controls and stride ranges.

The V6 resting file stays separate. The viewport uses a ribbon mane and skips the fine coat and smoothing passes for playback. Camera 11 and Cycles show the complete groom. The reel uses in-place actions and moves the ground marks at the corresponding travel speed. This is a Blender authoring rig. Runtime use will need a lighter skin, baked grooming and baked animation tracks.

The timing references were the [study of head, withers and pelvis movement at walk and trot](https://pmc.ncbi.nlm.nih.gov/articles/PMC9657284/), [fetlock kinematics](https://pubmed.ncbi.nlm.nih.gov/17546207/) and [comparison of leading and trailing limbs at canter](https://pmc.ncbi.nlm.nih.gov/articles/PMC10252091/). The animation curves are original and tuned to this horse. No outside animation data is embedded.

[GreywaterStride.py](../Tools/Figures/GreywaterStride.py) defines the foot paths and body motion. [GreywaterGait.py](../Tools/Figures/GreywaterGait.py) builds the rig and actions from V6. [GreywaterFooting.py](../Tools/Figures/GreywaterFooting.py) reopens V7 and checks contact, hoof separation, rig reach and loop continuity over two strides at 120 samples per second. [GreywaterReel.py](../Tools/Figures/GreywaterReel.py) renders one stride per gait into Saved and assembles the 30 fps video. Run from the project root in Blender 5.3.

```powershell
& $blender -b --factory-startup --python-exit-code 1 -P Tools/Figures/GreywaterGait.py
& $blender -b --factory-startup --python-exit-code 1 -P Tools/Figures/GreywaterFooting.py
& $blender -b --factory-startup --python-exit-code 1 -P Tools/Figures/GreywaterReel.py
```

### Greywater Bay V9 | Game horse

[Compare the old and new strides](design/characters/ValeHorse-Stride.mp4) at full and half speed or [watch the Unreal film on Market Bridge](design/characters/ValeHorse-Bridge.mp4). Inspect the [head and mane](design/characters/ValeHorse-Head.png) and [shoulder at full reach](design/characters/ValeHorse-Walk.png), or compare the same pose by [day](design/characters/ValeHorse-Day.png) and [night](design/characters/ValeHorse-Night.png).

Use [ValeHorse-v9.blend](design/characters/ValeHorse-v9.blend) to edit the horse. Press **Space** for the walk. The V7 controls and stride table still apply. **Idle** runs from frame 1 through 120 with a small weight shift and breathing. The muzzle, worn coat and markings come from V6. The [V8 rig](design/characters/ValeHorse-v8.blend) and its [studio reel](design/characters/ValeHorse-v8-Gaits.mp4) preserve the earlier chest and shoulder pass.

V9 corrects the pitch of the trunk about the hip and lets the shoulder blade slide independently of its lift. The heel rises over the planted toe, the knee folds, then the leg reaches out before landing. The walk targets peak knee flexion at 76% of the stride, following [measurements of walking horses](https://beva.onlinelibrary.wiley.com/doi/abs/10.2746/042516400777032237). The faster swings use [carpal movement at trot](https://beva.onlinelibrary.wiley.com/doi/10.2746/0425164044848037) and [differences between the canter leads](https://beva.onlinelibrary.wiley.com/doi/abs/10.1111/evj.12160) as references. The curves are original. This pass adds no outside assets or motion clips.

[GreywaterFlow.py](../Tools/Figures/GreywaterFlow.py) samples the motion of the head, neck, trunk and tail. Damped springs produce a staggered response along the crest. Each loop starts in steady motion. In the studio file, edit **Forelock**, **ManeHigh**, **ManeLow** and **TailTip** under the rig's custom properties. These offsets affect the studio groom and viewport. The game exporter recalculates follow-through from the body animation for seven tip bones. The roots stay attached and shorter locks move less. No cloth simulation runs in the game.

You start beside the bay on Market Bridge. The turquoise horseshoe on **M** shows its current location and distance, and **H** toggles the minimap. Leave the horse untaken and it wanders near the crossing. A nearby player in sight can draw it closer within that area.

Look at the horse and press **E** to mount. Hold **W** to walk or **Shift + W** to sprint. **A / D** and **Left / Right** steer. **S** backs up. Mouse look stays independent. Press **Space** for a standing or running jump. Press **E** on clear ground to dismount. The game checks both flanks for a safe landing. After a short pause, the horse wanders within 6.5 m of this new spot. Fast travel leaves it at the departure point.

Pick up a weapon at the High Wynd armory before riding. The rider keeps the selected item, magazine and reload progress. Aim with the mouse while steering with **A** and **D**. Left click fires a single pistol shot. Hold it for automatic fire with the rifle or SMG. **R** reloads, **Q** stows or draws and **1 / 2 / 3** select a primary, pistol or knife.

The horse can step over a 68 cm broken tread and accept a short slope up to 54 degrees. The forward clearance check follows the uphill grade and permits steering away from a wall. Dismounting and fast travel restore the previous on-foot limits.

[BayHooves.wav](design/characters/BayHooves.wav) contains six takes each for setts, bridge decks, gravel, grass, shallow water and timber. [BayHooves.py](../Tools/BayHooves.py) trims individual strikes from [Clatter of horseshoes on the pavement](https://commons.wikimedia.org/wiki/File:WWS_Clatterofhorseshoesonthepavement.ogg) by Work With Sounds / Museum of Municipal Engineering, licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The script converts the recording to mono, changes pitch and filtering, layers resonances and surface noise, and writes 24 kHz PCM for the game. Run it in Blender from the project root to rebuild the bank. The walker loads it once and mixes up to four hoof contacts at a time.

[Riding.cpp](../Source/BlackthornProject/Riding.cpp) moves the horse and rider with the player's capsule. Walk, trot and both canter leads share one stride clock. Steering into a right turn as the horse enters canter selects the right lead. The diagonal pair separates into two beats at a gallop. Each planted hoof completes its contact distance before the next swing adapts to a change of gait.

The horse extends its neck as it accelerates and gathers when slowing down. The rider follows a point on the back with a small filtered movement in all three axes. The camera keeps the horizon level. Jump timing follows vertical speed, with separate foreleg tuck, hind leg follow-through and landing compression. Steering reaches 49 degrees per second at a full gallop. A delayed movement of the grip follows the stride and settles in flight. Both wrists follow the weapon without disturbing the camera or the shot direction.

[WyndHorse.cpp](../Source/BlackthornProject/WyndHorse.cpp) checks for footing, headroom and clearance before each short walk. The horse ambles at 0.54–0.78 m/s, slows on tight bends and approaches at up to 0.98 m/s. On bridges it favors a shoulder so the middle stays open. Beyond 104 m the simulation continues at four updates per second without the mesh, collision or hair. The game starts loading them again at 82 m.

[WyndHooves.cpp](../Source/BlackthornProject/WyndHooves.cpp) samples the rig’s heel roll and toe lift. Before lifting a heel, it finds room for the whole hoof on the next stone. The planted toe holds its world position and heading as the leg bends above it. A turning hoof changes direction in the air. When stopping, the bay finishes any step under way and gathers trailing feet before standing still.

Run `.\Play.cmd horse` for the separate idle preview on Market Bridge. Press **G** to send a gust along the crest, or walk past the mane and tail to disturb the hair. The [wind test](design/characters/ValeHorse-Wind.mp4) holds the horse still through a gust, recovery and return to ambient wind.

[BayManeComponent.cpp](../Source/BlackthornProject/BayManeComponent.cpp) samples the forelock, three points along the crest and the tail after animation. Each spring responds to the passing walker, wind, velocity and changes in direction. [BayWind.hlsl](../Tools/BayWind.hlsl) bends the free ends of material slot 1, leaving the roots, lashes, whiskers and coat attached. While riding, the measured speed and gait drive a wave from the poll to the withers. Longer tips lift out of the underlying layer. The material uses current and previous offsets for motion vectors. For another horse, call `UBayManeComponent::Attach(Mesh)` once after assigning the skeletal mesh and its materials. The **G** shortcut belongs to the walk-up preview. Without the component the material shows a light breeze in the asset viewer.

In the game Blender file, select the **ValeHorse** armature and open **Object Properties → Custom Properties**. **Breeze** sets the strength during playback. Drag **Gust** from 0 to 1 and back to sweep the hair even on a paused frame. These Blender preview controls drive shape keys independently of the nine actions. Unreal calculates the live response from the moving mesh.

[ValeHorse-Game.blend](design/characters/ValeHorse-Game.blend) opens on the walk in Material Preview. Its 36 bones drive up to four weights per vertex. [GreywaterCoat.py](../Tools/Figures/GreywaterCoat.py) lays out the UVs on the reduced body, reprojects 1,042,990 short hairs and paints a shorter neighbouring stroke beside each one. It transfers the sculpt's pigment, folds and clay splashes. It saves the matching vertices, triangles and UVs in `Saved/Dev/Workshop/ValeHorse.uv.npz` so the exporter can reject a mismatched bake.

Both Blender and Unreal use three textures. The 8192 × 8192 **T_BayCoat** stores coat colour with roughness in alpha. Unreal uses BC7 with sharpened mip levels for the [short hairs on the neck and chest](design/characters/ValeHorse-Coat.png). Filtering the height field before baking the 4096 × 4096 tangent-space normal **T_BayNap** reduces sparkle in motion. Unreal streams both body maps and blends toward the vertex markings in the distance. The short coat has no individual hair geometry. Loose grass stays in the studio version.

The 2048 × 2048 **T_BayHair** atlas holds seven patterns and a solid strip for the 86 whiskers, 100 lashes and 158 ear hairs. Red carries pigment, green gives the slope across a fibre, blue shows individual hairs and alpha holds their combined silhouette at a distance. The [masked material](../Tools/M_BayHair.hlsl) reads the texture once. It blends the two silhouettes as the hairs get smaller than a pixel. The masked cutoff and the alpha coverage setting both use 0.38. Cycles uses the fine silhouette. Unreal keeps the BC7 hair texture resident while the asset is loaded, so the first view has the full cutouts. The complete mip chain takes about 5.33 MiB, shared between instances.

The mane, forelock and tail share 589 curved cards. Along the crest, 102 overlapping strips cover the roots and 57 lighter strips sweep back from the poll. The side layers use 147 inner and 49 outer strips. A joined root mask keeps skin from showing between the locks in the saddle view. The earlier [arm's-length study](design/characters/ValeHorse-Mane.png) and [wind comparison](design/characters/ValeHorse-Hair.mp4) show the previous groom.

In Unreal, use **/Game/Figures/ValeHorse_Body** with **ValeHorse_Skeleton**. Choose **Use Animation Asset** on a skeletal mesh component and loop **ValeHorse_Idle**. Use **ValeHorse_Walk**, **ValeHorse_Trot**, **ValeHorse_CanterL** or **ValeHorse_CanterR** for movement driven by the actor. Match the speed to the table above to keep the hooves planted. The four **Travel** variants have root motion enabled. Forward is −X in Blender and +X in Unreal. Apply the travel distance only once.

| Skeletal mesh | Triangles | Render vertices | Material sections |
| --- | ---: | ---: | ---: |
| LOD 0 | 49,058 | 38,629 | 2 |
| LOD 1 | 12,263 | 12,994 | 2 |
| LOD 2 | 6,131 | 7,349 | 2 |

[GreywaterGame.py](../Tools/Figures/GreywaterGame.py) packs the maps into the game Blender file, bakes the IK poses and writes the BTK3 mesh, point colours, BTR1 skin and native tracks under `Saved/Dev/Workshop`. [ImportHorse.py](../Tools/Figures/ImportHorse.py) builds the two materials, three texture packages in **/Game/Surfaces**, skeletal mesh, skeleton, nine sequences and street actor step bank. [M_Bay](../Tools/M_Bay.hlsl) shades the hide, eyes and hooves. The static mesh in **/Game/Workshop** is the import source.

The rig and baked gaits use four samples per Blender frame to preserve toe contact during the roll off the ground. The exporter reopens the game file and measures planted toe drift at 240 samples per second over two strides. Maximum drift measured 0.28 mm at walk, 1.42 mm at trot and 1.36 mm on both canter leads. The native Unreal gaits use 120 samples per second. Idle and the separate BTR1 bank keep their original 30 Hz timing.

After importing, rerun the Unreal commandlet with `$env:BAY_STAGE = 'verify'` to sample all seven compressed hair tracks in each sequence. Clear the variable before rebuilding. The maximum local position error across the nine saved clips was 0.10 mm.

To rebuild only the wind material, set `$env:BAY_STAGE = 'wind'` before the import command and clear it afterwards. This uses the existing hair atlas. The wind review records 522 frames across the portrait, profile and arm’s-length views. It checks motion and settling in still air after translation and turning. The walk-up review exercises the **G** key.

After a full bake, run `GreywaterCoat.py` with `-- --hair-only` to regenerate the hair atlas. Run `GreywaterGame.py` to pack it and export the skin. For texture and hair material changes alone, use `$env:BAY_STAGE = 'hair'`. For the full mane and coat pass, use `$env:BAY_STAGE = 'groom'`. This rebuilds both materials, the hair atlas, the mesh and the reduced details, reusing the coat maps and animations. Clear the variable after the import.

Save the previous 900p wind PNGs in a separate directory before capturing again. Pass `-- --compare-hair <previous-directory>` to `GreywaterReel.py` after the new wind review. To reproduce the arm's-length still at full resolution, run `.\Play.cmd horsecheck 1440p` after encoding the bridge film and copy `BayMane.png` from the day capture directory.

Run from the project root with Blender 5.3 and the [built Blackthorn editor](architecture.md). The bridge film uses 464 frames captured at 30 fps. The review checks the travel distance of each root-motion sequence and displays both reduced meshes in the same pose after the last film frame. For an optional comparison, preserve the previous 900p frame directory before filming and run `GreywaterReel.py` with `-- --compare <previous-directory>` after the new capture.

```powershell
& $blender -b --factory-startup --python-exit-code 1 -P Tools/Figures/GreywaterGait.py -- --v9
& $blender -b --factory-startup --python-exit-code 1 -P Tools/Figures/GreywaterFooting.py -- --v9
& $blender -b --factory-startup --python-exit-code 1 -P Tools/Figures/GreywaterCoat.py
& $blender -b --factory-startup --python-exit-code 1 -P Tools/Figures/GreywaterGame.py
$editor = "$env:ProgramFiles\Epic Games\UE_5.9\Engine\Binaries\Win64\UnrealEditor-Cmd.exe"
& $editor "$PWD\BlackthornProject.uproject" -run=pythonscript -EnablePlugins=PythonScriptPlugin -nullrhi -unattended "-script=$PWD\Tools\Figures\ImportHorse.py"
.\Play.cmd horsecheck 900p film
& $blender -b --factory-startup --python-exit-code 1 -P Tools/Figures/GreywaterReel.py -- --bridge
.\Play.cmd horsecheck 900p night
.\Play.cmd horsecheck 1080p visit
.\Play.cmd horsecheck 900p wynd
.\Play.cmd horsecheck 900p wynd night
.\Play.cmd horsecheck 900p wind
& $blender -b --factory-startup --python-exit-code 1 -P Tools/Figures/GreywaterShimmer.py
& $blender -b --factory-startup --python-exit-code 1 -P Tools/Figures/GreywaterReel.py -- --wind
Copy-Item Saved/Dev/Valehorsecheck/Saved/Screenshots/WindowsEditor/Bay030.png docs/design/characters/ValeHorse-Day.png
Copy-Item Saved/Dev/Valehorsecheck/Saved/Screenshots/WindowsEditor/Bay128.png docs/design/characters/ValeHorse-Walk.png
Copy-Item Saved/Dev/Valehorsecheck/Saved/Screenshots/WindowsEditor/BayHead.png docs/design/characters/ValeHorse-Head.png
Copy-Item Saved/Dev/Valehorsenight/Saved/Screenshots/WindowsEditor/Bay030.png docs/design/characters/ValeHorse-Night.png
```

#### Horse controls and movement checks

Run `.\Play.cmd horsecheck 900p ride` to test the riding keys, jump, camera movement, dismount, remount, map travel and return to walking. Add `night` for the same ride after dark or `film` for the first-person sequence. Look for `HORSE_REVIEW PASS ride` in the log. The camera span is measured relative to the collision capsule during the approach, excluding the jump.

Run `.\Play.cmd horsecheck 900p ride stride` for a longer gallop and jump on Market Bridge. Use `profile` in place of `stride` for a side view of the horse. Both tests use the same controls and check the right lead. The Wynd route checks the left lead. Look for `RIDE_CONTACT` in the log for the largest planted-toe displacement, leg correction and head speed relative to the body.

Run `.\Play.cmd horsecheck 900p ride arms` to fire the pistol at a walk, at speed and in midair, then reload, stow, draw and dismount. Substitute `rifle` or `compact` for either primary. Append `film` to save the 30 fps frames. Under the run’s `Saved` folder, `BouncedWavFiles/Saddle.wav` contains the game mix and `Hoofbeats.wav` plays three gallop strides per material in the order above.

Run `.\Play.cmd horsecheck 900p ride roads` to sprint each surveyed segment in both directions. The check stages each entrance separately, steers toward the opposite end and reports any stall with the survey index and world position. Segments that reach the mist stop just inside the return boundary. Use `.\Play.cmd roam` for boundary travel.

Run `.\Play.cmd horsecheck 900p bridge` for the Market Bridge spawn and map. Append `night` for the same route after dark, `film` for the first 26 seconds at 30 fps or `feet` for a low side view. The original `wynd` command also runs this check.

The [review](../Source/BlackthornProject/WyndHorseReview.cpp) checks the mount prompt, local wandering, hoof placement, map position and distance culling during a round trip to High Wynd. Look for `WYND_FEET` and `HORSE_REVIEW PASS bridge` in `Saved/Logs/Valehorsebridge.log`. Run `.\Play.cmd horsecheck 900p ride stay` to dismount on the sloping street and check that the horse walks nearby. Use `ride reins` to test both arrow keys at speed and measure the hand motion with a pistol equipped. Append `film` to capture that ride with audio.

#### Hair stability on Market Bridge

[GreywaterShimmer.py](../Tools/Figures/GreywaterShimmer.py) reads the original 1600 × 900 wind captures before video encoding. It counts pixels that briefly brighten or darken by more than 8 levels out of 255 relative to **both** adjacent frames. It tests the forelock, crest, neck and ends with a fixed camera and pose. The eye is a separate control. Pass `-- <previous-directory>` to score the earlier frames.

| Wind in the close-up | Previous | Revised | Fewer flashes |
| --- | ---: | ---: | ---: |
| Still air | 0.0355% | 0.0274% | 23% |
| Gust | 6.5100% | 4.5980% | 29% |
| Breeze | 1.6476% | 0.8377% | 49% |

Still air best isolates shimmer. The crest and forelock improved most in this test. A few fine ends can still sparkle against the sky. In still air, larger changes over 20 levels rose from 0.0022% to 0.0030% of all hair samples. During a gust or breeze, moving strands also trigger the test, so these figures measure brief brightness changes rather than perceived shimmer alone.

In the fixed-pose wind review the middle spring reached 11.5 cm and the tail spring reached 24.5 cm. Both returned to within 3 mm of rest after the gust and after separate movement and turn tests.

#### Horse performance on Market Bridge

Run `.\Play.cmd horsecheck 1080p bench empty` or `.\Play.cmd horsecheck 1440p bench empty` to compare the same camera path with and without the walking horse. Empty passes unregister the mesh and disable the wind component. The offscreen tests used an RTX 4060 with DX12.

The previous and revised columns use one walking horse with live hair. Each view and condition has 512 timed frames. The revised figures use the first run at each resolution with only one Unreal process. The empty bridge uses the same run.

| Camera | Previous | Revised | Empty bridge |
| --- | ---: | ---: | ---: |
| 1080p, full horse | 9.38 ms (106.7 FPS) | 9.61 ms (104.0 FPS) | 10.04 ms (99.6 FPS) |
| 1080p, close-up | 8.83 ms (113.2 FPS) | 8.93 ms (112.0 FPS) | 9.67 ms (103.4 FPS) |
| 1440p, full horse | 10.37 ms (96.5 FPS) | 10.39 ms (96.3 FPS) | 10.33 ms (96.8 FPS) |
| 1440p, close-up | 9.98 ms (100.2 FPS) | 9.99 ms (100.1 FPS) | 10.17 ms (98.4 FPS) |

At 1080p the 95th percentile rose from 10.40 to 10.74 ms in full view and fell from 10.53 to 9.68 ms up close. The first full-view passes had spikes of 45.3 ms with the horse and 38.1 ms without it. A second isolated run averaged 107.1 FPS in full view and 112.5 FPS up close. The full-view maximum frame time fell to 10.9 ms with the horse and 18.8 ms without it.

At 1440p the 95th percentile went from 10.99 to 11.08 ms in full view and from 10.62 to 10.63 ms up close. Mean GPU time up close was 9.66 ms in both versions. World generation including asset loads took 2.50 and 2.09 s before the change, then 2.48 and 2.46 s at 1080p and 1440p respectively. Other world assets changed between runs. These comparisons apply to one horse on this route and hardware.

#### Earlier gait comparison without live wind

The V9 columns show the earlier repeat run at each resolution with 512 timed frames per view and condition. The V8 column uses the previous capture on the same machine.

| Camera and resolution | V8 walking | V9 empty bridge | V9 walking |
| --- | ---: | ---: | ---: |
| 1080p, full horse | 9.26 ms (108.0 FPS) | 9.47 ms (105.6 FPS) | 9.24 ms (108.2 FPS) |
| 1080p, close-up | 8.93 ms (112.0 FPS) | 9.57 ms (104.5 FPS) | 8.78 ms (113.9 FPS) |
| 1440p, full horse | 10.40 ms (96.2 FPS) | 10.27 ms (97.4 FPS) | 10.33 ms (96.8 FPS) |
| 1440p, close-up | 10.04 ms (99.6 FPS) | 10.10 ms (99.0 FPS) | 9.97 ms (100.3 FPS) |

The first 1080p run slowed during the first three passes in the full view, averaging 14.21 ms empty and 13.10 ms with the horse across the run. The first 1440p run measured 10.13 ms empty and 10.20 ms with the horse. The repeat runs logged 2.03 s and 2.02 s for world generation including asset loads, compared with 2.18 s and 2.12 s in V8. The three Unreal texture packages grew from 29.8 MB to 74.1 MB on disk.

FPS is calculated from mean wall time per rendered frame in the offscreen Unreal 5.9 game with vertical sync disabled. The horse obscures part of the background, so the difference depends on the view. Assets stay loaded throughout the comparison. These measurements cover a single animated horse. They exclude cold loading, shader compilation and crowds.

Run `.\Play.cmd horsecheck 1080p visit` to check the walk-up start and `.\Play.cmd horsecheck 1080p bench` for frame timings. For a material comparison, pass a saved Unreal material object path as the fourth argument. The benchmark swaps the body material only and keeps the hair material in slot 1. Each pass discards 64 warm-up frames, including any image capture, then measures 128 frames. The 30 Hz animation clock fixes the pose sequence. The run saves `Saved/Dev/Valehorsebench/Saved/BayTiming.csv`.

#### Earlier coat test with the single-material mesh

| RTX 4060, Unreal 5.9, DX12 | Previous material | Baked coat |
| --- | ---: | ---: |
| 1080p, full horse | 9.29 ms | 9.21 ms |
| 1080p, close-up | 8.85 ms | 8.82 ms |
| 1440p, full horse | 10.34 ms | 10.29 ms |
| 1440p, close-up | 9.93 ms | 9.92 ms |

These averages cover three warmed runs at 1080p and one at 1440p on the earlier 44,872-triangle mesh. Both columns include one walking horse with solid hair ribbons.
