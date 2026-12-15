# Blackthorn Project review route

## Greywater Vale

Use the [concept art gallery](design/README.md) to compare each intended view with its in-game capture. The [interactive Gothic map](design/Greywater-Gothic.html) and [full-resolution map](design/Greywater-Gothic.png) show the planned routes and sightlines. Distances on the map are design estimates. The active road network, grades and pins live in [the survey](../Source/BlackthornProject/Survey.cpp).

Start on Market Bridge. Cross west, climb High Wynd under the enclosed gallery, then take the turns up to the castle ward. Crown Stair climbs 49 m beside the castle. At the summit continue north and take the right fork to The Ledge. Follow the loop back to the saddle, descend through the ward and cross High Arch. Explore St Orra's churchyard or the older eastern path through Fir Wood, then descend through Vesper Close and cross the low bridge to complete the circuit.

### Four views to review first

Run the [camera study](architecture.md#targeted-checks). Compare the same PNGs after each change. Press **M** and click a gold label to travel. Use **H** to hide the minimap when checking a view by hand and **N** to switch the light.

For the [overcast study of High Wynd](views/HighWyndOvercast.png), check the keep’s silhouette through the roof gap. Follow the reflection down the worn street and look for the drier strip under the gallery. Change the weather in Settings. Check the cloth at its pegs, rain on the paving and rings in the wheel ruts as you cross them. The corresponding overcast views are `WyndHaar`, `MarketHaar`, `CrownHaar` and `LedgeHaar`.

| Map destination | Capture names | Check at walking height |
| --- | --- | --- |
| Market Bridge | [`Market`](views/ValeMarket.jpg), [`Moon`](views/ValeMoon.jpg) | Look upstream. Check the mill wheel on the left, the river channel below the pointed arch and separation between the forked keep and three cathedral spires. |
| High Wynd | [`Wynd`](views/ValeWynd.jpg), `Tenement`, `Door`, [`Gallery`](views/ValeGallery.jpg) | Look above the enclosed passage for the keep. Turn toward the inn and inspect the ironwork, timber grain, shutters and stone at arm's length. |
| Crown | `Stair`, [`Crown`](views/ValeCrown.jpg), [`Descent`](views/ValeDescent.jpg) | Walk down beside the four turrets. Inspect coping, foot clearance, skyline, mist and the lamps below. |
| The Ledge | [`Ledge`](views/ValeLedge.jpg), `Spire`, `Gorge` | Approach from the Crown. Check the rock opening, the depth of the drop and light passing through the spires. |

### From the paintings to the walk

[Watch the four locations in motion](views/GreywaterWalk.mp4). The clip uses normal movement and scripted turns with the minimap hidden. The camera settles at each map pin before moving. The [gallery](design/README.md) also keeps the older camera positions for comparison.

- **The Ledge.** Check the reveal at the overhang, then walk to [the outer bend](views/ValeRim.jpg). The stone screen at the right edge should slide out of frame, leaving all three spires clear of the lower clouds. In the painting the mountains almost disappear. In the game their ridges remain visible above the mist.
- **Market Bridge.** Follow the [ferry steps](views/ValeFerrySteps.jpg) from the river to the eastern quay. Look back at the mill wheel. The game retains a wider channel and a more regular waterfront than the painting.
- **High Wynd.** Walk to the [draper's cart](views/ValeDraper.jpg) and look up at the uneven bays. The roof gap and gallery frame the keep, though the near stone courses still repeat more regularly than in the painting.
- **Crown Stair.** Descend to [the third tower](views/ValeCliffStair.jpg). Check the view back to the river at night and the rail against the cliff at sunrise.

### From the harbour to the crofts

[Compare 24 matching views](design/Compare.html). The left side shows the preceding build. The two earlier lighting studies are available on the cameras they share. The [district map](design/Greywater-Gothic.html) links the main stops to the in-game cameras.

- Start on the [quay](design/Compare.html#Quay). Look for drying lofts and uneven rooflines. On [High Wynd](design/Compare.html#WyndShop) the shop windows sit behind the arch stones. Approach the wall at a shallow angle to check the depth of its joints.
- Climb [Crown Stair](design/Compare.html#Crown). Follow the stone lip of each tread and the slate courses around the turrets. From the ledge, look through the spires. Cross [High Arch](design/Compare.html#Arch) and watch the fine leadwork appear as you approach the [west door](design/Compare.html#Saint).
- Leave town through [Fir Wood](design/Compare.html#Forest). Check the needle tips in the wind and the broken trunks along the path. Continue through the [eastern fields](design/Compare.html#EastFields) to [South Ford](design/Compare.html#Shore). Look down for gravel under the surface and turn upstream to follow the wakes behind exposed rocks.
- From the [croft road](views/ValeCroftRuts.jpg), follow the two wet wheel tracks around the bend. The worn strips should break up through junctions. Look back towards the [chimneys](views/ValeFieldRun.jpg) for smoke drifting above the roofline.

The world loads 207,501 placements of 99 mesh types, up from 184,234 of 91. Both runs loaded every mesh. The 33 mesh packages, six materials and 15 additional texture maps increased the size of `Content` by 126.28 MiB. Assembly time after engine startup went from 1.646 to 1.675 seconds. The [benchmark](architecture.md#targeted-checks) compares one offscreen 2560 × 1440 run per build on the same RTX 4060. Each camera turns through 360° over 360 measured frames after 120 warm-up frames. Times are in milliseconds.

| Camera | Previous mean | Current mean | Current p95 | Current p99 | Average FPS |
| --- | ---: | ---: | ---: | ---: | ---: |
| High Wynd | 12.54 | 13.03 | 18.10 | 20.16 | 77 |
| Market Bridge | 12.36 | 12.69 | 22.63 | 28.21 | 79 |
| Crown | 11.03 | 11.60 | 14.93 | 15.84 | 86 |
| The Ledge | 9.39 | 9.65 | 13.34 | 17.02 | 104 |
| Fir Wood | 14.27 | 15.20 | 22.20 | 25.24 | 66 |

The five views averaged 11.92 ms before and 12.43 ms after. Fir Wood had the largest change. The 95th percentile exceeds 16.67 ms at Market Bridge, High Wynd and Fir Wood.

All 39 fixed views, eight map arrivals and 76 ground-level stops passed. The walker completed 294 segments in each direction, covering 12.42 km each way. The ford, both parapet jumps, churchyard wall, retreat and all four mist crossings passed. Check the [walk](views/GreywaterWalk.mp4) and [ford](views/SouthFord.mp4) for changes in motion. The repeated window spacing along the quay and the regular tree outlines beyond the north pass remain visible. Wet cart tracks can catch a broad band of glare when facing the sun.

### Under the bells

The following results describe the previous burgh and lighting pass.

Start at the [inn door](views/ValeDoor.jpg) and walk towards the [gallery](views/ValeWyndRise.jpg). Look at the repairs to the shutter boards and the black growth around window reveals. Cross the river after dark. The [opposite bank](views/ValeQuay.jpg) should have stretches of closed windows. From street level check the [hanging cloth at the castle gate](views/ValeGate.jpg) and the [red light in the cathedral porch](views/ValeSaint.jpg). Return by [the cliff](views/ValeRim.jpg) to inspect the ring crosses and openings between the spires.

The update keeps the street network, collision and 184,235 placements. Unreal loaded all 92 mesh types. The 39 camera checks, eight map clicks, 75 ground-level stops and 294 route segments in each direction passed. Automatic movement checks do not evaluate the art. The darkest stone in [Vesper Close](views/ValeClose.jpg) loses some surface detail.

One offscreen 1440p run on the same RTX 4060 measured the following frame times in milliseconds. The two automated route checks were still finishing during the first pan. The small changes between runs are within a few percent. The bridge still has occasional long frames.

| Camera | Prior mean | Current mean | Current p95 | Current p99 | Average FPS |
| --- | ---: | ---: | ---: | ---: | ---: |
| High Wynd | 12.96 | 12.71 | 17.61 | 19.02 | 79 |
| Market Bridge | 12.51 | 12.48 | 22.39 | 27.35 | 80 |
| Crown | 11.15 | 11.17 | 14.28 | 15.49 | 90 |
| The Ledge | 9.43 | 9.48 | 12.62 | 16.59 | 105 |
| Fir Wood | 14.42 | 14.43 | 21.21 | 25.11 | 69 |

### Previous lighting and environmental detail

The ten lighting test pairs were captured at 2560 × 1440. The [14-second walk](views/GreywaterWalk.mp4) now follows the same route in the current build. The film uses 420 game frames played at 30 FPS, with no retouching or recorded audio. Use the benchmark below to judge live performance.

- **High Wynd** — Compare the [sunrise](views/ValeWynd.jpg) and [moonlight](views/ValeTenement.jpg) views. Follow the [worn climb](views/ValeWyndRise.jpg), [shallow pools](views/ValeWyndRuts.jpg) and [draper's frontage](views/ValeWyndShop.jpg). Look back [down the flight](views/ValeWyndDown.jpg). The stone is darker where water gathers. Light from gaps in the roofline reflects across the wet surface.
- **Eastern quay** — Look over the parapet at the [timber hoist and skiff](views/ValeDerrick.jpg). Walk [along the water](views/ValeWharf.jpg) and [up from the ferry](views/ValeFerryClimb.jpg). Watch for reflected light on the broken current below the landings.
- **Fir Wood** — Compare the path at [sunrise](views/ValeForest.jpg) and [night](views/ValePines.jpg). Check the roots at the tree bases, bracken along the path and the shorter strips of grass on [South Croft](views/ValeSouthCroft.jpg). The [west ridge](views/ValeWestRidge.jpg) still has relatively bare ground.

The new build places 184,235 instances of 92 mesh types, up from 146,260 of 75 types. Seventeen new models and the revised art assets add 2.68 MiB to the source content. The count excludes review images, the video and generated caches. Thinning the first dense version removed 8,177 placements. World assembly took 1.666 seconds including asset loads, compared with 1.675 seconds before. Both runs loaded every mesh.

The [benchmark](architecture.md#targeted-checks) ran offscreen on the RTX 4060 using DirectX 12 at 2560 × 1440. Each camera warmed up for 120 frames and turned through 360° for 360 measured frames. Times are milliseconds per frame from one run per build. Lower is better. The same four pans averaged 12.55 ms before and 11.51 ms after. Fir Wood is new to the benchmark and excluded from both averages.

| Camera | Previous mean | Current mean | Average FPS before → after | 95th percentile before → after | 99th percentile before → after |
| --- | ---: | ---: | ---: | ---: | ---: |
| High Wynd at night | 12.40 | 12.96 | 81 → 77 | 17.36 → 18.05 | 17.95 → 19.54 |
| Market Bridge at sunrise | 14.18 | 12.51 | 71 → 80 | 23.35 → 22.21 | 23.82 → 28.32 |
| Crown at night | 12.91 | 11.15 | 77 → 90 | 15.44 → 14.51 | 15.98 → 15.58 |
| The Ledge at sunrise | 10.72 | 9.43 | 93 → 106 | 13.00 → 12.49 | 13.45 → 17.18 |
| Fir Wood at sunrise | — | 14.42 | 69 | 21.02 | 24.54 |

High Wynd, Market Bridge and Fir Wood still exceeded the 16.67 ms frame budget for 60 FPS during portions of the turn. The long frames on the bridge and The Ledge are the main regression to watch. Software Lumen on the previous scene added 1.27–1.55 ms to mean frame times across the four views. The selected version uses Virtual Shadow Maps, screen-space reflections and local lights.

A separate run with the finished scene and the old shadow method measured 12.85, 14.30, 12.82, 10.67 and 18.45 ms in the same camera order. Virtual Shadow Maps saved 4.03 ms per frame in Fir Wood and 1.79 ms at Market Bridge. They cost 0.11 ms at High Wynd. The bridge's 99th percentile rose from 24.01 to 28.32 ms in this comparison.

All 39 camera checks, eight map clicks, 75 ground-level stops and 294 route sections in each direction passed. Checks also covered jumps over both bridge rails and the churchyard wall, all four mist crossings, the ford splash, weather, day and night, and saved settings.

### Previous cliff walk results

The 1440p review passed 39 fixed views, all eight destination clicks and 67 ground-level checks. The walker cleared 294 sections in each direction, covering 12.42 km each way. Tests also covered both parapet jumps, the churchyard wall, retreat from the mist, all four boundary crossings, the ford splash, weather, lighting and settings.

The RTX 4060 assembled 146,260 instances of 75 mesh types in 1.68 seconds after engine startup with no missing meshes. The previous build took 1.67 seconds. The figures below come from one offscreen DirectX 12 run per build at 2560 × 1440. Each 360° pan includes 360 measured frames after warm-up. The camera follows the named destination, so some positions changed between builds.

| View | Earlier mean | Cliff walk mean | Cliff walk FPS | 95th percentile | 99th percentile |
| --- | ---: | ---: | ---: | ---: | ---: |
| The Ledge at sunrise | New route | 10.72 ms | 93 | 13.00 ms | 13.45 ms |
| High Wynd at night | 10.48 ms | 12.40 ms | 81 | 17.36 ms | 17.95 ms |
| Crown at night | 11.30 ms | 12.91 ms | 77 | 15.44 ms | 15.98 ms |
| Market Bridge at sunrise | 11.62 ms | 14.18 ms | 71 | 23.35 ms | 23.82 ms |

The bridge and High Wynd exceeded the 16.67 ms budget for 60 FPS during part of the turn. Use the [benchmark](architecture.md#targeted-checks) to check the cost of further changes. Inspect the bridge first when profiling reflections and overlapping fog.

### Continue around the region

- Select **High Arch**. Compare `Arch` and `ArchNight`. Check the approaches on both banks, then look back from [St Orra's west door](views/ValeSaint.jpg).
- Select **Fir Wood**. Compare `Forest` with a moving view along the forest edge. Look for abrupt changes in tree density and branch opacity.
- Select **Vesper Close**. Check `Close` and walk the descending lanes. Look for floating doorsteps, buried windows, repeated frontage details and vegetation crossing the pavement.
- **M** opens the map. Compare `Chart` with the actual plots and road junctions. Try a bridge deck and an unmarked river point. Only the deck should accept a landing.
- Check both weather transitions in **Esc**. Walk under the timber gallery in heavy rain, then leave cover and listen for the change in rain volume.

### Check the second pass

- Compare the ridge west of the keep in the [first build](views/FirstWestRidge.jpg) and [current build](views/ValeWestRidge.jpg). Both use the same ground coordinates and camera direction. The player stands at the new ground height. Check the shadows on the near hill, the gap between the tree lines and the distant peaks.
- Follow [North Pass](views/ValeNorthPass.jpg) to inspect the silhouette of the firs. Walk the [southern cart track](views/ValeSouthCroft.jpg) to check the edge of the pasture.
- Check the [western bridgehead](views/ValeWestMarket.jpg) and [Vesper Close](views/ValeClose.jpg). Pass the wheel mill on the [quay](views/ValeQuay.jpg) and compare it with the [earlier quay](views/FirstQuay.jpg).
- Select **South Ford** to reach the [western bank](views/ValeShore.jpg). Walk forward until the first footstep breaks the surface. Point down at your feet and jump. Compare with the [five-second test clip](views/SouthFord.mp4). It uses the in-game camera and controls and has no soundtrack.

### Review after changes

Use the [walk test](architecture.md#targeted-checks) on each route in both directions, then walk along the edges of the affected lanes at regular speed. Review low-angle reflections, stair movement and distant detail transitions while moving. Compare the same camera pans on the same machine before adding more geometry or lights. The measurements in Earlier studies belong to the original map.

### Castle ward and St Orra's

These pairs use the same horizontal position and viewing angle. The camera follows the new ground height. Use `.\Play.cmd audit 1440p` to repeat the 76 stops in the [review route](../Tools/ReviewRoute.txt).

| Approach | Earlier | Current |
| --- | --- | --- |
| Rear of the castle houses | [Overhanging floors](views/OldRampart.jpg) | [Grounded workshops](views/ValeRampart.jpg) and [the service lane](views/ValeService.jpg) |
| Upper ward | [Sloping pavement](views/OldWard.jpg) | [Retaining wall and stair](views/ValeWard.jpg) with [lamps on masonry piers](views/ValeStairStart.jpg) |
| St Orra's from High Arch | [Rock trench](views/OldChapel.jpg) | [Regraded bank](views/ValeChapel.jpg) and [processional stair](views/ValePilgrim.jpg) |

Check the [side door](views/ValeDoorway.jpg) for headroom and the [upper steps](views/ValeChancel.jpg) for gaps in the paving.

The [Market Bridge jump](views/BridgeJump.mp4) shows the lower parapet collision and splash. The measured jump reached 1.31 m. The same test cleared the High Arch parapet and a low churchyard wall. The [boundary crossing](views/Mist.mp4) shows the minimap fading with the landscape. All four edges returned the walker to a different road heading inland. A partial crossing followed by a retreat kept the walker on the original road.

### Measurements before the cliff walk

The earlier walking tests covered 278 legs and 12.04 km each way. The 39 standard view checks and eight map destinations passed at both 1280 by 720 and 2560 by 1440. The 1440p benchmark on the RTX 4060 assembled 143,405 instances of 71 mesh types in 1.67 seconds after engine startup, with no missing meshes.

| Offscreen camera pan | Mean frame time | 95th percentile | 99th percentile |
| --- | ---: | ---: | ---: |
| High Wynd at night | 10.48 ms | 15.44 ms | 16.84 ms |
| Market Bridge at sunrise | 11.62 ms | 17.98 ms | 18.79 ms |
| Crown at night | 11.30 ms | 14.30 ms | 14.75 ms |

Average frame times stayed within 0.31 ms of the previous run. The slowest part of the Market Bridge pan still exceeds the 16.67 ms budget for 60 FPS.

### Earlier map travel and jump checks

The input checks at 1280 × 720 and 2560 × 1440 clicked all eight destination labels and confirmed each arrival. The grounded jump rose 81.6 cm on Market Bridge. The walker cleared the water at South Ford and landed with one splash. The next trip to Market Bridge cleared the water effects.

The 1440p offscreen benchmark after the control changes measured 10.53 ms at High Wynd, 11.93 ms on Market Bridge and 11.24 ms at the Crown on average. The corresponding 95th percentiles were 15.52, 18.69 and 14.17 ms. Check Market Bridge against the 16.67 ms target for 60 FPS before adding more lighting cost.

### Second pass results

Both walking runs passed all 274 segments. The 39 camera checks passed along with map travel, jump, settings, weather and lighting. At the ford, the walker entered the stream, waded and landed with a splash. The bridge stayed dry.

At 2560 by 1440 on the same RTX 4060, the denser landscape and longer sightlines increased mean frame times by 1.87 to 3.47 ms compared with the first build. The second pass placed 144,061 instances across 70 shared mesh types with none missing. World assembly took 1.67 seconds after engine startup. The trade pass grouped supplies at doorways, on the quay and off the roadside. The map has 315 reserved plots.

| View | Mean frame time | 95th percentile | 99th percentile |
| --- | ---: | ---: | ---: |
| High Wynd at night | 10.45 ms | 15.45 ms | 16.09 ms |
| Market Bridge at sunrise | 11.77 ms | 18.49 ms | 19.06 ms |
| Crown at night | 11.23 ms | 14.23 ms | 14.94 ms |

This was one offscreen run of `.\Play.cmd bench 1440p` with DirectX 12. Each camera warmed up for 120 frames and turned through 360 degrees for 360 measured intervals. Market Bridge was the most expensive view. Its 95th percentile exceeded the 16.67 ms budget for a steady 60 FPS. The numbers exclude display presentation.

### First Greywater Vale build

The automated walker reached all 274 route segments in each direction, covering 11.98 km per pass. This checks the centres of the paths. Disconnected runs start separately. The 26 camera landings and checks for map travel, jumping, weather, lighting and saved settings passed. The world loaded all 60 shared mesh types and placed 69,582 instances.

The following numbers come from one offscreen run of `.\Play.cmd bench 1440p` with DirectX 12 on an RTX 4060. Each 360-degree turn used 120 warm-up frames and 360 timed intervals. The world took 1.27 seconds to assemble once the engine had started. Cold startup, shader preparation and display presentation are outside these measurements.

| View | Mean frame time | 95th percentile | 99th percentile |
| --- | ---: | ---: | ---: |
| High Wynd at night | 7.87 ms | 12.14 ms | 12.46 ms |
| Market Bridge at sunrise | 8.30 ms | 14.19 ms | 14.67 ms |
| Crown at night | 9.36 ms | 12.14 ms | 12.73 ms |

## Earlier studies

### High Wynd in 0.9.1

The unmarked house introduced an iron drawbolt, timber shutters and a single lamp. Detail studies cover the [doorway](views/YardDoor.jpg), [woodpile](views/YardWood.jpg), [wash stand](views/YardBench.jpg) and [supplies](views/YardStores.jpg).

Compare [the old inn](views/InnEntrance.png) with [the house at night](views/YardEntrance.jpg) and [at sunrise](views/YardDay.jpg) from the same position. These review shots use a wider lens than the default player view. The [return view](views/YardReturn.jpg) shows the approach to the [shuttered window](views/YardWindow.jpg).

### The Moon in 0.9

The earlier inn had [planters](views/InnGarden.jpg), [carved doors](views/InnDoor.jpg), a [hanging crescent](views/InnSign.jpg) below the [upper bay](views/InnBay.jpg) and a [delivery corner](views/InnStores.jpg) by the [leaded window](views/InnWindow.jpg).

Compare the [0.8 frontage](views/InnFront-v08.jpg) and [0.9 frontage](views/InnFront.jpg). The [roof inspection](views/InnRoof.jpg) used a raised camera over the opposite terrace.

### Inn table in 0.8

The supper table is available as a separate asset. Compare the [old table](views/Table-v07.png) with the [new table](views/Table.png) from the same low camera. The [player view](views/TablePlay.png) uses normal eye height and field of view. The [fruit detail](views/Orchard.png) uses a closer lens.

### High Wynd in 0.7

Compare the [0.6 night view](views/HighWyndNight-v06.png) with the [0.7 view](views/HighWyndNight.png). The lighting study covered contact shadows near chairs, lantern highlights and standing water between paving stones.

## Historical performance on High Wynd

The original street test used a 360-frame night pan after 120 warm-up frames at 2560 x 1440 on an RTX 4060. The table test panned at player height looking down at the place setting. Each row reports one offscreen run with warm caches, sound and VSync disabled.

| Build | Mean frame time | 95th percentile | 99th percentile | Map load | Engine initialization including map load |
| --- | ---: | ---: | ---: | ---: | ---: |
| 0.6 | 8.91 ms | 10.25 ms | 10.59 ms | 1.954 s | 10.24 s |
| 0.7 | 10.08 ms | 11.69 ms | 13.84 ms | 1.966 s | 10.25 s |
| 0.8 street | 9.96 ms | 11.41 ms | 11.80 ms | 1.928 s | 9.91 s |
| 0.8 table | 6.16 ms | 6.82 ms | 48.22 ms | 1.882 s | 9.73 s |
| 0.8 street repeat | 9.88 ms | 11.50 ms | 12.53 ms | 1.975 s | 10.21 s |
| 0.9 street | 10.35 ms | 11.70 ms | 12.50 ms | 1.898 s | 9.55 s |
| 0.8 inn | 6.71 ms | 7.93 ms | 8.12 ms | 2.099 s | 10.44 s |
| 0.9 inn | 7.07 ms | 8.17 ms | 8.46 ms | 1.949 s | 9.97 s |
| 0.9.1 street | 9.98 ms | 11.31 ms | 11.56 ms | 1.940 s | 10.24 s |
| 0.9.1 inn | 6.89 ms | 7.85 ms | 8.33 ms | 1.955 s | 10.04 s |

For the 0.9 comparison, we recorded fresh 0.8 results for both cameras before replacing the inn assets. The street pan took an extra 0.47 ms per frame on average. The pan facing the inn from across the lane took an extra 0.36 ms. The new exterior adds 4.75 MB to the Unreal assets on disk.

The table test showed occasional long frames. A repeat run measured 6.21 ms on average and 49.99 ms at the 99th percentile. The street pan did not show that spike. Unreal's CSV profiler traced the long frames to waits on the render thread. With the simulation running in real time and a 100 fps cap, the table pan measured 10.00 ms on average, 10.08 ms at the 95th percentile and 10.12 ms at the 99th. This last run changed both timing settings for the test only.

The street changes in 0.7 cost 1.17 ms per frame on average in this view and added about 1.2 MB on disk. The table in 0.8 adds another 3.75 MB. Its street result is within 0.12 ms of 0.7. Map load includes about 11 ms to build the street geometry. First launch can take longer while Unreal prepares shaders. Frame times elsewhere on the estate can vary.
