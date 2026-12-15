# Blackthorn Project review route

## Greywater Vale

Use the [concept art gallery](design/README.md) to compare each intended view with its in-game capture. The [interactive Gothic map](design/Greywater-Gothic.html) and [full-resolution map](design/Greywater-Gothic.png) show the planned routes and sightlines. Distances on the map are design estimates. The active road network, grades and pins live in [the survey](../Source/BlackthornProject/Survey.cpp).

Start on Market Bridge. Cross west, climb High Wynd under the enclosed gallery, then take the turns up to the castle ward. Crown Stair climbs 49 m beside the castle. At the summit continue north and take the right fork to The Ledge. Follow the loop back to the saddle, descend through the ward and cross High Arch. Explore St Orra's churchyard or the older eastern path through Fir Wood, then descend through Vesper Close and cross the low bridge to complete the circuit.

### Four views to review first

Run the [camera study](architecture.md#targeted-checks). Compare the same PNGs after each change. Press **M** and click a gold label to travel. Use **H** to hide the minimap when checking a view by hand and **N** to switch the light.

| Map destination | Capture names | Check at walking height |
| --- | --- | --- |
| Market Bridge | [`Market`](views/ValeMarket.jpg), [`Moon`](views/ValeMoon.jpg) | Look upstream. Check the mill wheel on the left, the river channel below the pointed arch and separation between the forked keep and three cathedral spires. |
| High Wynd | [`Wynd`](views/ValeWynd.jpg), `Tenement`, `Door`, [`Gallery`](views/ValeGallery.jpg) | Look above the enclosed passage for the keep. Turn toward the inn and inspect the ironwork, timber grain, shutters and stone at arm's length. |
| Crown | `Stair`, [`Crown`](views/ValeCrown.jpg), [`Descent`](views/ValeDescent.jpg) | Walk down beside the four turrets. Inspect coping, foot clearance, skyline, mist and the lamps below. |
| The Ledge | [`Ledge`](views/ValeLedge.jpg), `Spire`, `Gorge` | Approach from the Crown. Check the rock opening, the depth of the drop and light passing through the spires. |

### From the paintings to the walk

[Watch the four locations in motion](views/GreywaterWalk.mp4). The clip uses normal movement and scripted turns with the minimap hidden. The camera settles at each map pin before moving. The [gallery](design/README.md) includes the previous build for comparison.

- **The Ledge.** Check the reveal at the overhang, then walk to [the outer bend](views/ValeRim.jpg). The stone screen at the right edge should slide out of frame, leaving all three spires clear of the lower clouds. In the painting the mountains almost disappear. In the game their ridges remain visible above the mist.
- **Market Bridge.** Follow the [ferry steps](views/ValeFerrySteps.jpg) from the river to the eastern quay. Look back at the mill wheel. The game retains a wider channel and a more regular waterfront than the painting.
- **High Wynd.** Walk to the [draper's cart](views/ValeDraper.jpg) and look up at the uneven bays. The roof gap and gallery frame the keep, though the near stone courses still repeat more regularly than in the painting.
- **Crown Stair.** Descend to [the third tower](views/ValeCliffStair.jpg). Check the view back to the river at night and the rail against the cliff at sunrise.

### Cliff walk results

The 1440p review passed 39 fixed views, all eight destination clicks and 67 ground-level checks. The walker cleared 294 sections in each direction, covering 12.42 km each way. Tests also covered both parapet jumps, the churchyard wall, retreat from the mist, all four boundary crossings, the ford splash, weather, lighting and settings.

The RTX 4060 assembled 146,260 instances of 75 mesh types in 1.68 seconds after engine startup with no missing meshes. The previous build took 1.67 seconds. The figures below come from one offscreen DirectX 12 run per build at 2560 × 1440. Each 360° pan includes 360 measured frames after warm-up. The camera follows the named destination, so some positions changed between builds.

| View | Earlier mean | Current mean | Current FPS | 95th percentile | 99th percentile |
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

These pairs use the same horizontal position and viewing angle. The camera follows the new ground height. Use `.\Play.cmd audit 1440p` to repeat the 67 stops in the [review route](../Tools/ReviewRoute.txt).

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
