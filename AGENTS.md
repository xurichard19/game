# Blackthorn Project

The current region is Greywater Vale. Use the [approved Gothic concepts](docs/design/README.md) for composition and atmosphere, the [region map](docs/design/Greywater-Gothic.html) for sightlines and the [review route](docs/roadmap.md) for camera checks. The brief is a deserted, recently inhabited Scottish burgh. Follow [Under the bells](docs/design/README.md#under-the-bells) for the current mood. Reserve elaborate stonework for the keep and church. In the lower burgh use patched openings, salvaged boards and sparse lamps. Follow splash zones and runoff with dark mould, leaving dry stone visible. Keep the wet steps legible at night. Keep the outdoor walk open and preserve the sightlines from both bridges.

## Editing the world

- Work from the project root. Unreal 5.9 starts on Entry. Press Play to generate the level. The source of truth for routes and grades is `Source/BlackthornProject/Survey.cpp`.
- Use metres. Survey stations are east, south and height from the north-west corner. World metres are `(500 - south, east - 500, height)`. Use `Survey::ToUV` and `Survey::FromUV` for the chart. Convert to Unreal centimetres once at the engine boundary.
- Change landmark placement, walkable surfaces, obstruction volumes and map landing points together. Keep visual paving separate from continuous collision. Test both ends of every stair and bridge.
- Keep scattered content reproducible with local seeds. Use the local triangle from `Understory::FloorAt` for small props. Align them with the slope. Reserve the walking corridors and building plots before planting.
- Run `.\Play.cmd concepts 1440p` for a quick comparison of `Market`, `Wynd`, `Crown` and `Ledge` with the paintings. Check the cathedral silhouette between `RockPass` and `Rim` in the audit. Keep the Crown loop and eastern Fir Wood trail open.
- Compare `WestRidge`, `NorthPass` and `SouthCroft` at the same camera settings before changing horizon density. Keep the outer grid in `Valley.cpp` aligned with `Landscape.cpp`.
- After regrading, use `.\Play.cmd audit` for the eye-level approaches in `Tools/ReviewRoute.txt`. Keep the first three poses for comparison. Run `.\Play.cmd roam` after changing bridge, wall or edge collision, movement or travel. Check that retreating from the mist leaves the player on the same road.
- For the river, check `VALE_WATER PASS` and inspect the moving surface. Keep the submerged shelf, contact height, shader inputs and bank planting in sync. Bridges must stay dry.

## Authoring assets

1. Start with the silhouette from the player's route. Check it against the skyline and then at arm's length. The keep has a solid split crown, the cathedral has three openwork spires, and the upper floors of High Wynd project over the steps.
2. Follow `Tools/MoonInn.py` and `Tools/ValeHouses.py`. Model the depth of openings, coping, joints and eaves. Bevel light-catching edges, vary wear where water and feet reach, and align grain along each timber. Keep sparse highlights on wet surfaces and duller patches on sheltered stone.
3. Use named Blender modules, shared origins, a fixed seed and the BTK3 finish convention. Check winding, finite coordinates, UV area, seams and scale. Bake visibility offline. Put distant silhouettes in the permanent mesh and small fittings in separate cullable instances.
4. Rebuild the changed assets and include their corresponding Unreal packages. Keep `Saved`, `Intermediate`, `Binaries` and `DerivedDataCache` local. Record third-party sources and licences in [asset credits](docs/assets.md). Use the existing free assets first.
5. Follow the [build and review steps](docs/architecture.md). Compare matching Unreal captures by day and night. Check transitions in motion, inspect the log for failures and compare load and frame times. Report which tests ran and any visible issues.
