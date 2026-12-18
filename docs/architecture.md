# Greywater Vale at runtime

The project runs in Unreal Engine 5.9 on Windows. [Play and build instructions](../README.md) cover the editor module and controls. The engine reads assets from the Unreal packages in `Content`. Blender, the authoring scripts and original downloads are only used to rebuild assets.

## What happens at launch

The editor opens Unreal's Entry map. `AGroundsMode::StartPlay` builds Greywater Vale, spawns the walker on Market Bridge and sets the camera looking upriver. Press Play to see the settlement in the editor.

```mermaid
flowchart TD
    A["Survey roads, heights and river"] --> B["Reserve streets, buildings and bridges"]
    B --> C["Build terrain, river and banks"]
    C --> D["Place supplies and finish collision"]
    D --> E["Plant fields and forest around plots"]
    E --> F["Register shared meshes and lighting"]
    F --> G["Spawn on Market Bridge"]
    A --> H["Draw north-up chart"]
    D --> H
    H --> I["Validate map travel"]
    G --> I
```

The playable square measures 1 km on each side. The north-west corner is the plan origin. Each station in `Survey.cpp` records east, south and height in metres. Height zero is the river outlet at the southern edge. Convert a station to world metres with `X = 500 - south`, `Y = east - 500` and `Z = height`. Thus Market Bridge at plan station (515, 678, 10) has a deck at world position (-178, 15, 10). The spawn position includes clearance for the character capsule. Unreal uses centimetres.

## Source guide

All C++ files below live in [Source/BlackthornProject](../Source/BlackthornProject/).

| Files | Responsibility |
| --- | --- |
| `GroundsMode.cpp`, `Grounds.cpp` | Build order, shared materials, lights, fog, post-processing, possession and first view |
| `Survey.h`, `Survey.cpp` | Street network and grades, watercourse, chart projections, landmark pins and a cached one-metre grid of terrain heights and distance to road edges |
| `Valley.cpp` | Terrain tiles, distant hills, river surface, banks, outcrops and the submerged river shelf |
| `StreetLife.cpp` | Places trades and supplies on level, unobstructed ground. Supplies have simple collision. Smaller clusters blend the walls into the soil. |
| `Waterfront.cpp`, `RiverWake.cpp` | Measure foot contact, update the water material and integrate the trajectory of each droplet |
| `Staircase.cpp` | Place paving, discrete stone treads, parapets and continuous walking surfaces along graded routes |
| `Citadel.cpp` | Both crossings, mill, castle, Crown Stair, cathedral, churchyard and their collision shapes |
| `Orra.cpp`, `OrraDoor.cpp`, `OrraCheck.cpp` | St Orra’s west door, hinge sound, nave, stair and tomb. Both floors remain connected until the west doors shut. |
| `Keep.cpp`, `KeepCheck.cpp`, `VaultedRoom.h` | The keep’s three storeys and stair passages. St Orra’s shares the gate animation, lighting tools and collision helpers. |
| `Burgh.cpp` | Fixed High Wynd bays, inn, enclosed gallery and seeded plots on the waterfront, in side streets and among the crofts |
| `WyndRooms.cpp`, `WyndCheck.cpp` | High Wynd and Vesper Close thresholds, room layouts, lighting, collision and 53 return trips |
| `VesperStalker.cpp`, `VesperWindow.cpp`, `VesperHatch.cpp`, `CellarCheck.cpp` | Street sightings, the upright figure, cellar access and the return to the hatch |
| `WyndSidearm.cpp`, `WyndMotion.cpp`, `WyndAccuracy.h`, `WyndImpact.cpp`, `WyndAcoustics.cpp` | First-person armory pickup, knight arm motion, audio cues and temporary surface marks |
| `Landscape.cpp` | Tree cover, fern and grass placement, rocks, field walls and plot clearance |
| `Masonry.h`, `GroundsMesh.h` | Batch generated geometry, identify collidable sections and tag surfaces suitable for map travel |
| `Workshop.h`, `Workshop.cpp` | Editor mesh importer, reduction settings, hierarchical instances and cull distances |
| `Explorer.cpp`, `Controls.h` | Walk, sprint, jump, audio, landings, preferences and automated camera checks |
| `SurveyHUD.cpp`, `Weather.cpp` | Shaded maps and settings layout, camera-relative rain and shelter tests |
| `Boundary.cpp` | Distance-based valley mist, the moving veil over the HUD, and safe returns on a new inward heading |
| `RoamChecks.cpp` | Jump, crossing, map and retreat tests at 60 simulation steps per second |
| `Traversal.cpp` | Character walking tests for the circuit, Crown Stair and secondary routes in both directions |

The terrain tiles use shader ID 47. Red and green encode the surface normal on the upper half of an octahedron. Blue stores signed metres across the cart road from −5 to +5. The fractional part of UV0.x stores the strength of the wheel marks multiplied by 0.375, keeping the rounded ID at 47. The ground shader blends two vertical rock projections on steep cuts so rock strata continue down the slope. Road junctions use ID 3 and take the surface normal from their own plane.

On the Crown and Ledge, `FloorAt` and the terrain mesh share the same diagonal on steep cuts. Keep the basalt flow plane in `Escarpments`, `M_Moor` and `M_Inn` aligned. Check the skyline from Crown Stair and the cathedral from RockPass and Rim after changing outcrops.

[Workshop.cpp](../Source/BlackthornProject/Workshop.cpp) uses the imported rock surfaces for capsule sweeps. Reimport all six `MossRock` scans, `ValeCragA` through `C`, both `ValeShelf` slabs, `ValeYardRidge` and `ValeYardOssuary` after changing the collision LOD. The cliff face and ledges use the original triangles, the scans use their first reduction, and the debris shelf uses its last reduction. Keep shingle under 34 cm high or 58 cm across out of the collision scene. Resolve route conflicts by changing the formation placement and checking the walk in both directions.

The [rear elevation](views/KeepNorthGallery.png) and [front of the hall](views/KeepSouthGallery.png) show the high gallery against the roof. The gallery end walls, pointed window reveals and gable closures belong to `ValeKeepWard`. The buttress footprints in `Citadel.cpp` follow the plinths.

The survey blends the terrain into the street grades before cutting the river. A road segment stops at each bridge abutment so the gorge stays open. The model supplies the deck and stone detail. A separate surface carries the player. Most scenery instances have collision disabled. The world builder provides simple blockers for buildings and guards at parapets. When moving a wall or opening, check the corresponding collision and chart footprint.

The western and eastern slopes are smoothed in six passes with the road elevations held fixed. Beyond the playable edge the spacing of the grid increases gradually from 2 m to about 16 m. The terrain and the foliage use the same axis formula. The mesh colour alpha carries the distance to building walls and negative path weights mark wet gravel along the southern bank.

## Movement and travel

The default walking speed is 5 m/s. Left Shift doubles it. Releasing Shift returns to walking speed immediately on the ground. Releasing movement stops the walker on the ground. Mouse sensitivity defaults to 0.09 degrees per count. Space launches a single grounded jump at 620 cm/s. Gravity is 1.5 times the engine value on ascent and 3.8 times on descent. The flat-ground rise is about 1.31 m. Hold C to crouch. Footsteps and wading splashes use a gain of 0.60 while walking, 1.15 while sprinting and zero while crouched. Ripples and ambient sounds remain active. On dry ground with Shift held and at least 6 m/s of speed, C starts a slide. A tap and a hold both start a 0.7-second slide. On level ground at the default sprint speed, the walker accelerates from 10 to 13.9 m/s over the first 0.14 seconds and eases back to 10 m/s, covering 8.365 m in total. The camera dips on contact and rises into recovery without changing aim. Press Space or press C again at any time to cancel. The first movement step follows the current WASD direction. Space cancels without jumping. Tapping C again keeps running speed, while holding that second press for 0.15 seconds crouches. Held movement continues directly into walking, sprinting or crouch walking. Keep C held to stay low. Releasing all movement keys lets the slide finish and then stops the walker. The landing dip affects the viewpoint only. Opening a menu stops grounded movement and allows an airborne character to finish falling. Resuming saves speed, sensitivity, time of day and weather to the `CastleGrounds.Controls` section of Unreal's game user settings.

The minimap shows 340 m across. The full chart shows the entire region using the same north-up relief texture. Press **M** and click one of the eight gold labels to travel to a named destination on the [review route](roadmap.md). The Crown landing checks the deck at 179 m. The Ledge pin now lands on the upper path above the gorge. The eastern trail through the firs remains open. Forest, town and ford pins use the ordinary ground trace.

For other clicks, the controller checks the map bounds, excludes the main building footprints and rejects river points away from a crossing. A vertical trace must first hit a surface tagged `OpenGround` with a normal Z of at least 0.75. A capsule test checks standing room. A rejected click leaves the map open.

### High Wynd homes

Walk up to a street door and face it. Press **E** when its name appears. Walk across the sill in either direction. The door closes once you walk away outside. The chart remains available and the minimap resumes on departure. Four of the ten houses have stairs on the right as you enter. Look upstairs in the Moon Inn, the cooper’s house, the weaver’s house and the net loft. The separate cellar under the retaining wall stays shut.

| ![An abandoned board game beside the fire](views/greywater/moon-inn.jpg) | ![A loom beside the stair](views/greywater/weavers-house.jpg) |
| :---: | :---: |
| Moon Inn at night | Weaver’s house at sunrise |
| ![Police equipment wall under fluorescent light](views/greywater/armory.jpg) | ![A stretched hide and a wash tub beside the bed](views/greywater/tailors-house.jpg) |
| Police armory | Tailor’s house at sunrise |
| ![Bedrolls near the horn light](views/greywater/inn-garret.jpg) | ![Spinning wheel, basket and a pallet](views/greywater/spinners-house.jpg) |
| Moon Inn upstairs | Spinner’s house |

The smallest room, one door downhill from the inn, is a modern police locker room. Its oak leaf, hinge and street landing match the other nine entrances. The 4.98 by 5.34 m interior has independent fluorescent lighting, [personnel lockers](views/greywater/armory-lockers.jpg), a [duty desk](views/greywater/armory-desk.jpg) and a display wall. The exterior remains medieval.

#### Armory props

In the Unreal Content Browser, open `Content/Workshop`. Each prop has three detail levels. The SMG and AR use the same pivot for the complete display model, the held body and the moving insert. Drag it into a scene at unit scale. The cabinet, pegs and numbered labels stay in the room. The four display meshes share `M_Stores` and use local surface coordinates. They have no gameplay logic or skeletal rig.

| Prop | Unreal mesh | Blender source |
| --- | --- | --- |
| [Knife](views/greywater/armory-knives.jpg) | `ValeKnife` | [ValeKnife.py](../Tools/ValeKnife.py) |
| [Suppressed SMG](views/greywater/armory-compact.jpg) | `ValeCompact` | [ValeCompact.py](../Tools/ValeCompact.py) |
| [Suppressed pistol](views/greywater/armory-sidearm.jpg) | `ValeSidearm` | [ValeSidearm.py](../Tools/ValeSidearm.py) |
| [Suppressed AR](views/greywater/armory-long.jpg) | `ValeLongCase` | [ValeLongCase.py](../Tools/ValeLongCase.py) |

To rebuild, compile the editor module and run `python Tools/WyndSources.py`. Build `M_Armory,M_Stores` and run the Blender exporter with `-- --vale ValeArmory ValeDisplay ValeLockers ValeConsole ValeKnife ValeCompact ValeSidearm ValeLongCase`. Import `ValeArmory,ValeCabinet,ValeDisplay,ValeLockers,ValeTransitCase,ValeConsole,ValeKnife,ValeCompact,ValeCompactView,ValeCompactInsert,ValeSidearm,ValeLongCase,ValeLongCaseView,ValeLongCaseInsert`. Run `.\Play.cmd armory 1440p` for entry and exit, matching day and night views, a timed pan and eight camera checks. Look for `WYND_ARMORY PASS` in `Saved/Logs/Valearmory.log`.

#### First-person pickup

Press **E** to collect or exchange an item. **1** selects the current primary, **2** the pistol and **3** the knife. Taking the SMG returns the AR to its exact bracket and vice versa. Each count persists separately through swaps and travel. The wheel steps up toward the primary or down toward the knife, skipping empty slots and stopping at each end. **Q** stows or draws the current item. Switching interrupts a reload. The map and settings consume their own input. Doors leave movement and look controls active.

The first-person arms animate independently of the [knight](design/characters/Field-plate.png) in the cast study. They reuse the same [plate profiles](../Tools/Figures/Sollerets.py), linked mail, trim and `PlateScores` wear map. [ValeHands.py](../Tools/ValeHands.py) provides separate right gloves for the pistol and the knife, both with the same wrist origin. The left glove has three base poses. `ValeHandLeft` pairs with the pistol and knife, `ValeHandSupport` fits the compact and `ValeHandRifle` fits the AR. Export all poses in a single run, preserving vertex order. The importer reads the six finger boundaries from each of `ValeHandRight.digits`, `ValeHandKnife.digits` and `ValeHandReach.digits`. It records the closing order in vertex alpha. Each glove stores the offset to its own relaxed pose, and the left glove also stores the offset to the shared cupped pose. UV2 through UV4 carry these offsets. The gloves keep their original vertices so simplification cannot mix offsets between fingers. The importer normalizes small weighted normals before generating tangents to preserve the highlights along fine bevels. The two material instances track current and previous blend weights independently so motion vectors follow both sets of fingers.

[WyndMotion.cpp](../Source/BlackthornProject/WyndMotion.cpp) starts the pickup at the selected bracket. It projects the prop into first-person space, keeping its outline in place until the hand reaches it. The glove stays at full scale during pickup. The elbow follows the shoulder and wrist positions, and the sleeve takes part of the palm rotation about the forearm axis. Turn lag uses a damped spring that retains velocity between inputs. Each accepted click starts a separate animation so the previous movement can finish. The controller retains the camera aim. The primary poses bring the left shoulder forward and inward with the glove. Both primary gloves use a separate wrist position and band axis in `ValeHands.py`. Keep those values matched to `SupportJoint` and `SupportAxis` in the animation. The sleeve takes a smaller share of the upturned palm rotation and follows the elbow. Each shot rolls the left wrist around the fixed centre of the grip and allows a smaller rebound. The sleeve follows about 32 ms behind the wrist. Overlapping shots finish their motions independently. Extra padding on the thumb side of the wrist fills the bell of the cuff. The shoulder returns with the glove as it releases its hold.

The pistol reload takes 1.55 seconds, the SMG 1.82 seconds and the AR 2.12 seconds. Refills are unlimited. The gameplay clock drives the sound cues and refill. A separate animation curve accelerates the gestures between those cues. The SMG rolls across the view while the heavier AR lifts through a taller arc. On both primaries the elbow swings on the circle defined by the shoulder, wrist and arm lengths. It opens as the hand leaves, tucks in on the low arc and leads the hand back up. The forearm finishes turning after the fingers close. The wrist follows the animated insert during contact. On the return, the hand turns early and spends more time slowing down over the last part of its arc. The heel rolls into contact, then the cuff takes the weight as the fingers close and relax. Vertex alpha offsets each finger during the final curl without shifting the wrist or pulling the seams apart. The shared surface shader fades the soft contact shadows under the palm as the glove leaves. The pistol dips and rolls with the footfall cycle on a sprint. During the reload the left wrist trails the elbow on return, then the fingertips close in sequence.

[WyndAccuracy.h](../Source/BlackthornProject/WyndAccuracy.h) tracks movement and recovery independently of arm animation. At rest the first click is centred. Quick follow-ups increase the scatter radius. Each item has its own repeatable screen-space path, with a common radial envelope. Moving adds a separate random offset within the movement part of the radius. The sequence restarts when the reticle fully settles or the player changes slots. For equal movement and burst states, the AR uses the base radius. The pistol adds 8% and the SMG adds 15%. Crouching still centres the first shot at rest. It allows two-thirds of the standing burst radius, plus a separate penalty when crouch-walking. Walking and sprinting have distinct limits. Jumping and sliding share the widest radius, including a slide with the capsule crouched. The HUD uses the camera field of view to project that radius. Movement affects it immediately. Each shot opens the bars over 46 ms, well before the next shot can occur. A surface hit projects a chip along the sampled sightline across the gap between simple collision and rendered geometry. A thin ring of dust clears in 122 ms and leaves the centre of the chip visible from the first frame. The 41 ms flash and 46 ms tracer share the projected tip and direction of the animated mesh on each frame. Only the near part of the streak is visible. The projected world impact limits how far the streak travels along that axis. If the camera turns or the impact is far to one side, the streak fades out early. Both effects draw before the reticle and have their own clock so they cannot change the timing or scatter of subsequent shots.

Holding left click links alternating 245 and 275 ms swings on one continuous curve. The final swing has a 155 ms recovery. The swish skips its first 55 ms so the loudest part lines up with the crossing. The left gauntlet shows its knuckle plates at an angle and withdraws before the crossing. The right forearm leads the turn of the wrist by up to 12 ms on the outward sweep and 10 ms on the return. A small counter-movement eases the wrist back to rest after the last swing. The palm faces the camera on the first pass, then the glove rolls around its cuff to show the plates on the way back. The same turn plays on a single click. During the 90 to 135 ms contact window, the first blocking surface along the camera's centre line can trigger one scrape, a contact sound and a brief check in the wrist motion. The reach is 5/3 m from the camera. The decal stops at that limit or at the back of the struck collision box. A recessed surface beyond the limit can register contact on its collision box without showing a scrape. Very close layers can share a mark. Up to 32 marks persist for 7.5 seconds, then fade over 1.5 seconds. Travel clears them. Impacts are cosmetic.

Rebuild `M_Stores,M_Gauntlet` with `Tools/materials.py` and run `Tools/WyndImpact.py` and `Tools/WyndSlash.py` through the same Unreal commandlet. Export Blender module `ValeHands` and import `ValeHandRight,ValeHandRightOpen,ValeHandKnife,ValeHandKnifeOpen,ValeHandLeft,ValeHandSupport,ValeHandRifle,ValeHandReach,ValeHandOpen,ValeHandChange,ValeHandInsert,ValeVambraceLeft,ValeVambraceRight`. See [audio sources and rebuild steps](assets.md#high-wynd-sidearm-sounds) for the original effects and [knight movement sounds](assets.md#knight-movement-sounds) for the mail and plate cues.

[WyndInventory.h](../Source/BlackthornProject/WyndInventory.h) defines the two primary styles, pistol and knife. Movement scales with the draw animation. The knife leaves speed unchanged. The pistol reduces it by 4%, the SMG by 8% and the AR by 18%, after terrain, room and crouch limits. Both primary poses follow the distance-driven footfall phase. Forearm motion lags the shoulders and the heavier AR trails each step a little longer. Sprinting blends out on release or during a burst without turning the camera.

The AR interval is 150 ms and the SMG interval is 113 ms. The AR reaches peak travel at 48 ms and its shoulder motion settles over 235 ms. The SMG peaks at 38 ms and settles over 190 ms. The pistol and both primary meshes move mostly back toward the camera, with a smaller lift and roll. The camera aim remains independent. Translation starts at contact. Wrist rotation follows 6 ms later and the shoulder absorbs the movement from 16 ms onward. The last three strokes overlap independently. Their side motion follows the authored pattern. Each new stroke starts at the middle of the first rendered frame, capped at 12 ms. A held primary click carries the fractional time between shots. A fresh click starts a new sequence. A frame hitch never queues up missed shots. The two moving meshes share the cabinet pivot through pickup and separate during the reload. The left glove closes around the insert, travels below the frame and opens again on its return. Each sound bank has a separate reload and four shot variations. The AR shots play 4 dB above the SMG gain. A surface hit selects a spatial mono response at the impact location. Metal and timber use tags on existing room blockers. The ten Wynd doors use their surveyed openings on either side. Untagged scenery uses stone. Each bank alternates three takes without repeating the last one. The response starts 26 to 36 ms into the cue to separate it from the initial transient. Metal plays at 66% of the base gain and repeated hits lose up to another 22% as the burst builds.

[WyndAcoustics.cpp](../Source/BlackthornProject/WyndAcoustics.cpp) follows the walker through doors and while the item is stowed. The armory has bright early reflections. Furnished homes and other interiors use a softer, shorter response. Outside, the street reflection fades into the distant valley echo between 10 and 19 metres from the nearest Wynd door. The mix follows each change with a 160 ms time constant. Each shot starts a stereo return at the same pitch as its direct sound. Existing tails decay in place. The gain on new echoes falls by up to 6 dB during a burst. A separate six-voice limit fades the oldest return over 45 ms when necessary.

Run `.\Play.cmd echo` for a 19-second stereo recording at `Saved/Dev/Valeecho/Saved/BouncedWavFiles/Echo.wav`. Listen at 0.5 s in the armory, 6 s on the street, 11.5 s inside the inn and 15.5 s in the fields. Each location has a single click followed by a short burst. Check `WYND_ECHO PASS` and the doorway blend counts in `Saved/Logs/Valeecho.log`.

Run `.\Play.cmd primary` to check both swaps, empty brackets after travel, speed and stride on Market Bridge, burst timing, interrupted and automatic refills, number keys and wheel limits. Run `.\Play.cmd primary steady` for two 60 Hz bursts with the camera held still. Compare `Steady0110` through `Steady0118` and `Steady0444` through `Steady0453` under `Saved/Dev/Valeprimary/Saved/Screenshots/WindowsEditor`. The `WYND_BURST` lines report shot counts, timing drift, pitch, travel and the largest change in position between consecutive frames. The slip measurement checks both ends of the tracer against two projected points on the mesh axis at a 1000 px focal length. The `WYND_WRIST` lines report glove flex and drift of the grip centre relative to the prop. They also report how far the cuff turns from its neutral orientation and the angle between the wrist band and forearm throughout a burst. Check `WYND_FRAME` for the resting cuff position relative to the camera and `WYND_ELBOW` for the projected forearm angle range and largest step on return. The `WYND_GRIP` lines report peak wrist travel and rotation per 30 Hz interval on the way back from a reload and the final distance from the unloaded pose before firing. The `WYND_RETICLE` lines compare walking, crouching, sprinting, sliding, jumping and recovery against the movement component. Look for `WYND_PRIMARY PASS` in `Saved/Logs/Valeprimary.log`. Both 60 fps reels mix audio at the end of each captured frame, in two blocks of 400 samples at 48 kHz. Live play uses the normal device clock. For the 60 fps preview use `.\Play.cmd primary reel` and Blender in background mode with `--python Tools/WyndReel.py -- --primary`.

Run `.\Play.cmd sidearm` to test knife and pistol pickups, reach at 1.65 and 1.68 m, misses, a moving hit beyond 1.25 m, the facing of the attached glove, four linked swings, number keys and both wheel limits, walk and sprint speeds, crouch limits, moving and stationary accuracy, manual and automatic reloads, mark expiry, stowing, the map, outdoor play and re-entry at 30 Hz. The `WYND_SCATTER` lines compare all three profiles with the same input and seed. Each sequence is replayed after a moving shot and full recovery to check that the pattern resets. Check `WYND_SIDEARM PASS` in `Saved/Logs/Valesidearm.log`. To reproduce the [18-second, 60 fps video](views/WyndSidearm.mp4), use `.\Play.cmd sidearm reel` and then run Blender in background mode with `--python Tools/WyndReel.py -- --sidearm`.

#### Wynd construction

`Burgh.cpp` registers a home at the same scaled jamb used to build its approach. The room sits at sill height, 48 cm behind the outside face. Align the terrain cut, sloped approach and opening in the shell with that sill. Its local +X points inside. The entrance plane is X = 0 and the chimney wall is usually X = 6.6. Match the three door and casement positions in `ValeRooms.py` to `FWyndDoor::Jamb` and the window light in `WyndRooms.cpp`. The capsule walks on a continuous floor. The lights, furniture and simple collision boxes belong to the occupied room and are released together. House walking speed is capped at 2.65 m/s.

The plans range from 4.98 × 5.34 m to 8.15 × 6.60 m. The garret has a continuous landing at 3.16 m. The ramp beneath 16 timber treads runs from X = 1.05 m to X = 5.05 m along Y = 2.475 m. Keep the lower approach clear of solid furniture. `WyndDoor.cpp` attaches collision to the swinging panel. Crossing the sill changes indoor movement and weather. The room stays loaded until the door swings shut behind the departing player. `WyndFire.cpp` animates the fire and sparks, moves the light with the flames and places a looping mono emitter at the coals.

Run `python Tools/WyndSources.py` to restore the [CC0 assets](assets.md#high-wynd-homes). Rebuild `M_Bothy,M_WyndFlame,M_ValePail,M_ValeHamper,M_ValeSeaChest,M_ValeOnion` with the material command below. Run the same Python commandlet with `Tools/WyndSound.py` for the sound. Use `-- --vale ValeOpenings ValeRooms ValeHearth ValeHousehold ValeTrades ValeGarret ValeRemnants ValeGoods` for Blender and filter the importer to the corresponding meshes. The horn panes and reflected light change with **N**.

Run `.\Play.cmd threshold` and then run Blender in background mode with `--python Tools/WyndReel.py` to encode the [Moon Inn walk](views/WyndWalk.mp4). This review uses the offline audio mixer. It records entry, a walk to the fire and a separate shot climbing the stair. Look for `WYND_AUDIO PASS` and `WYND_FILM PASS`. The homes check also records all five ascents and descents as `WYND_CHECK PASS up` and `WYND_CHECK PASS down`.

### The drifting boundary

The outermost horizontal coordinate controls the fog, measured from the centre in metres. From 455 m the valley haze lifts and thickens. A tiled noise veil draws across the world and both maps, reaching full cover at 494 m. The settings panel stays readable. Walking back clears the view. At 496 m the controller selects a surveyed road on a different side at least 490 m away. The ordinary map checks reject wet, steep and obstructed landings. The walker takes a few steps inland while the fog clears over 1.85 seconds. A central bridge landing is a fallback if an edited survey has no suitable roads.

### River contact

The river uses Single Layer Water. Unreal refracts the lit bed and attenuates it along the view and light paths. The absorption and scattering coefficients in `river_volume` in [materials.py](../Tools/materials.py) are per centimetre. Foam increases surface coverage locally. The submerged shelf supplies both the visible shingle and walking collision. At South Ford the stones rest on the higher of the shelf and terrain triangles.

On the river mesh UV0 holds upstream travel time in seconds and signed metres east of the channel centre. [RiverSurface.h](../Source/BlackthornProject/RiverSurface.h) integrates the time once using the bend, grade and width. Red in the range 0–127 stores bridge shade, green holds the open channel fraction and blue follows the wakes of rocks, bridge piers and the outflow from the falls. Alpha stores the centreline slope scaled by 63 and biased by 127. Alpha 255 leaves the separate upper basins and spray undisplaced. Spray uses red above 127 for its encoded normals.

Keep the wave phases in `SurfaceHeight`, [RiverSwell.hlsl](../Tools/RiverSwell.hlsl) and [M_River.hlsl](../Tools/M_River.hlsl) together when changing the displacement. Rebuild `M_River` after editing either shader. Check the waterline and reflections using `-DunInspect -ValeAudit -AuditRoute=Tools/RiverRoute.txt` at sunrise and with `-AuditNight`. Add `-AuditFrames=60` to watch a second at 60 Hz. Use `-AuditOvercast -AuditDownpour` to check rain rings, then run the inspection and roaming checks for wading, landing and bridge clearance.

At the north end, `Survey::Falls::Headwall` shapes the feeder and the shelf beyond the playable terrain. Keep both lips aligned with the expanding terrain rows. [Falls.cpp](../Source/BlackthornProject/Falls.cpp) samples the same channel and water levels for the [two drops](views/GreywaterFalls.mp4). The lower drop lands at `Survey::Water(Plunge)` on the existing river. Review with `-ValeAudit "-AuditRoute=Tools/FallsRoute.txt"`. The optional eighth field `air` holds the audit camera at the specified height. Ground views still check for a walkable landing.

At **South Ford**, the travel system checks a dry landing west of the crossing. The submerged walking surface is 30 cm below the still water at the centre of the ford and reaches 80 cm in the deeper channel. Feet and falling droplets follow the local waterline. Entry, strides and landings add impulses to a six-entry ring on the dynamic river material. The projection uses world metres. The reusable spray section holds up to 136 drops. A teleport clears the contact history. Entering the water lowers walking and sprint speed to 59% and replaces dry footfalls with filtered splash sounds. Rain adds smaller rings directly in the shader.

The [14-second river study](views/GreywaterRiver.mp4) shows the mill, a Market Bridge pier, the ford crossing and the eastern quay at night. The first two shots and the last use the Wheel, Pier and Quay cameras from the river route. The crossing uses `-ValeInspect -ValeWaterFilm` at 60 Hz, saving every other frame. The named `Splash.png` replaces `Burn124.png` in this sequence.

### Bell Hollows

The [Hollow Knight](design/characters/BlackMere.mp4) sits on the east shore of Black Mere at E139.72 S269.25. Start there with `.\Play.cmd regent`. Inside the chamber, keep him on screen for five consecutive seconds. The view can be off centre. Losing sight, leaving the chamber or opening the map or settings resets the watch. He takes 1.8 seconds to rise and 1.15 seconds to draw.

He braces on his knees and starts reaching for the hilt as he rises. He pulls the sword free and holds it upright beside his helmet. His extension into a thrust and the lift from his shoulder draw on [Fiore dei Liberi's illustrated guards](https://the-exiles.com/wp-content/uploads/2022/06/Fiore-Getty-MS-Representation-Combined.pdf#page=89). At close range he alternates a 0.76 second forehand and a 0.66 second return cut with thrusts and overhead blows. After two or three attacks he can take a short circling step and switch guard. He abandons the step if the player breaks away or the path closes.

On clear, level ground in Black Mere from 6 to 9.51 metres, he rolls 26% each for a leaping slam, lunging thrust and sprint into a hip cut, and 22% for a [one-handed sword throw](design/characters/BlackMereFists.mp4). He drops the throw below 6 metres or outside the chamber and the slam beyond 9.51 metres, then rolls among the remaining attacks using their relative weights. Beyond 12.30 metres he sprints at the horse's top speed of 11 m/s and trails the sword for a hip cut when he has a clear run. Low ceilings, uneven ground and obstacles restrict these choices.

`RegentCombat.cpp` corrects the landing by up to 99 cm during the windup. In the air he can turn towards the player but the landing stays fixed. He steers a charge by up to 1.49 m until the final 2.15 m of his run. `RegentPath.cpp` tests the charge lane, jump arc and footing. `RegentPose.cpp` samples the ground across each boot and locks the sole in world space during support. The knee follows the foot with a limit on inward rotation. He takes a new step when a planted foot would cross the other leg.

The knight slows his hand over his right shoulder as his hips turn forward. The elbow leads, then the wrist accelerates through release. He lets go above shoulder height and drops the hand on the follow-through. The blade pitches towards the player's height on the local slope. `RegentThrow.cpp` sends the point along a shallow arc at 52 m/s, checks the rock behind the target and allows one glancing skip off a rising shelf. The embedded blade leaves a chipped socket and branching cracks.

`RegentCombat.cpp` maps elapsed time to a pose for each cut, thrust, slam, hook and uppercut. The incoming stride continues on the frame he chooses an attack. He brakes into a sword strike over 0.14 seconds if the footing and jump arc allow it. He slows near the end of the windup, accelerates through contact and catches his weight on the forward leg. The rig, sound cues and contact sweeps share this timing. Jumps keep their own flight clock.

The hips lead the hands through guard. `RegentPose.cpp` and `RegentBoxing.inl` measure time from the end of the blow so the return continues into the next action. Once the contact window closes, he can turn and start his next step along a clear line. Use `.\Play.cmd regentcheck 1080p dynamics` to compare weapon and fist speeds. The `slow` field records the longest stretch below 1 m/s during the windup. The check flags a hold of 60 ms or more. Add `-RegentMotion` to an Unreal `-RegentCheck` run for per-frame positions of the root, pelvis, chest, hands, feet and sword tip.

The basin check reports release height and shoulder clearance in `REGENT_OVERARM` and walks each retrieval route at three step lengths.

Unarmed, he can finish a sprint with a front kick. He needs a clear planting step and at least 7.2 m/s of approach speed. He commits to the line as the left foot plants. Only the outward drive of the right heel can hit. The launch carries the player 4.6 to 6.6 metres on open ground depending on speed, with up to 94 cm of lift. The kick has a 3.7 second cooldown.

He opens a hook on the last running stride and steps through each hit. Every third punch is an uppercut. The hips lead the shoulder and the free arm swings back for balance. The [boxing coaching manual](https://www.iba.sport/wp-content/uploads/2019/01/AIBA-Coach-Regulations-Manual_WEB_2019_01-1.pdf#page=46) informed the rotation through contact. Slipping behind him inside the room keeps him fighting barehanded. Leaving Black Mere triggers a return to the hilt before he resumes pursuit. He checks for standing room and routes around the calcite islands. If a route becomes blocked, he can resume fighting barehanded.

`RegentContact.cpp` sweeps the moving blade, thrown point or striking gauntlet against the moving player capsule. Each strike can push once and causes no damage. On open ground a cut pushes 33 cm, a thrust 43 cm, a slam 50 cm, a hip sweep 55 cm, either punch 85 cm and a thrown blade 3.8 metres. An uppercut also launches the player about 29 cm and briefly pitches the view up 12.5 degrees. The push follows the slope and stops at walls and drops.

Use `.\Play.cmd regentcheck 1080p fists` for a repeatable throw, hooks, uppercut, blind-side escape and sword retrieval. Add `night` for matching night shots or `film` to record frames and stereo sound. Check `REGENT_HURL` for hand speed during the backswing, change of direction, drive and release. `REGENT_UPPERCUT` measures lift, push and camera recovery. Use `.\Play.cmd regentcheck 1080p fists evade` to sidestep as the throwing arm comes forward. This checks that the sword misses the player, bites into the wall behind them and leaves a fracture. Run `.\Play.cmd regentcheck 1080p basin` to test clear throwing lanes from three positions and walk each route to the embedded sword. The review uses a fixed random seed. Normal play rolls a fresh sequence.

Add `sidestep` to the fists check to dodge the kick as the knee rises. Add `pitch` to capture the [throw at quarter speed](design/characters/BlackMerePitch.mp4) using 120 simulated frames per second played back at 30. Use `eyes` to record the [player's view of the impacts](design/characters/BlackMereFirstPerson.mp4) before switching to the side camera for retrieval. The normal fists check reports approach speed, contact, lift and horizontal travel in `REGENT_TEEP`.

He pursues the player across the surveyed cave network. At the exit the player used, he holds just inside the opening, turns to watch the player and attacks again within 5.3 metres. Moving beyond 12 metres from his post for 20 uninterrupted seconds sends him walking home to replant the sword and sit. Returning inside the cave during the walk draws him back into pursuit.

Run `.\Play.cmd regentcheck 1080p stance` for the [resting stance at the Ward](design/characters/BlackMereStance.png). Append `cart` or `cleft` for the other openings. Check `REGENT_STANCE` for sole clearance at rest and slipping or spinning of the supporting boot as the knight turns.

Run `.\Play.cmd regentcheck` or `.\Play.cmd regentcheck 1080p night` to interrupt the first stare, back into the pool during the draw and check seven attacks. This verifies both grips, the moving guard, both jumps, the charge speed, recoil and clearance at a low ceiling and the Ward passage. The `film` option in place of `night` records ten attacks at 30 Hz. The images are under `Saved/Dev/Valeregentcheck/Saved/Screenshots/WindowsEditor`. Use `.\Play.cmd regentcheck 1080p cart`, substituting `cleft` and `ward` for the other exits, to check a reversal, pursuit, another approach from outside, the wait and the walk home. The Cart Door test sidesteps the charge (`REGENT_DODGE PASS`). Raven's Cleft tests the shove against a temporary wall (`REGENT_WALL PASS`). All three should report `REGENT_CHECK PASS`, `REGENT_PIVOT PASS`, `REGENT_GUARD PASS`, `REGENT_PLANT PASS` and `REGENT_RETURN PASS`.

`Survey::Hollows()` holds the ten graded polylines in metres. The Cart Door, Raven’s Cleft and Ward Mouth join the main map at surface stations E97 S304, E141 S195 and E187 S327. The road, passages, pools and upper ground all coexist in the valley. `Survey::PortalMargin` cuts the same two-metre cells used for the terrain mesh. The scatter pass consumes the original seed sequence at those cells and omits the corresponding roots and collision.

`Hollows.cpp` samples the air between a continuous floor and an irregular rock ceiling, then extracts 20 m mesh tiles with a shared sample border. The rendered shell supplies triangle collision. The rock passage at Ward Mouth stays open from both sides. Large formations use the existing crag collision path. The hollow is unoccupied apart from the knight, his sword and a single portable oil lantern. Skylight falls off with distance under the roof. Pools in `Hollows.h` share their levels with `RiverWake.cpp`. Pool depth follows the floor. The upper route stays dry and the low crossing supports walking and splashes.

Black Mere spans 38.5 by 31.5 metres before local erosion. The three approaches flatten at the shoreline. `REGENT_FLOOR` in the basin check sweeps player and knight clearances on 48 bearings and rings at 5 and 10.5 metres, then sprints the knight back from the banks. Check `REGENT_PIN` for an accessible wall strike in the live encounter.

The limestone beds share a dip across the shell and outcrops. Ceiling joints guide the pendant clusters, and the upper pool has a joined column. See the [National Park Service guide to cave formations](https://www.nps.gov/grba/learn/nature/speleothems-cave-formations.htm) for the reference. Rebuild the rock material whenever either water table changes so the wet fringe matches the pool.

Use the workshop export below with `-- --vale ValeSpeleothem ValeMereLantern`. Import the six `ValeCrag` models named Bed, Talus, Organ, Candles, Curtain and Pendants, plus `ValeMereLantern`. Candles is the low stalagmite cluster. Rebuild the stone and water packages with [HollowsMaterials.py](../Tools/HollowsMaterials.py) using the rendering commandlet flags in its header.

Run `.\Play.cmd hollowwalk` for the open Ward passage, seams, floor, ceiling, water and two-way walking checks. Use `.\Play.cmd roam` for capsule sweeps against the rock instances. Run `.\Play.cmd hollows 1080p bench` and `.\Play.cmd hollows 1080p night` for matched views. The benchmark measures 360 frames per camera turn using wall time. Run `.\Tools\HollowsTour.ps1` from the project root to refresh the [interactive survey](design/Hollows.html) from those captures and the current survey stations.

## Light and weather

**N** cycles through Sunrise, Night and Overcast. The Sky setting saves separately from rain. Older profiles keep their previous hour. At sunrise the sun clears High Arch in the Market Bridge view. The upper edges of the mist catch gold while shaded walls receive cooler skylight. At night, lanterns light the doorways and a narrow band of reflected sky picks out the wet steps.

`SetSky` in [Grounds.cpp](../Source/BlackthornProject/Grounds.cpp) supplies the same `ToLight` vector to [M_Sky](../Tools/M_Sky.hlsl) and [M_Haar](../Tools/M_Haar.hlsl). The directional light shines in the opposite direction. The game updates the fog, rain, local lights and skylight capture with each switch. Three shadowed rectangular lights represent openings between roofs. Two shadowed spots illuminate gaps in the firs. Both groups fade at distance. Overcast uses the photographed cloud layer, a broad light source and cooler mist without a visible sun disc.

The project uses Virtual Shadow Maps with a directional resolution bias of 0.35 and four rays for both directional and local shadows. Small undergrowth and gutter clusters skip shadow casting. Their cull ranges are 44–64 m and 27–45 m respectively. The terrain and the placement pass share one 821 × 821 grid of heights. `Understory::FloorAt` interpolates across the same triangles as the ground so roots, foliage and riverbank stones meet the slope.

[M_Haar](../Tools/M_Haar.hlsl) integrates fog density across the visible chord of each mist bank. Scene depth clips the ray at walls, trees and terrain. Three scales of volume noise break up the banks. A blue vertex flag selects rising smoke over a few chimney pots. At street level the upper banks thin out so the cathedral entrance stays readable. Check the same mist from `Ledge`, `Arch` and `Saint` before changing density.

Two broad area lights return light from the forecourts to the deep west door and castle gate. [FirWind](../Tools/FirWind.hlsl) moves the free ends of needle sprays, fading out between 24 and 49 m. [LineWind](../Tools/LineWind.hlsl) moves the cloth below the pegs and fades between 28 and 61 m. The trunk and branch shadows stay cached. The 75 m cutoff in `Workshop.cpp` skips the vertex work beyond the fade.

The renderer uses 16× anisotropic filtering and software Lumen for indirect light and reflections. It traces reflections at half resolution and gathers indirect light on a 32-pixel grid. The ground-truth ambient occlusion settings apply to the fallback path. Landscape details such as low tufts skip distance-field lighting. The workshop scales detail distances to 55% for pines, ground cover and mossy rocks and 65% for repeated houses, crags, walls and turrets. The outer draw distances stay the same. The river shader skips fine wave bands when the pixel footprint grows larger than their visible pattern. The cliff collision mesh reuses one twelve-sided ring across all three crag variants. The Crown uses 19 instances of three baked stair modules over continuous collision.

`Play.cmd` loads game assets by path and skips the full asset registry scan and Python startup. Open the editor or run the import commands below for authoring. The workshop requests town meshes together before terrain generation and releases the extra references after registration. The survey, terrain and map compute independent rows in parallel, preserving road order and planting seeds. Interior meshes start loading within 32 m of the church and 40 m of the keep. The game releases those references 19 m beyond the respective starting distances. In editor builds the material requests also queue shader work on approach. On a direct jump the door finishes any outstanding work before the first interior view. The west ledge and gate passage belong to the valley. The executioner loads within 77 m of the west postern and leaves beyond 96 m. On approach within 16 m, the keep prepares one hidden section per frame with lights and collision off. Pressing **E** activates the assembled wings and completes any remaining ones. Retreating beyond 24 m before opening the gate releases the hidden sections. Leaving the forecourt after a visit releases the keep when the gate closes. Entering the nave starts loading the two figures shared by the crypt statues. Leaving the church releases those references.

A shared dynamic instance of `M_Inn` receives rain strength, sky and the last two footfalls. Rain ripples are visible on exposed wet paving and in shallow water. Footfall rings only run on water near the contact height. The covered Wynd passage leaves a drier strip beneath it. The weather setting is independent of the hour. **After rain** leaves wet paving. **Light rain** and **Downpour** draw 530 and 1,900 streaks respectively. The moving mesh wraps around the camera. Shelter affects the rain and sound. The walker generates wind, footfalls and rain audio at runtime.

[`M_Rain`](../Tools/M_Rain.hlsl) draws translucent streaks that test against scene depth. Keep the streaks out of reflection captures. Both wet stone and river ripples fade before the crest becomes smaller than a pixel.

## Rebuilding the Blender models

Run PowerShell from the repository root. Close any editor holding the packages you intend to replace. If C++ changed, build the editor target first as described in the [README](../README.md). The following variables are reused below.

```powershell
$ue = if ($env:UE59_ROOT) { $env:UE59_ROOT } else { "$env:ProgramFiles\Epic Games\UE_5.9" }
$editor = "$ue\Engine\Binaries\Win64\UnrealEditor-Cmd.exe"
$project = "$PWD\BlackthornProject.uproject"
$blender = "$env:ProgramFiles\Blender Foundation\Blender 5.3\blender.exe"
$workshop = "$PWD\Saved\Dev\Workshop"
```

### Export

[Asset credits](assets.md) list the modules and their outputs. This command rebuilds the Vale collection. To regenerate one module, append its Python module name, for example `-- --vale ValeHouses`. The exporter writes an editable scene per module and one intermediate `.btk` per model under `Saved/Dev/Workshop`. Save manual experiments elsewhere because a rebuild replaces the generated scene.

```powershell
& $blender --background --factory-startup --disable-autoexec --python-exit-code 1 --python .\Tools\Workshop.py -- --vale
if ($LASTEXITCODE -ne 0) { throw "Blender export failed" }
```

Each module returns a dictionary mapping asset names to lists of Blender objects. A `Vale` prefix selects the inn's BTK3 workflow. Model in metres with the origin documented by the module. Use the same transform for all parts of a single building. A tenement's origin is the foot of its street wall facing local +X. Both bridges run along local Y with the deck at zero.

- `Keep.Carving` sweeps sections and profiles, recalculates face normals and triangulates. Use real bevels on edges the player can approach.
- `Workshop.py` projects UVs in metres, aligns wood grain with the longest axis of a joined timber and traces 20 local rays per vertex out to 19 cm for visibility.
- A material label such as `32_122_117_108` stores a finish number followed by RGB tint. The importer preserves colour in vertex data, surface coordinates in UV0, and finish plus baked visibility in UV1. The separate `Line` slot is reserved for loose cloth. Rebuild `M_Line` before importing the two drying lines. To rebuild the freestanding lamps, run the workshop with `-- --lantern-only` and import `WyndLantern` after `M_Glass`.
- The importer separates faces meeting at more than 75° on houses, frontage details, the inn, the gallery and St Orra’s before calculating weighted normals and tangents. This keeps the light continuous across a bevel while preserving the sharp inside corner of a window reveal. It builds three detail levels for larger Vale assets and four for pines. House and paving reductions target 32% and 8.5% of the source triangles. The two `ValePave` modules and `ValeWyndSteps` also use Nanite with explicit tangents and UV interpolation disabled to preserve discrete finish IDs. Rebuild `M_Inn` with Nanite usage enabled before testing them. Street fittings and paving have separate culling ranges. Verify the transitions at eye level.

### Import

If an HLSL shader changed, rebuild its material before importing dependent meshes. The example updates the shared inn material. Other examples include `M_Moor`, `M_Haar`, `M_River`, `M_Glass` and `M_Sky`. Separate names with commas and no spaces. The material script imports missing texture assets. Reimport any changed source image into its existing Unreal texture.

```powershell
$author = @('-run=pythonscript', '-EnablePlugins=PythonScriptPlugin', '-nullrhi', '-unattended')
$env:BLACKTHORN_MATERIALS = 'M_Inn'
& $editor $project @author "-script=$PWD\Tools\materials.py"
$env:BLACKTHORN_MATERIALS = $null
if ($LASTEXITCODE -ne 0) { throw "Material build failed" }
```

Import the exported models with the compiled editor module. This example selects the Vale files currently in the staging folder. For a partial rebuild, set `BLACKTHORN_MODELS` to just the freshly exported names, for example `'ValeHouseA,ValeFaceA'`. An empty filter makes the importer read every BTK in the staging folder.

```powershell
$author = @('-run=pythonscript', '-EnablePlugins=PythonScriptPlugin', '-nullrhi', '-unattended')
$names = Get-ChildItem -LiteralPath $workshop -Filter 'Vale*.btk' -File
if (-not $names) { throw "No Vale exports found" }
$env:BLACKTHORN_MODELS = $names.BaseName -join ','
& $editor $project @author "-script=$PWD\Tools\ImportWorkshop.py"
$env:BLACKTHORN_MODELS = $null
if ($LASTEXITCODE -ne 0) { throw "Mesh import failed" }
```

Check `BLACKTHORN_BAKE` for the model name, face count, detail levels and `saved 1`. Check that the expected packages changed under `Content/Workshop` or `Content/Materials`. The runtime loads those packages directly.

### Inn, table and forest

The retained High Wynd house uses `-- --inn-only`. Its import filter is `MoonInn,InnDoor,InnGarden,InnRoof,InnStores,InnWalk`. Use `-- --ivy-only` and `BLACKTHORN_MODELS=WyndIvy` for the wall ivy. The BTK3 exporter keeps the leaf UVs drawn in [WyndGarden.py](../Tools/WyndGarden.py) and bakes visibility among the overlapping leaves. Finish 49 uses those coordinates for the midrib and veins.

The archived supper table uses `-- --supper-only` and `BLACKTHORN_MODELS=Supper`. Its BTK2 payload uses the colour channels for finish, variation and visibility. Blender produces `WyndTwill.png` and `OrchardSkin.png` during that export.

To rebuild the separate forest collection, restore any missing [source files](assets.md) first. The first command renders the branch texture. Skip it when the existing branch texture suffices. The second command also exports the original workshop models, including the inn. Use a targeted model filter on import.

```powershell
& $blender --background --factory-startup --disable-autoexec --python-exit-code 1 --python .\Tools\Conifers.py -- bake
& $blender --background --factory-startup --disable-autoexec --python-exit-code 1 --python .\Tools\Workshop.py
```

When changing the needle artwork, reimport `Saved/Dev/Silva/PineBranch.png` into its existing Unreal texture.

## Checks for a build

Run the offscreen inspection against the compiled editor module.

```powershell
.\Play.cmd inspect 1440p
```

Review the log and the frames together. The landmark check tests the landing and time of day. It cannot tell whether a doorway is buried or a tower has vanished behind the camera. The inspection uses disposable control settings.

| Evidence | Meaning |
| --- | --- |
| `BLACKTHORN_START PASS`, `BLACKTHORN_VISITS PASS` | The walker starts on Market Bridge and completes the camera visits. Inspect each `VALE_VIEW` entry for the corresponding landing. |
| `DUN_TEST PASS`, `DUN_INPUT` | All nine map labels work, valid ground is reachable, invalid sites are rejected and the map opens and closes. |
| `BLACKTHORN_JUMP PASS` | The character leaves the ground, reaches the expected height range and lands. |
| `DUN_SETTINGS PASS`, `DUN_LIGHTING PASS`, `BLACKTHORN_WEATHER PASS` | Keyboard, pointer, menu state and saved preferences agree with the active scene. |
| `VALE_WATER PASS` | The walker travels to the ford, enters on foot, jumps clear of the water, lands with one splash and returns to a dry bridge. Review `Ripples.png` and `Splash.png`. |
| `BLACKTHORN_KIT`, `VALE_PLOTS`, `BLACKTHORN_WOODS` | Compare asset and placement counts. Check for zero missing meshes and scan the log for failed material compilation. |

### Targeted checks

Run each command from the repository root. [Play.cmd](../Play.cmd) gives each check its own user directory and log. For example, the study writes `Saved/Logs/Valestudy.log` and puts its chart and screenshots under `Saved/Dev/Valestudy/Saved/Screenshots/WindowsEditor`. The names in [the review route](roadmap.md) match the camera studies.

```powershell
.\Play.cmd concepts 1440p
.\Play.cmd vesper
.\Play.cmd vespercheck 1440p
.\Play.cmd vespercheck 1440p night
.\Play.cmd vespercheck 900p film
.\Play.cmd cellarcheck 900p
.\Play.cmd cellarcheck 900p film
.\Play.cmd homes 1440p
.\Play.cmd church 1440p
.\Play.cmd church 1440p night
.\Play.cmd keep 1440p
.\Play.cmd keep 1440p night
.\Play.cmd film
.\Play.cmd study 1440p
.\Play.cmd walk
.\Play.cmd reverse
.\Play.cmd roam
.\Play.cmd audit 1440p
.\Play.cmd bench 1440p
.\Play.cmd turns
```

### Vesper Close

Choose **Vesper Close** on the map or run `Play.cmd vesper`. Press **E** at any of the 43 house doors and walk in. Eleven have an upstairs. The laundress lives just east of the crossing. Southwest, the ragpicker keeps two pallets upstairs. Follow the southeast lane past the smokehouse to the outer houses. Look for a low copper lantern on the right jamb, about 65 m southeast of the map landing. The prompt reads **Open the Ripper's door**.

[Burgh.cpp](../Source/BlackthornProject/Burgh.cpp) keeps the original four addresses and fits another 39 to the tenement plots. Each physical leaf has its own index. The plan describes the shell and trade, while the household number varies the arrangement of work, sleeping and storage space. [WyndRooms.cpp](../Source/BlackthornProject/WyndRooms.cpp) streams the household kit on approach and builds only the occupied interior. Opening another door releases the previous room.

[UVesperStreet](../Source/BlackthornProject/VesperStalker.cpp) checks sightlines and escape routes at corners ahead of and behind the player. After one or two sightings ahead, he favors a spot you can see by turning around. Listen for two hard heels clicking against stone as he settles, the second a little heavier. Each heel strike leads the softer slap of the leather sole. The street walls reflect the clicks, while the floorboards muffle them in the cellar. If you keep moving away, he allows 3.6 seconds to turn before he can abandon an exposed spot behind you. Both eyes track the camera independently on the daylight and night faces.

He keeps his feet 29 cm behind the corner in the player's view, with 7 cm of extra travel to keep his eyes visible during a sidestep. He holds his position as you watch or take a few steps toward him. Closing to 6.5 m of him or his corner makes him duck back. Above walking speed the check also covers 0.42 seconds of the extra ground gained along your approach. A direct sprint brings the threshold to 8.6 m and a gallop to about 9 m. After a retreat he waits 2.2–3.8 seconds before seeking another corner. If you pass him and he slips away unseen, he waits 1–1.7 seconds before searching again.

Add `-VesperStreetCheck` to the Unreal cellar check to test an approach from the crossing. Use the default sprint, add `-VesperWalkCheck` to walk or `-VesperRideCheck` to ride. Inspect the `StreetHold`, `StreetNear`, `StreetDuck` and `StreetHidden` captures and check for `VESPER_STREET PASS`.

Add `-VesperRearCheck` to start with two prior sightings ahead, turn toward his next corner and check each pupil during a sidestep. Compare `StreetEyes` and `StreetTrack` by day and with `-AuditNight`. For a four-second take at 60 Hz, use `-VesperTurnFilm -DeterministicAudio -AudioCallbackBufferFrameSize=400` with sound enabled. Pair `Turn000` through `Turn119` at 30 fps with `BouncedWavFiles/Turn.wav`.

Within 18 m of the Ripper’s sill he returns home. Street sightings resume beyond 23 m. Indoors the upright Watchman tracks the camera with his eyes. Before the basement visit a turn can start only after he has been out of sight for 105 ms. Once started, the two footfalls finish even if the player looks back.

In the bare room, face the near end of the hatch and look down. Press **E** from about a metre away. The paired leaves rise on iron pivots. Walk down 18 treads and turn into the 8.03 × 7.32 m workshop. The Ripper waits through the descent and landing. Once the player rounds the wall into the main aisle and the Ripper is out of sight, he pushes the street door shut on the way to the window, shuts both oak blinds and steps to the head of the stairs. If the player doubles back immediately, he finishes behind the stair wall. The blinds stay shut through changes of sky. For the rest of the visit he smiles and tracks the player in full view, turning in place like the Executioner. Face the front door and press **E** to open it toward the street.

Run `Play.cmd vespercheck` for `VESPER_REVIEW PASS 43 doors` and `WYND_CHART PASS`. The check walks through every entrance and back, climbs each loft both ways and leaves the last house by map. Compare `Home10` through `Home52` under both skies. The optional film covers the first four entrances.

Run `Play.cmd cellarcheck` for `CELLAR_REVIEW PASS`. It starts at the Vesper crossing, catches a street sighting, then cuts to the lane at the house. The rest of the approach, door, pivot, hatch, descent and return use normal movement and interaction. Check the `Cellar` screenshots and listen to `BouncedWavFiles/Cellar.wav` in the review’s Saved directory. Listen for six muffled strides with occasional creaking boards, the street door closing mid-run, two shutter impacts and two slower steps to the hatch. Timing and weight vary by visit. Pass `-VesperStepSeed=24309` directly to Unreal to repeat a take, or add `-CellarRush` to the cellar check to test an immediate sprint back upstairs.

The optional film keeps the lighting constant and records 25 seconds from entry through reopening the front door. Encode it with Blender using `--python Tools/WyndReel.py -- --cellar`. The output is `Saved/Dev/Valecellarcheck/Saved/VesperCellar.mp4`.

### Church and keep

**St Orra's** opens from the west steps. Face the doors and press **E**. Walk through the oak screen and turn right at the compass for the crypt. The church check uses both doors, backs out, walks both flights in each direction and times a full turn in each room. Look for `ORRA_CHECK PASS`, both `ORRA_STAIR PASS` lines and the `ORRA_PAN` timings. The second run replaces the first set of captures.

The map pin stops short of the steps. The nave begins 10.45 m behind the west doors at 83.35 m elevation. `Orra::ToWorld` aligns the nave and crypt with the exterior. Compare `Latch`, `Opening` and `Open` from the same spot, then `WestIn`, `ScreenIn`, `NarthexIn` and the return views. The `ORRA_DOOR PASS` checks cover the moving panels, free movement, reversing and closure. Rebuild `ValeCathedral` for the vestibule, both west leaves and the attached stonework.

Rebuild the interior with `M_Orra` and the Blender modules `ValeSanctuary`, `ValeRites`, `ValeProcession` and `ValeSepulchre`. The stair treads and their shader use a 1/3 m run. Match the two 54-tread flights and the turn to `Orra::Stair` and the collision ramps in `Orra.cpp`. The stair descends 18 m, first under the transept, then back beneath the nave. The terrain opening in `Valley.cpp` ends inside the transept wall.

#### Keep review

**The Keep** lands in the forecourt. Face the oak doors, press **E** and walk through the [gatehouse](views/KeepGatehouse.png). The [room tour](design/Keep.html) and [plans](design/KeepPlans.html) follow the three levels. The low vestibule opens beneath the great roof at the second transverse arch. The throne faces the gate. At the dais, the west arch leads to the kitchen wing and the east arch to council. The public stair on the right of the entrance rises to the gallery. Follow it south to the banquet over the gate or north across the bridge to the private chambers.

Pass around the carved screen to the left of the gate to find the dungeon stair. The two ward gates stand on either side of a service crossing. Go straight across to the wine vault and tithe store. To reach the Executioner, turn right at the foot of the stair and left through the next side arch. Turn left again in the registry lobby and follow the openings to the west. Turn right at the property counter and follow the narrow vaulted passage to daylight. Both sides of the platform lead to the chain overlook. Return by the same passage.

The two straight flights have 54 treads over an 18 m run with a 9 m rise. Keep the ramps in `Keep.cpp`, the wear in `M_Keep.hlsl` and the treads in `ValeTurnpike.py` aligned. Two private turnpike stairs also connect the great hall with the lodgings. Walk through either side arch near the throne and turn towards the rear wall of the keep. Each stair winds up 55 steps around a central shaft. [Turnpike.h](../Source/BlackthornProject/Turnpike.h) and [ValeVise.py](../Tools/ValeVise.py) share the two 60° landings, 30 steps per turn, and the same rise. [Turnpike.cpp](../Source/BlackthornProject/Turnpike.cpp) builds a continuous collision surface under the treads. The model stays visible across the floor transition.

The hall starts 10.60 m inside the gate at world (236.60, −167, 130) m. The throne and the public aisle are on this level. At 139 m the gallery encloses a 33 × 12 m opening from local X = 12 to X = 45. Y = ±6 m marks the inner edge of each side gallery. The short north bridge occupies X = 45–48 and the banquet floor X = 0–12. The highest gable is 30.46 m above the gate floor inside a 30.80 m roof soffit. The dungeon opens through the [west postern](views/KeepWestWard.png) at (257.60, −205.60, 121) m. The platform stands 48 cm above the flags. The rock drops outside the curtain, preserving the pack road and the paved service close. The burial shelf sits below the platform. The Crown stair remains on the other side of the keep.

Look up from the platform at the [projecting gallery](views/KeepGallery.png), then check the [west face](views/KeepWestReturn.png) from the end of the cart road at (255, −246, 128) m. The [gatehouse](views/KeepGatehouse.png), the postern and this overlook share the valley’s survey coordinates.

From the [dungeon arch](views/KeepPostern.png), the platform should frame the Executioner against the hills beyond the ravine. Compare the [daylight](views/KeepCliffCourt.png) and [moonlit](views/KeepCliffNight.png) views from the left of the steps. Check the [block](views/KeepBlock.png) at close range for reflections and contact shadows. Look down past the [middle chain](views/KeepBoneField.png) to see the dumping ground. The [detail view](views/KeepOssuary.png) narrows the field of view to 36 degrees from the same position. Compare the same angle [by moonlight](views/KeepOssuaryNight.png). The [closer study](views/KeepShale.png) uses a 15 degree field of view. The shelf is scenery below the walkable court. The collision stops the player at the chains.

Look back at the gate from the steps to see the [candle shrine](views/KeepShrine.png) and the [open ledger](views/KeepLedger.png). The [effects shelf](views/KeepEffects.png) faces the wall-side path. The [raven](views/KeepRaven.png) sits on the outer pier. The [Executioner rig](design/characters/CourtWatch.blend) has a six-second standing loop. Its four eyelid bones close over the eyes twice in Blender. In play, `CourtWatch.cpp` samples the first blink from frames 52 through 61 (counting from zero) at irregular intervals while the eyeballs track continuously. Run the game to see [the procedural turns and gaze](design/characters/CourtWatch.mp4). The camera position drives [each eye](views/KeepGaze.png) separately. The torso follows, then the feet pivot one at a time. The figure stands at world (258.22, −213.60, 121.48) m. Use `BlackKeep::FromStage` for stage-local review cameras. Keep the movement box and rest position in sync. The cliff court shares the dungeon storey. It uses the valley sky and weather. Use `-YardStudy` with the keep review for just the cliff cameras and exit, skipping the walk and timings.

Rebuild the interior modules with Blender and the [workshop](assets.md#the-keep), then import the resulting BTK files with `BLACKTHORN_MODELS` set to the corresponding package names. For a complete house pass, select the following modules after `--vale`.

```text
ValeKeep ValeFeast ValeGrandHall ValeGrandGallery ValeRoyalScreen ValeTurnpike ValeVise ValeAudience ValeSeat ValeGaol ValeHouseholdKeep ValeChambers ValeTurrets ValeUndercroft ValeYardCourt ValeCliffWork ValeOssuary ValeHeadsman
```

Keep the previous material available while rebuilding. Run the editor with `-game -nullrhi -DunInspect -ValeKeep -KeepPatrol -KeepPlan -UseFixedTimeStep -FPS=60` and a dedicated user directory. This saves `Saved/KeepPlan.csv` below that directory. After the Blender exports, run `Tools/KeepContacts.py`, then `Tools/KeepWear.py <path-to-KeepPlan.csv>` with Blender’s bundled Python. Rebuild `M_Keep` using `Tools/materials.py`. The [stone, board and cloth finishes](../Tools/M_Keep.hlsl) use the floor channels, traffic through doorways, heat from the hearths and splash height.

Run [KeepScans.py](../Tools/KeepScans.py) once to stage the high resolution source maps when rebuilding from scratch. Selecting `M_Keep` in `BLACKTHORN_MATERIALS` builds both the static material and `M_KeepStandard`. Only the instanced pier standards need vertex motion. Check the previous and current positions with `-ValeKeep -KeepCloth -UseFixedTimeStep -FPS=60` on a rendered run. The 72 frames from `Silk000` to `Silk071` play at 15 fps. Check that the rod stays fixed and the fringe and stitches travel with the cloth. Run Blender with `--background --factory-startup --disable-autoexec --python Tools/KeepReel.py -- <run-directory>` to rebuild the [tour clip](design/keep/Standards.mp4).

The two passes with `-KeepStudy` and two with `-KeepApproach` feed [KeepTour.ps1](../Tools/KeepTour.ps1). Run at 1920 × 1080 using separate `-UserDir` folders under `Saved/Dev/Yard`. Name the folders `KeepDay`, `KeepNight`, `CastleProspect` and `NightProspect`, respectively. Add `-AuditNight` to each night run. Inspect the [west spur](views/KeepWestSpur.png) against the [gate and tower skyline](views/KeepWestSkyline.png). The exterior survey cameras are for review only.

Importing the Executioner binds the adjacent BTR file to the static source and saves the three figure packages. For a twelve-second review of the blink, head tracking and foot placement, run the following commands with the paths defined above.

```powershell
& $editor $project -game -windowed -ResX=1600 -ResY=900 -NoScreenMessages -DeterministicAudio -AudioCallbackBufferFrameSize=400 -DisablePython -NoVSync -RenderOffscreen -DunInspect -Valekeep -GuardStudy -UseFixedTimeStep -FPS=60 -ForceRes -unattended "-UserDir=$PWD\Saved\Dev\Yard\Watch"
& $blender -b --factory-startup --python-exit-code 1 -P Tools/Figures/Reel.py -- --guard --audio
```

Repeat the editor command with `-GuardReverse` alongside `-GuardStudy` and a separate output directory to check the opposite pivot. Inspect the boot buckles and apron hem as his heading crosses 180° in each direction. The right foot rests farther back. Keep the two sole centres in `M_Keep.hlsl` aligned with the sculpt if that stance changes. The keep review logs `KEEP_STANCE FAIL` if a hip or ankle turns more than 50° relative to its parent or an ankle misses its target by more than 0.1 mm.

For the [sprint and reversal study](design/characters/CourtSprint.mp4), add `-GuardSprint` to the same editor command, change the last directory from `Watch` to `TurnRun` and encode with `--guard --sprint --audio`. The camera walks partway around the platform, sprints past his back, stops and repeats from the other side. The Executioner transfers his weight before lifting each boot. A pair of steps takes 1.06 seconds and turns him at most 52°. With both boots planted he chooses the shorter way to face the player again. Check that the signed `KEEP_PIVOT` delta reverses after each overtake. In `KEEP_GAZE`, the left and right lift values should never be positive together. Gaze error rises as the player passes out of sight and falls once he catches up.

Watch the free hand counterbalance the step and the loaded wrist settle after the elbow. In `KEEP_ARMS`, three damped springs carry chest rotation and foot lift through the shoulder, elbow and wrist. A fourth tracks the dip of the hips as each boot lands. The glove and the entire prop share `HandR`. The in-game shoulder and wrist keep the low corner against the flat stage while the hand stays closed. In `KEEP_DRAG`, check for a stationary contact during breathing, a lag that changes sign on reversals and a height near 0.035 cm. The `DragPoint` material parameter moves the contact shadow with that corner. Check the pins on the moving bracers and look for contact at the belt during reversals. The `Regalia` camera shows the [weathered metal and leather](views/KeepRegalia.png) at close range. After changing the paint, export `ValeHeadsman` before rebuilding `M_Keep` so the Blender and Unreal materials use the same `CourtPatina.png`.

For the sound pass check `KEEP_SCRAPE` against `KEEP_DRAG`. Motion below 8 cm/s falls quiet. Each plank crossing adds a short wooden knock. The stereo mix comes from the Unreal mixer. After the orbit, `Scoring.png` shows the [marks on the boards](views/KeepScoring.png). The marks live in a 1024² greyscale texture over a 2.56 m square on the stage. Repeated passes strengthen the same narrow cut.

Use `-ValeKeep -KeepApproach` for the shorter gate check. It presses **E** and **W** together, tests the gap between the moving leaves and reverses the walk during closure. Check `KEEP_GATE PASS`, the per-section `KEEP_PREPARE` times and `KEEP_LOAD` for the work left on interaction.

The keep check walks both main wings, all eight tower entries, both sets of lodgings, the cells, stores and the outside platform before returning through the gate. Use `-ValeKeep -KeepPatrol -nullrhi` for movement alone, `-ValeKeep -KeepStudy` for cameras and `-KeepTiming` to include four timed pans during the camera pass. Add `-AuditNight` under the same exposure settings. Look for four `KEEP_STAIR PASS` and four `KEEP_VISE PASS` lines, `KEEP_CHECK PASS`, four `KEEP_PAN` timings and `KEEP_LOAD`. Run day and night separately and preserve the first captures before running the second. The gate leaves use `ValeKeep` and the interior uses the [keep modules](assets.md#the-keep). After moving furniture, regenerate the plan, rebake `KeepContacts` and `KeepWear`, and rebuild `M_Keep`.

- **Homes** opens each door once, checks that the player stays still, walks both ways and re-enters before checking map travel under heavy rain. Look for `WYND_HOMES PASS 53 doors` and `WYND_CHART PASS`. Each `WYND_LOAD` measures room assembly in milliseconds. Compare `Home00Open31`, `Home00Open47` and `Home00Open66` to see the inn door swing from the same camera position. After 40 warm-up frames in the Moon Inn, `WYND_PAN` reports mean and 95th percentile frame times over a full 360-frame turn. Compare the matching Day and Night captures, then check Window, Walk and Latch at eye level.
- **Concepts** runs the first twelve study views. The final four match the [paintings](design/README.md) under overcast skies. Look for `WyndHaar`, `MarketHaar`, `CrownHaar` and `LedgeHaar`.
- **Film** saves 420 PNGs at 1080p using normal movement input and scripted camera turns. Each location gets 36 settling frames and 210 frames of motion at a fixed 60 Hz. Play the saved frames at 30 FPS for [14 seconds of footage](views/GreywaterWalk.mp4). This capture does not measure performance.
- **Study** visits the 43 fixed views and exits after the chart. Use `inspect` for the input tests as well. The full run writes a separate `LightingCheck.png` during its lighting check.
- **Walk** follows the main survey stations on foot, including both bridges. It restarts at the stair junction for the Crown and at the start of disconnected runs of lanes, cart tracks, closes, trails and the ledge. **Reverse** repeats the test in the other direction. Both follow route centerlines and stop three metres inside the map boundary. A failed leg stays failed even when the test resumes from the next point. Check both `VALE_CIRCUIT PASS` and `VALE_WALK PASS`. For a failure, inspect `VALE_LEG FAIL`, `VALE_OBSTACLE` and `VALE_UNDERFOOT`.
- **Roam** sweeps the player capsule through representative instances of 12 rock models. Look for `ROCK_PROBE PASS`. It then jumps from Market Bridge, High Arch and a churchyard wall, retreats from partial fog, then tests all four edges. Inspect the `VALE_VAULT`, `VALE_RETREAT`, `VALE_MIST` and `VALE_ROAM` records. The map is opened on the east crossing and the minimap hidden on the north crossing. The final Market Bridge run checks walking and sprint speeds, immediate stopping, jump height, descent, crouching, slide distance, eye height and immediate direction reversal on both slide cancels. It runs the offline audio mixer, checks all three movement gains and verifies that held movement continues without a pause after a slide. Releasing all keys must still stop the walker at the end.
- **Audit** captures the [review route](../Tools/ReviewRoute.txt) using actual character movement. For a direct offscreen Unreal invocation, add `-AuditNight` or `-AuditOvercast` to `-DunInspect -Valeaudit` to change the light. Each row gives a name, north and east coordinates in metres, yaw and pitch in degrees, and forward input duration in frames. An optional final number supplies a starting height in metres for tracing elevated stairs. Each shot starts from a traced floor and settles before the input. Inspect the resulting frames for placement quality.
- **Outlying paths** uses `"-AuditRoute=Tools/OutlyingRoute.txt"` with the same audit flags. Compare `NorthPass` against the sky for rectangular needles, `EastFields` for a clear track between the kiln and the gate, and `Kirkyard` for growth under the markers. Turn back at `ChapelHill` for the light on the sill.
- To check reflections in motion, add `-AuditNight -AuditDownpour -AuditFrames=80 "-AuditRoute=Tools/StormRoute.txt"`. The route is relative to the project root. Each stop records 1–300 consecutive frames, defaulting to one.
- **Bench** measures five 360-degree pans. It visits High Wynd at night, Market Bridge at sunrise, the Crown at night, The Ledge at sunrise and Fir Wood at sunrise. After 120 warm-up frames per camera it records 360 wall-clock intervals and prints mean, 95th and 99th percentile frame times in `VALE_BENCH`. The fixed step controls the simulation. Compare wall-clock times on the same hardware, resolution and cache state. `VALE_LOAD` measures world assembly including asset loads. Unreal's `LogLoad` covers broader startup work.

### Outfield rendering

Build `M_Sward`, `M_Branch` and `M_Moor` before importing the plants. The `ValeUnderwood` module bakes local visibility for the grass, heather, bracken, whin and foxgloves. These patches use four mesh levels and a dedicated two-sided material. Debris, roots and timber still use `M_Inn`. Distant firs beyond 575 metres on either survey axis keep the same silhouettes without wind or dynamic shadows.

Use `--vale ValeCrofts` for the additional houses and drying bays. A game review with `-AuditCrofts` prints a road camera for each farmhouse under `VALE_CROFT`. Copy the fields following that tag into an audit route to check individual doors. Use `--vale ValeCrags` for the outcrops, shelves and rockfall. For just the small ledges and rockfall, set `BLACKTHORN_SHELVES_ONLY=1` for the export process.

### High Wynd performance comparison

Run `.\Play.cmd turns` at 1080p with no other Unreal sessions rendering. It records wall-clock frame times at Market Bridge and feeds synthetic horizontal counts through the controller. After settling, each phase records 360 frames. The phases are stationary, slow (1� per frame), fast (10� per frame), then slow and fast again. Compare the requested rotation (`deg`) with the observed rotation (`delta`) in the CSV named by `VALE_TURNS`. Game, render, RHI and GPU times overlap and may refer to different frames. Compare their distributions separately. This offscreen test excludes physical mouse polling and display latency.

One warm run per build using `.\Play.cmd bench 1440p` on an RTX 4060 and Core Ultra 9 285K. The first run used revision `6e43ec6`. Each run used the editor game executable with no other captures running. Times are milliseconds per frame. Lower values are faster.

| Camera | Previous mean | Updated mean | Previous 95th percentile | Updated 95th percentile |
| --- | ---: | ---: | ---: | ---: |
| High Wynd | 12.92 | 13.94 | 18.21 | 18.52 |
| Market Bridge | 12.90 | 14.11 | 23.46 | 23.18 |
| Crown | 11.54 | 13.04 | 14.75 | 16.29 |
| The Ledge | 9.62 | 10.53 | 13.39 | 13.22 |
| Fir Wood | 16.31 | 16.44 | 26.64 | 22.57 |

Mean frame time across the five pans rose from 12.66 to 13.61 ms. The 95th percentile still exceeds the 16.67 ms budget for 60 fps at High Wynd, Market Bridge and Fir Wood. The final settings reduce near-field occlusion resolution and reserve dedicated reflection rays for smoother surfaces. Check the wet steps and fine window recesses before lowering them further.

World assembly rose from 1.66 to 2.02 seconds for 207,498 and 221,776 instances respectively. Engine initialization including the map rose from 9.04 to 9.49 seconds. A cold shader or mesh cache can cost considerably more.
