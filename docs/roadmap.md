# Blackthorn Project

## Current build 0.6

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

## Further work

In 0.6 the 360-frame night pan on High Wynd averaged 8.95 ms per frame on an RTX 4060 at 2560 × 1440. The [benchmark](architecture.md#checks-for-a-build) renders offscreen with sound and VSync disabled. This measurement covers one street after warm-up.

- Vary the house fronts and road edges along the routes from the close to the canal. Add drains and areas of broken paving.
- Test frame time, memory and foliage transitions during sustained play before increasing density.
- Consider an exterior route to the Crown if the terrace should also be reachable on foot.

The walk remains outdoors and free of objectives. Interiors, different regional moods and a continuously changing sky remain open choices.
