# Blackthorn Project

## Current build 0.9.1

Press **V** and turn left. The inn is now an unmarked house with an iron drawbolt, timber shutters and a single lamp. Inspect the [doorway](views/YardDoor.jpg), [woodpile](views/YardWood.jpg), [wash stand](views/YardBench.jpg) and [supplies](views/YardStores.jpg). The door remains shut.

Compare [the old inn](views/InnEntrance.png) with [the house at night](views/YardEntrance.jpg) and [at sunrise](views/YardDay.jpg) from the same position. These review shots use a wider lens than the default player view. On the [way back](views/YardReturn.jpg), look for the iron latch on the [shuttered window](views/YardWindow.jpg).

## The Moon in 0.9

The previous inn had [planters](views/InnGarden.jpg), [carved doors](views/InnDoor.jpg), a [hanging crescent](views/InnSign.jpg) below the [upper bay](views/InnBay.jpg) and a [delivery corner](views/InnStores.jpg) by the [leaded window](views/InnWindow.jpg).

Compare [the previous frontage](views/InnFront-v08.jpg) with [the new frontage](views/InnFront.jpg) from the same spot. The [roof inspection](views/InnRoof.jpg) uses a raised camera over the opposite terrace.

## Inn table in 0.8

The supper table is available as a separate asset. Compare the [old table](views/Table-v07.png) with the [new table](views/Table.png) from the same low camera. The [player view](views/TablePlay.png) uses the normal height and field of view. The [fruit detail](views/Orchard.png) uses a closer inspection lens.

## High Wynd in 0.7

Compare the [0.6 night view](views/HighWyndNight-v06.png) with the [0.7 view](views/HighWyndNight.png). Look for the shadows cast by the chairs, gold trim on the lanterns and standard, water caught between the paving stones and the natural growth along the wall.

Start at the inn on High Wynd. The hand-built terrace faces the citadel across the valley. A stone stair beyond the arch leads up to the bridge. Press **V** to return here or **T** to visit Vesper Close, the market street in Old Town. Both streets use individually placed buildings within the larger procedural town.

Choose the weather in **Esc**. After rain leaves the cobbles wet. Light rain and Downpour add moving drops and rain sound.

The estate keeps its one-kilometre layout. The original 768-step descent leads from the citadel toward the valley. An upper terrace, the Crown, circles the central spire at 179.4 metres. Use **C** or the gold Crown label on the map to get there. **Space** jumps and **Left Shift** sprints.

The castle uses custom Blender stonework, tracery, ornaments and lamps. Scanned fir trunks, ferns, and rocks fill the hills. The village uses weathered beams, slate roofs and plaster walls. The two fixed lighting states remain available through **N** or the Esc menu.

## Art review

| Key | View | Check |
| --- | --- | --- |
| V | [High Wynd at sunrise](views/HighWynd-v091.jpg), [moonlight](views/HighWyndNight-v091.jpg) and [the inn](views/MoonInn.png) | Walk through the arch. Turn right at the far steps and double back up the stairs. Check the view from the bridge. |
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
| 0.8 street repeat | 9.88 ms | 11.50 ms | 12.53 ms | 1.975 s | 10.21 s |
| 0.9 street | 10.35 ms | 11.70 ms | 12.50 ms | 1.898 s | 9.55 s |
| 0.8 inn | 6.71 ms | 7.93 ms | 8.12 ms | 2.099 s | 10.44 s |
| 0.9 inn | 7.07 ms | 8.17 ms | 8.46 ms | 1.949 s | 9.97 s |
| 0.9.1 street | 9.98 ms | 11.31 ms | 11.56 ms | 1.940 s | 10.24 s |
| 0.9.1 inn | 6.89 ms | 7.85 ms | 8.33 ms | 1.955 s | 10.04 s |

For the 0.9 comparison, we recorded fresh 0.8 results for both cameras before replacing the inn assets. The street pan took an extra 0.47 ms per frame on average. The pan facing the inn from across the lane took an extra 0.36 ms. The new exterior adds 4.75 MB to the Unreal assets on disk.

The table test showed occasional long frames. A repeat run measured 6.21 ms on average and 49.99 ms at the 99th percentile. The street pan did not show that spike. Unreal's CSV profiler traced the long frames to waits on the render thread. With the simulation running in real time and a 100 fps cap, the table pan measured 10.00 ms on average, 10.08 ms at the 95th percentile and 10.12 ms at the 99th. This last run changed both timing settings for the test only. The game's defaults are unchanged.

The street changes in 0.7 cost 1.17 ms per frame on average in this view and added about 1.2 MB on disk. The table in 0.8 adds another 3.75 MB. Its street result is within 0.12 ms of 0.7. Map load includes about 11 ms to build the street geometry. First launch can take longer while Unreal prepares shaders. Frame times elsewhere on the estate can vary.

## Further work

- Vary the house fronts and road edges along the routes from the close to the canal. Add drains and areas of broken paving.
- Test frame time, memory and foliage transitions during sustained play before increasing density.
- Consider an exterior route to the Crown if the terrace should also be reachable on foot.

The walk remains outdoors and free of objectives. Interiors, different regional moods and a continuously changing sky remain open choices.
