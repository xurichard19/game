# Blackthorn Project

## Current build 0.8

At the inn, walk up to the table and look down between the chairs. Compare the [old table](views/Table-v07.png) with the [new table](views/Table.png) from the same low camera. The [player view](views/TablePlay.png) uses the normal height and field of view. The [fruit detail](views/Orchard.png) uses a closer inspection lens.

## High Wynd in 0.7

Compare the [0.6 night view](views/HighWyndNight-v06.png) with the [0.7 view](views/HighWyndNight.png). Look for the shadows cast by the chairs, gold trim on the lanterns and standard, water caught between the paving stones and the natural growth along the wall.

Start at the inn on High Wynd. The hand-built terrace faces the citadel across the valley. A stone stair beyond the arch leads up to the bridge. Press **V** to return here or **T** to visit Vesper Close, the market street in Old Town. Both streets use individually placed buildings within the larger procedural town.

Choose the weather in **Esc**. After rain leaves the cobbles wet. Light rain and Downpour add moving drops and rain sound.

The estate keeps its one-kilometre layout. The original 768-step descent leads from the citadel toward the valley. An upper terrace, the Crown, circles the central spire at 179.4 metres. Use **C** or the gold Crown label on the map to get there. **Space** jumps and **Left Shift** sprints.

The castle uses custom Blender stonework, tracery, ornaments and lamps. Scanned fir trunks, ferns, and rocks fill the hills. The village uses weathered beams, slate roofs and plaster walls. The two fixed lighting states remain available through **N** or the Esc menu.

## Art review

| Key | View | Check |
| --- | --- | --- |
| V | [High Wynd at sunrise](views/HighWynd.png), [moonlight](views/HighWyndNight.png) and [the inn](views/MoonInn.png) | Walk through the arch. Turn right at the far steps and double back up the stairs. Check the view from the bridge. |
| C | [Crown at night](views/CrownNight.png) and [gallery at sunrise](views/Gallery.png) | Walk around all four turrets. Check parapet height, rain on the paving and visibility of the roofs below. |
| F | [Fir Wood](views/Forest.png) and [moonlit wood](views/ForestNight.png) | Walk uphill past the nearest trunks. Look for flat branch edges or distant foliage changing abruptly. |
| T | [Vesper Close by night](views/OldTown.png) and [sunrise](views/Vesper.png) | Walk under the rose window toward the [chapter house](views/ChapterHouse.png). Check sight lines, stalls and thresholds. |
| B | [Stair overlook](views/Overlook.png) and [descent](views/Steps.png) | Follow the stair down, then look back toward the [citadel](views/Citadel.png). |
| G | [South road](views/Arrival.png) and [gate](views/Portal.png) | Approach the gatehouse and inspect stone mouldings, window tracery and lantern cages. |

## Performance on High Wynd

Each street test uses the same [360-frame night pan](architecture.md#checks-for-a-build) after 120 warm-up frames at 2560 x 1440 on an RTX 4060. The table test pans at player height looking down at the place setting. Each row reports one offscreen run with warm caches, sound and VSync disabled.

| Build | Mean frame time | 95th percentile | 99th percentile | Map load | Engine initialization including map load |
| --- | ---: | ---: | ---: | ---: | ---: |
| 0.6 | 8.91 ms | 10.25 ms | 10.59 ms | 1.954 s | 10.24 s |
| 0.7 | 10.08 ms | 11.69 ms | 13.84 ms | 1.966 s | 10.25 s |
| 0.8 street | 9.96 ms | 11.41 ms | 11.80 ms | 1.928 s | 9.91 s |
| 0.8 table | 6.16 ms | 6.82 ms | 48.22 ms | 1.882 s | 9.73 s |

The table test showed occasional long frames. A repeat run measured 6.21 ms on average and 49.99 ms at the 99th percentile. The street pan did not show that spike. Unreal's CSV profiler traced the long frames to waits on the render thread. With the simulation running in real time and a 100 fps cap, the table pan measured 10.00 ms on average, 10.08 ms at the 95th percentile and 10.12 ms at the 99th. This last run changed both timing settings for the test only. The game's defaults are unchanged.

The street changes in 0.7 cost 1.17 ms per frame on average in this view and added about 1.2 MB on disk. The table in 0.8 adds another 3.75 MB. Its street result is within 0.12 ms of 0.7. Map load includes about 11 ms to build the street geometry. First launch can take longer while Unreal prepares shaders. Frame times elsewhere on the estate can vary.

## Further work

- Vary the house fronts and road edges along the routes from the close to the canal. Add drains and areas of broken paving.
- Test frame time, memory and foliage transitions during sustained play before increasing density.
- Consider an exterior route to the Crown if the terrace should also be reachable on foot.

The walk remains outdoors and free of objectives. Interiors, different regional moods and a continuously changing sky remain open choices.
