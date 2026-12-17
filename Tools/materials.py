"""Rebuild the estate materials with UE's Python commandlet."""
import unreal as ue
import os
from pathlib import Path

ROOT = Path(__file__).parent
edit = ue.MaterialEditingLibrary
mp = ue.MaterialProperty
kind = ue.CustomMaterialOutputType
assets = ue.EditorAssetLibrary


def surface(name):
    """Import original artwork with mipmaps for distant surfaces."""
    path = "/Game/Surfaces/" + name
    if not assets.does_asset_exist(path):
        task = ue.AssetImportTask()
        task.filename = str(ROOT / "Surfaces" / (name + ".png"))
        task.destination_path = "/Game/Surfaces"
        task.automated = True
        task.save = True
        ue.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
    texture = assets.load_asset(path)
    assert texture, path
    texture.set_editor_property("srgb", True)
    texture.set_editor_property("power_of_two_mode", ue.TexturePowerOfTwoSetting.STRETCH_TO_POWER_OF_TWO)
    texture.set_editor_property("mip_gen_settings", ue.TextureMipGenSettings.TMGS_FROM_TEXTURE_GROUP)
    assets.save_loaded_asset(texture)
    return texture


images = {"SkyMap": surface("Overcast"), "Atlas": surface("Estate"), "Leaves": surface("Boxwood")}
scans = {}
for region, ref in (("Rock","dark_rock_02"), ("Blocks","mossy_stone_wall"), ("Setts","mossy_cobblestone"),
                    ("Turf","sparse_grass"), ("Track","grass_path_2"), ("Storm","overcast_soil_puresky"),
                    ("Fell","aerial_grass_rock"), ("Grit","rocky_trail"),
                    ("Rubble","castle_wall_slates"), ("Strata","rock_face_03"), ("Beam","dark_wooden_planks")):
    resolution = "_4k" if region in ("Rubble","Strata","Beam") else "_2k"
    for component in ([""] if region == "Storm" else ["diff","nor_dx","arm"]):
        key = region + {"diff":"Color","nor_dx":"Normal","arm":"ARM","":""}[component]
        filename = ref + ("_" + component + resolution if component else "")
        scans[key] = (filename, component in ("nor_dx","arm"))
scans["RubbleHeight"] = ("castle_wall_slates_disp_4k",True)


FOREST = ROOT.parent / "Saved" / "Dev" / "ForestSources"
for region, ref in (("Litter","forest_leaves_02"),("Lime","worn_cracked_plaster"),("Oak","dark_wooden_planks"),
                    ("Slate","roof_slates_02"),("Lichen","mossy_rock")):
    for suffix,field in (("diffuse" if region=="Litter" else "diff","Color"),("nor_dx","Normal"),("arm","ARM")):
        scans[region+field]=(ref+"_"+suffix+"_2k",field!="Color")


def import_scans():
    for key, (name, linear) in scans.items():
        path = "/Game/Scans/" + name
        if not assets.does_asset_exist(path):
            task = ue.AssetImportTask()
            folder=FOREST if key.startswith(("Litter","Lime","Oak","Slate","Lichen")) else FOREST.parent/"AssetCheck"
            task.filename = str(folder / (name + ".jpg"))
            task.destination_path = "/Game/Scans"
            task.automated = True
            task.save = False
            ue.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
        texture = assets.load_asset(path)
        assert texture, path
        texture.set_editor_property("compression_settings", ue.TextureCompressionSettings.TC_MASKS if linear else ue.TextureCompressionSettings.TC_DEFAULT)
        texture.set_editor_property("srgb", not linear)
        texture.set_editor_property("never_stream", key=="Storm")
        if key == "Storm":
            texture.set_editor_property("max_texture_size", 4096)
        assets.save_loaded_asset(texture)
        images[key] = texture


import_scans()


def river_volume(mat):
    # Single Layer Water integrates light over the refracted path to the
    # actual bed. Coefficients are per centimetre, in linear RGB.
    volume = edit.create_material_expression(mat, ue.MaterialExpressionSingleLayerWaterMaterialOutput, -220, -630)
    for i, (pin, rgb) in enumerate((
        ("ScatteringCoefficients", (.00082, .00163, .00160)),
        ("AbsorptionCoefficients", (.018, .0104, .010)),
    )):
        coefficient = edit.create_material_expression(mat, ue.MaterialExpressionConstant3Vector, -580, -800+i*185)
        coefficient.set_editor_property("constant", ue.LinearColor(*rgb, 1.))
        assert edit.connect_material_expressions(coefficient, "", volume, pin), pin
    phase = edit.create_material_expression(mat, ue.MaterialExpressionConstant, -580, -430)
    phase.set_editor_property("r", .26)
    assert edit.connect_material_expressions(phase, "", volume, "PhaseG")
    refraction = edit.create_material_expression(mat, ue.MaterialExpressionConstant, -260, -290)
    refraction.set_editor_property("r", 1.054)
    assert edit.connect_material_property(refraction, "", mp.MP_REFRACTION)
    mat.set_editor_property("shading_model", ue.MaterialShadingModel.MSM_SINGLE_LAYER_WATER)
    mat.set_editor_property("refraction_method", ue.RefractionMode.RM_PIXEL_NORMAL_OFFSET)


def build(name, inputs, extra=(), unlit=False, code=None, masked=False, tangent=False):
    selection=os.getenv("BLACKTHORN_MATERIALS")
    if selection and name not in selection.split(",") and not (name=="M_KeepStandard" and "M_Keep" in selection.split(",")):
        return
    path = "/Game/Materials/" + name
    if assets.does_asset_exist(path):
        mat = assets.load_asset(path)
        edit.delete_all_material_expressions(mat)
    else:
        mat = ue.AssetToolsHelpers.get_asset_tools().create_asset(
            name, "/Game/Materials", ue.Material, ue.MaterialFactoryNew())
    mat.set_editor_property("two_sided", name != "M_Haar")
    if name=="M_WyndFlame":
        mat.set_editor_property("blend_mode", ue.BlendMode.BLEND_ADDITIVE)
        mat.set_editor_property("translucency_pass", ue.MaterialTranslucencyPass.MTP_BEFORE_DOF)
    if name in ("M_Haar","M_Rain"):
        # Only mist clips its own ray. Rain depth-tests against the street
        # without writing moving foreground triangles into the opaque depth.
        mat.set_editor_property("blend_mode", ue.BlendMode.BLEND_TRANSLUCENT)
        mat.set_editor_property("disable_depth_test", name=="M_Haar")
        mat.set_editor_property("use_translucency_vertex_fog", name=="M_Rain")
        mat.set_editor_property("translucency_pass", ue.MaterialTranslucencyPass.MTP_BEFORE_DOF)
    if unlit:
        mat.set_editor_property("shading_model", ue.MaterialShadingModel.MSM_UNLIT)
    elif name == "M_Leaves" or masked:
        mat.set_editor_property("blend_mode", ue.BlendMode.BLEND_MASKED)
        mat.set_editor_property("opacity_mask_clip_value", .28 if name=="M_Branch" else .44)
        mat.set_editor_property("tangent_space_normal", tangent)
    else:
        mat.set_editor_property("tangent_space_normal", tangent)
    if name == "M_River":
        river_volume(mat)
    if not unlit or name=="M_Glass":
        edit.set_base_material_usage(mat,ue.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
    if name in ("M_Figures","M_Keep"):
        edit.set_base_material_usage(mat,ue.MaterialUsage.MATUSAGE_SKELETAL_MESH)
    if name=="M_Inn":
        edit.set_base_material_usage(mat,ue.MaterialUsage.MATUSAGE_NANITE)
    if name == "M_Sky":
        mat.set_editor_property("is_sky", True)
    shader = edit.create_material_expression(mat, ue.MaterialExpressionCustom, -450, 0)
    shader.set_editor_property("description", name)
    shader.set_editor_property("code", code or (ROOT / (name + ".hlsl")).read_text())
    shader.set_editor_property("output_type", kind.CMOT_FLOAT3)
    sockets = []
    for label in inputs:
        socket = ue.CustomInput()
        socket.set_editor_property("input_name", label)
        sockets.append(socket)
    shader.set_editor_property("inputs", sockets)
    outputs = []
    for label, size, _ in extra:
        result = ue.CustomOutput()
        result.set_editor_property("output_name", label)
        result.set_editor_property("output_type", size)
        outputs.append(result)
    shader.set_editor_property("additional_outputs", outputs)
    for i, (label, node_type) in enumerate(inputs.items()):
        node = edit.create_material_expression(mat, node_type, -900, 190*i)
        if label=="Sculpt":
            # Local position for robe hems and moving hand contact shadows.
            # PreSkinnedPosition is a vertex-only expression.
            interpolator=edit.create_material_expression(mat,ue.MaterialExpressionVertexInterpolator,-680,190*i)
            assert edit.connect_material_expressions(node,"",interpolator,"")
            node=interpolator
        if node_type == ue.MaterialExpressionTextureCoordinate and label=="Finish":
            node.set_editor_property("coordinate_index",1)
        if node_type == ue.MaterialExpressionTextureObject:
            scan="Keep"+label
            use_scan=name in ("M_Keep","M_KeepStandard") and scan in images
            node.set_editor_property("texture", images[scan if use_scan else label])
            if label in scans:
                node.set_editor_property("sampler_type", ue.MaterialSamplerType.SAMPLERTYPE_MASKS
                                         if scans[label][1] else ue.MaterialSamplerType.SAMPLERTYPE_COLOR)
        if name in ("M_Keep","M_KeepStandard") and label=="DragWear":
            node.set_editor_property("parameter_name", label)
            black=assets.load_asset("/Engine/EngineResources/Black")
            node.set_editor_property("texture", black)
            node.set_editor_property("sampler_type", ue.MaterialSamplerType.SAMPLERTYPE_COLOR
                                     if black.get_editor_property("srgb") else ue.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR)
        output = "A" if label in ("Exposure","Alpha") else ""
        if node_type == ue.MaterialExpressionScalarParameter:
            node.set_editor_property("parameter_name", label)
            node.set_editor_property("default_value", 0.0)
        elif node_type == ue.MaterialExpressionVectorParameter:
            node.set_editor_property("parameter_name", label)
            default=ue.LinearColor(.959,.12,.256,0.) if label=="ToLight" else ue.LinearColor(0.,0.,0.,0.)
            node.set_editor_property("default_value", default)
            output = "RGBA"
            if label=="Curl":
                curl=node
        assert edit.connect_material_expressions(node, output, shader, label), label
    assert edit.connect_material_property(shader, "", mp.MP_EMISSIVE_COLOR if unlit else mp.MP_BASE_COLOR)
    for label, _, prop in extra:
        assert edit.connect_material_property(shader, label, prop), label
    if name=="M_Gauntlet":
        # Keep motion vectors for the fingers as well as the wrist. Without
        # the two sets of weights TAA drags the edge of each moving plate.
        blend=edit.create_material_expression(mat,ue.MaterialExpressionCustom,-480,-460)
        blend.set_editor_property("description","Left hand poses")
        blend.set_editor_property("code","""
            // Retiming is confined to the open-to-cradle arc. The fully
            // cupped wrist must remain identical for every glove vertex.
            float reach = Weights.r;
            float free = saturate(1. - Weights.g - reach);
            reach += (Phase - .5) * Weights.b * reach * free;
            float3 delta = float3(AB, CD.x)*reach + float3(CD.y, EF)*Weights.g;
            return TransformLocalVectorToWorld(Parameters,delta);
        """)
        blend.set_editor_property("output_type",kind.CMOT_FLOAT3)
        pins=[]
        for label in ("AB","CD","EF","Weights","Phase"):
            pin=ue.CustomInput()
            pin.set_editor_property("input_name",label)
            pins.append(pin)
        blend.set_editor_property("inputs",pins)
        phase=edit.create_material_expression(mat,ue.MaterialExpressionVertexColor,-900,-565)
        assert edit.connect_material_expressions(phase,"A",blend,"Phase")
        for channel,label in enumerate(("AB","CD","EF"),2):
            tex=edit.create_material_expression(mat,ue.MaterialExpressionTextureCoordinate,-900,-1080+channel*130)
            tex.set_editor_property("coordinate_index",channel)
            assert edit.connect_material_expressions(tex,"",blend,label)
        history=edit.create_material_expression(mat,ue.MaterialExpressionPreviousFrameSwitch,-900,-350)
        previous=edit.create_material_expression(mat,ue.MaterialExpressionVectorParameter,-1300,-340)
        previous.set_editor_property("parameter_name","PreviousCurl")
        previous.set_editor_property("default_value",ue.LinearColor(0.,0.,0.,0.))
        assert edit.connect_material_expressions(curl,"",history,"Current Frame")
        assert edit.connect_material_expressions(previous,"",history,"Previous Frame")
        assert edit.connect_material_expressions(history,"",blend,"Weights")
        assert edit.connect_material_property(blend,"",mp.MP_WORLD_POSITION_OFFSET)
    if name in ("M_Branch","M_Line","M_KeepStandard","M_River"):
        # Keep vertex motion separate from the pixel shader's opacity lookup.
        sway=edit.create_material_expression(mat,ue.MaterialExpressionCustom,-450,-670)
        wind={"M_Branch":"FirWind","M_Line":"LineWind","M_KeepStandard":"StandardWind","M_River":"RiverSwell"}[name]
        sway.set_editor_property("description",wind)
        sway.set_editor_property("code",(ROOT/(wind+".hlsl")).read_text())
        sway.set_editor_property("output_type",kind.CMOT_FLOAT3)
        wind_inputs={"Coord":ue.MaterialExpressionTextureCoordinate,
                     "Pos":ue.MaterialExpressionWorldPosition,
                     "Observer":ue.MaterialExpressionCameraPositionWS,
                     "TimeSec":ue.MaterialExpressionTime}
        if name=="M_River":
            wind_inputs={key:inputs[key] for key in ("Stream", "Alpha", "Paint", "TimeSec")}
        if name=="M_KeepStandard":
            wind_inputs={"Local":ue.MaterialExpressionPreSkinnedPosition,
                         "Seed":ue.MaterialExpressionPerInstanceRandom,
                         "Left":ue.MaterialExpressionVectorParameter,
                         "Right":ue.MaterialExpressionVectorParameter}
        sockets=[]
        for label in wind_inputs:
            socket=ue.CustomInput()
            socket.set_editor_property("input_name",label)
            sockets.append(socket)
        sway.set_editor_property("inputs",sockets)
        for i,(label,node_type) in enumerate(wind_inputs.items()):
            node=edit.create_material_expression(mat,node_type,-900,-900+i*190)
            if node_type==ue.MaterialExpressionVectorParameter:
                node.set_editor_property("parameter_name","Cloth"+label)
                previous=edit.create_material_expression(mat,node_type,-1300,-850+i*190)
                previous.set_editor_property("parameter_name","Last"+label)
                history=edit.create_material_expression(mat,ue.MaterialExpressionPreviousFrameSwitch,-640,-850+i*190)
                assert edit.connect_material_expressions(node,"RGBA",history,"Current Frame")
                assert edit.connect_material_expressions(previous,"RGBA",history,"Previous Frame")
                node=history
            assert edit.connect_material_expressions(node,"A" if label=="Alpha" else "",sway,label)
        assert edit.connect_material_property(sway,"",mp.MP_WORLD_POSITION_OFFSET)
    if name=="M_River" and "-allowcommandletrendering" in ue.SystemLibrary.get_command_line().lower():
        errors=edit.recompile_material(mat)
        if errors:
            raise RuntimeError("\n".join(errors))
    assert assets.save_loaded_asset(mat, only_if_is_dirty=False)
    ue.log("BLACKTHORN_MATERIAL " + path)


images["Cloud"] = ue.load_asset("/Engine/EngineSky/VolumetricClouds/T_VolumeNoiseShape64")
scans["Cloud"] = ("T_VolumeNoiseShape64", True)
build("M_Haar", {"TimeSec": ue.MaterialExpressionTime, "Observer":ue.MaterialExpressionCameraPositionWS,
                 "Pos":ue.MaterialExpressionWorldPosition,"Hub":ue.MaterialExpressionObjectPositionWS,
                 "Range":ue.MaterialExpressionTextureCoordinate,"Paint":ue.MaterialExpressionVertexColor,
                 "Depth":ue.MaterialExpressionSceneDepth, "Surface":ue.MaterialExpressionPixelDepth,
                 "ToLight":ue.MaterialExpressionVectorParameter,
                 "Moonlight":ue.MaterialExpressionScalarParameter,"Overcast":ue.MaterialExpressionScalarParameter,
                 "Cloud":ue.MaterialExpressionTextureObject},
      [("Density", kind.CMOT_FLOAT1,mp.MP_OPACITY)], unlit=True)
del scans["Cloud"]
build("M_Sky", {"TimeSec": ue.MaterialExpressionTime, "Eye": ue.MaterialExpressionCameraVectorWS,
                "Observer": ue.MaterialExpressionCameraPositionWS,
                "ToLight": ue.MaterialExpressionVectorParameter,
                "Storm": ue.MaterialExpressionTextureObject,
                "Overcast": ue.MaterialExpressionScalarParameter,
                "Moonlight": ue.MaterialExpressionScalarParameter,
                "SkyMap": ue.MaterialExpressionTextureObject}, unlit=True)
build("M_Glass", {"Paint": ue.MaterialExpressionVertexColor,
                  "Style": ue.MaterialExpressionTextureCoordinate,
                  "TimeSec": ue.MaterialExpressionTime,
                  "Pos": ue.MaterialExpressionWorldPosition}, unlit=True)
build("M_Rain", {"Paint": ue.MaterialExpressionVertexColor,
                 "Moonlight": ue.MaterialExpressionScalarParameter,
                 "Overcast": ue.MaterialExpressionScalarParameter},
      [("Density", kind.CMOT_FLOAT1,mp.MP_OPACITY)], unlit=True)
build("M_River", {"Paint": ue.MaterialExpressionVertexColor,
                  "Alpha": ue.MaterialExpressionVertexColor,
                  "Stream": ue.MaterialExpressionTextureCoordinate,
                  "BedDepth": ue.MaterialExpressionSceneDepthWithoutWater,
                  "SurfaceDepth": ue.MaterialExpressionPixelDepth,
                  "Eye": ue.MaterialExpressionCameraVectorWS,
                  "TimeSec": ue.MaterialExpressionTime,
                  "RainStrength": ue.MaterialExpressionScalarParameter,
                  **{"Wake"+str(i): ue.MaterialExpressionVectorParameter for i in range(6)},
                  "Pos": ue.MaterialExpressionWorldPosition},
      [("SurfaceNormal", kind.CMOT_FLOAT3, mp.MP_NORMAL),
       ("Reflectance", kind.CMOT_FLOAT1, mp.MP_SPECULAR),
       ("Coverage", kind.CMOT_FLOAT1, mp.MP_OPACITY),
       ("SurfaceRoughness", kind.CMOT_FLOAT1, mp.MP_ROUGHNESS)])
build("M_Leaves", {"Paint": ue.MaterialExpressionVertexColor,
                   "Coord": ue.MaterialExpressionTextureCoordinate,
                   "Leaves": ue.MaterialExpressionTextureObject},
      [("Coverage", kind.CMOT_FLOAT1, mp.MP_OPACITY_MASK),
       ("LeafNormal", kind.CMOT_FLOAT3, mp.MP_NORMAL),
       ("Reflectance", kind.CMOT_FLOAT1, mp.MP_SPECULAR),
       ("SurfaceRoughness", kind.CMOT_FLOAT1, mp.MP_ROUGHNESS)])
build("M_Moor", {"Exposure":ue.MaterialExpressionVertexColor, "Pos": ue.MaterialExpressionWorldPosition, "Observer":ue.MaterialExpressionCameraPositionWS, "Paint": ue.MaterialExpressionVertexColor,
                 "Style": ue.MaterialExpressionTextureCoordinate, "Eye": ue.MaterialExpressionCameraVectorWS,
                 "Atlas": ue.MaterialExpressionTextureObject,
                 **{key: ue.MaterialExpressionTextureObject for key in scans if not key.startswith(("Storm","Rubble","Beam"))}},
      [("SurfaceNormal", kind.CMOT_FLOAT3, mp.MP_NORMAL),
       ("MetalFraction", kind.CMOT_FLOAT1, mp.MP_METALLIC),
       ("Reflectance", kind.CMOT_FLOAT1, mp.MP_SPECULAR),
       ("Crevices", kind.CMOT_FLOAT1, mp.MP_AMBIENT_OCCLUSION),
       ("SurfaceRoughness", kind.CMOT_FLOAT1, mp.MP_ROUGHNESS)])

# The workshop uses the original UVs on the scanned botanical assets.
def source(label, filename, linear, folder="/Game/Scans", refresh=False):
    path = folder + "/" + filename.stem
    if not assets.does_asset_exist(path) or (refresh and filename.is_file()):
        task=ue.AssetImportTask()
        task.filename=str(filename)
        task.destination_path=folder
        task.automated=True
        task.save=False
        task.replace_existing=refresh
        ue.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
    tex=assets.load_asset(path)
    assert tex, path
    tex.set_editor_property("compression_settings",ue.TextureCompressionSettings.TC_MASKS if linear else ue.TextureCompressionSettings.TC_DEFAULT)
    tex.set_editor_property("srgb",not linear)
    tex.set_editor_property("never_stream",False)
    if label.startswith("Linen"):
        # Rough Linen has nine surplus rows. Enforce a 4K repeat with a
        # complete mip chain instead of a non-streaming NPOT texture.
        tex.set_editor_property("power_of_two_mode",ue.TexturePowerOfTwoSetting.RESIZE_TO_SPECIFIC_RESOLUTION)
        tex.set_editor_property("resize_during_build_x",4096)
        tex.set_editor_property("resize_during_build_y",4096)
        tex.set_editor_property("mip_gen_settings",ue.TextureMipGenSettings.TMGS_FROM_TEXTURE_GROUP)
    if label=="Needles":
        tex.set_editor_property("do_scale_mips_for_alpha_coverage",True)
        tex.set_editor_property("alpha_coverage_thresholds",ue.Vector4(0,0,0,.28))
    assets.save_loaded_asset(tex)
    images[label]=tex
    scans[label]=(filename.stem,linear)


obj=ue.MaterialExpressionTextureObject
coord=ue.MaterialExpressionTextureCoordinate
source("Twill",FOREST.parent/"Workshop"/"WyndTwill.png",False,"/Game/Surfaces")
source("Peel",FOREST.parent/"Workshop"/"OrchardSkin.png",True,"/Game/Surfaces")
finishes=[("Bump",kind.CMOT_FLOAT3,mp.MP_NORMAL),("Occlusion",kind.CMOT_FLOAT1,mp.MP_AMBIENT_OCCLUSION),
       ("Rough",kind.CMOT_FLOAT1,mp.MP_ROUGHNESS),("Metal",kind.CMOT_FLOAT1,mp.MP_METALLIC),
       ("Spec",kind.CMOT_FLOAT1,mp.MP_SPECULAR),("Glow",kind.CMOT_FLOAT3,mp.MP_EMISSIVE_COLOR)]
if "M_Figures" in os.getenv("BLACKTHORN_MATERIALS","").split(",") or (
        not os.getenv("BLACKTHORN_MATERIALS") and assets.does_asset_exist("/Game/Surfaces/PlateScores")):
    source("Scores",FOREST.parent/"Workshop"/"PlateScores.png",True,"/Game/Surfaces")
    source("Portrait",ROOT.parent/"docs/design/characters/Watchman.png",False,"/Game/Surfaces")
    build("M_Figures",{"Coord":coord,"Finish":coord,"Paint":ue.MaterialExpressionVertexColor,
        "Pos":ue.MaterialExpressionWorldPosition,"Sculpt":ue.MaterialExpressionPreSkinnedPosition,
        "Scores":obj,"Portrait":obj},finishes,tangent=True)
timber={"Coord":coord,"OakColor":obj,"OakNormal":obj,"Paint":ue.MaterialExpressionVertexColor,
        "Pos":ue.MaterialExpressionWorldPosition}
build("M_Supper", {**timber,"Peel":obj,"Twill":obj},finishes,tangent=True)
build("M_Line", {"Coord":coord,"Finish":coord,"Paint":ue.MaterialExpressionVertexColor,"Twill":obj},
      [("Bump",kind.CMOT_FLOAT3,mp.MP_NORMAL),("Rough",kind.CMOT_FLOAT1,mp.MP_ROUGHNESS),
       ("Spec",kind.CMOT_FLOAT1,mp.MP_SPECULAR)],tangent=True)
interior={"Coord":coord,"Finish":coord,"Paint":ue.MaterialExpressionVertexColor,
                 "Pos":ue.MaterialExpressionWorldPosition,"TimeSec":ue.MaterialExpressionTime,
                 "Origin":ue.MaterialExpressionVectorParameter,"Daylight":ue.MaterialExpressionScalarParameter,
                 "RockColor":obj,"RockNormal":obj,"Twill":obj,"LichenColor":obj,"LichenNormal":obj,
                 **{key:obj for key in scans if key.startswith(("Beam","Strata"))}}
build("M_Orra",interior,finishes,tangent=True)
wynd=FOREST.parent/"WyndSources"
for suffix,key in (("diff","PlankColor"),("nor_dx","PlankNormal"),("arm","PlankARM")):
    source(key,wynd/("wood_planks_"+suffix+"_2k.jpg"),suffix!="diff")
build("M_Bothy", {"Coord":coord,"Finish":coord,"Paint":ue.MaterialExpressionVertexColor,
                  "Pos":ue.MaterialExpressionWorldPosition,"TimeSec":ue.MaterialExpressionTime,
                  "CloseSill":ue.MaterialExpressionVectorParameter,
                  "Dye":ue.MaterialExpressionVectorParameter,"PlankColor":obj,"PlankNormal":obj,"PlankARM":obj,
                  "Moonlight":ue.MaterialExpressionScalarParameter,"Overcast":ue.MaterialExpressionScalarParameter,
                  "RockColor":obj,"RockNormal":obj,"LimeColor":obj,"LimeNormal":obj,"Twill":obj,
                  **{key:obj for key in scans if key.startswith(("Beam","Rubble","Strata")) and key!="RubbleHeight"}},
      finishes,tangent=True)
selection=set(os.getenv("BLACKTHORN_MATERIALS","").split(","))-{""}
if not selection or {"M_Armory","M_Stores","M_Gauntlet","M_Keep"}.intersection(selection):
    for tag,stem in (("Floor","smooth_concrete_floor"),("Patina","metal_plate_02")):
        for suffix,key in (("diff","Color"),("nor_dx","Normal"),("arm","ARM")):
            source(tag+key,wynd/(stem+"_"+suffix+"_2k.jpg"),suffix!="diff")
if not selection or "M_Keep" in selection:
    # Only override the keep's detail layers. The other materials keep
    # sharing their existing textures, as do the lower-frequency ARM maps.
    for tag,stem in (("KeepFloor","smooth_concrete_floor"),("KeepPatina","metal_plate_02"),
                     ("KeepRock","dark_rock_02"),("Linen","rough_linen")):
        for suffix,key in (("diff","Color"),("nor_dx","Normal")):
            source(tag+key,FOREST.parent/"KeepScans"/(stem+"_"+suffix+"_4k.jpg"),suffix!="diff")
    source("CourtPatina",FOREST.parent/"Workshop"/"CourtPatina.png",True,"/Game/Surfaces",refresh=True)
    source("Burial",FOREST.parent/"Workshop"/"BoneContacts.png",True,"/Game/Surfaces",refresh=True)
    source("Contact",FOREST.parent/"Workshop"/"KeepContacts.png",True,"/Game/Surfaces",refresh=True)
    source("Residence",FOREST.parent/"Workshop"/"HouseContacts.png",True,"/Game/Surfaces",refresh=True)
    keep_inputs={**interior,"Soles":ue.MaterialExpressionVectorParameter,"Sculpt":ue.MaterialExpressionPreSkinnedPosition,"Contact":obj,"Burial":obj,"Peel":obj,"Eye":ue.MaterialExpressionCameraVectorWS,
                    "Batch":ue.MaterialExpressionPerInstanceRandom,"CourtPatina":obj,"DragPoint":ue.MaterialExpressionVectorParameter,
                    "DragWear":ue.MaterialExpressionTextureObjectParameter,"Residence":obj,
                    "FloorColor":obj,"FloorNormal":obj,"FloorARM":obj,"PatinaColor":obj,
                    "PatinaNormal":obj,"PatinaARM":obj,"LinenColor":obj,"LinenNormal":obj}
    build("M_Keep",keep_inputs,finishes,tangent=True)
    build("M_KeepStandard",keep_inputs,finishes,code=(ROOT/"M_Keep.hlsl").read_text(),tangent=True)
if not selection or {"M_Armory","M_Stores","M_Gauntlet"}.intersection(selection):
    for key in ("Color","NormalDX","Roughness"):
        source("Steel"+key,wynd/("Steel_"+key+".jpg"),key!="Color")
    surfaces={"Coord":coord,"Finish":coord,"Paint":ue.MaterialExpressionVertexColor,
              "PatinaColor":obj,"PatinaNormal":obj,"PatinaARM":obj}
    build("M_Armory", {**surfaces,"FloorColor":obj,"FloorNormal":obj,"FloorARM":obj,
                       "LimeColor":obj,"LimeNormal":obj,"RockColor":obj,"RockNormal":obj,
                       "BeamColor":obj,"BeamNormal":obj,"Twill":obj},finishes,tangent=True)
    if "Scores" not in images:
        source("Scores",FOREST.parent/"Workshop"/"PlateScores.png",True,"/Game/Surfaces")
    stores={**surfaces,"SteelColor":obj,"SteelNormalDX":obj,"SteelRoughness":obj,"Scores":obj,
            "Curl":ue.MaterialExpressionVectorParameter,
            "ViewLighting":ue.MaterialExpressionScalarParameter,
            "Sculpt":ue.MaterialExpressionPreSkinnedPosition,"HandShade":ue.MaterialExpressionVectorParameter,
            "Pos":ue.MaterialExpressionWorldPosition,"EyeVector":ue.MaterialExpressionCameraVectorWS,
            "Batch":ue.MaterialExpressionPerInstanceRandom}
    build("M_Stores",stores,finishes,tangent=True)
    build("M_Gauntlet",stores,finishes,tangent=True,code=(ROOT/"M_Stores.hlsl").read_text())
build("M_WyndFlame", {"Paint":ue.MaterialExpressionVertexColor,"Alpha":ue.MaterialExpressionVertexColor},
      [("Density",kind.CMOT_FLOAT1,mp.MP_OPACITY)],unlit=True,code="Density=Alpha; return Paint.rgb*7.;")
import sys
sys.path.insert(0,str(ROOT))
from WyndSources import GOODS
for label,model in GOODS.items():
    for suffix,key in (("diff","Albedo"),("nor_gl","Surface"),("arm","AORM")):
        source(key,wynd/"textures"/(model+"_"+suffix+"_1k.jpg"),suffix!="diff")
    build("M_"+label, {"Coord":coord,"Finish":coord,"Albedo":obj,"Surface":obj,"AORM":obj},finishes,
          tangent=True,code="""
          float3 orm=AORM.Sample(AORMSampler,Coord).rgb;
          Bump=normalize((Surface.Sample(SurfaceSampler,Coord).rgb*2.-1.)*float3(1,-1,1));
          Occlusion=orm.r*Finish.y; Rough=clamp(orm.g,.23,.97); Metal=orm.b;
          Spec=.32; Glow=0.;
          return Albedo.Sample(AlbedoSampler,Coord).rgb*(.26+.74*Finish.y);""")
    del scans["Albedo"],scans["Surface"],scans["AORM"]
build("M_Inn", {"Coord":coord,"Paint":ue.MaterialExpressionVertexColor,"Pos":ue.MaterialExpressionWorldPosition,
                "Moonlight":ue.MaterialExpressionScalarParameter,"Overcast":ue.MaterialExpressionScalarParameter,
                "RainStrength":ue.MaterialExpressionScalarParameter,"TimeSec":ue.MaterialExpressionTime,
                "StepLeft":ue.MaterialExpressionVectorParameter,"StepRight":ue.MaterialExpressionVectorParameter,
                "Finish":coord,"RockColor":obj,"RockNormal":obj,
                "LichenColor":obj,"LimeColor":obj,"LimeNormal":obj,
                **{key:obj for key in scans if key.startswith(("Rubble","Strata","Beam","Slate"))},
                "Eye":ue.MaterialExpressionCameraVectorWS},finishes,tangent=True)
build("M_Sward", {"Paint":ue.MaterialExpressionVertexColor, "Pos":ue.MaterialExpressionWorldPosition,
                  "Finish":coord}, [("Rough",kind.CMOT_FLOAT1,mp.MP_ROUGHNESS),
                  ("Spec",kind.CMOT_FLOAT1,mp.MP_SPECULAR),
                  ("Occlusion",kind.CMOT_FLOAT1,mp.MP_AMBIENT_OCCLUSION),
                  ("BladeNormal",kind.CMOT_FLOAT3,mp.MP_NORMAL)])
source("Needles",FOREST.parent/"Silva"/"PineBranch.png",False)
build("M_Branch", {"Coord":coord,"Needles":obj,"Position":ue.MaterialExpressionWorldPosition},
      [("Coverage",kind.CMOT_FLOAT1,mp.MP_OPACITY_MASK),("LeafNormal",kind.CMOT_FLOAT3,mp.MP_NORMAL),
       ("Rough",kind.CMOT_FLOAT1,mp.MP_ROUGHNESS),("Spec",kind.CMOT_FLOAT1,mp.MP_SPECULAR)],masked=True)

for name,folder,ref in [("MossRock","rock_moss_set_01","rock_moss_set_01"),("Fern","fern_02","fern_02"),
                        ("FirBark","fir_tree_01","fir_tree_01_bark"),("FirTrunkA","fir_tree_01","fir_tree_01_trunk_a"),
                        ("FirTrunkB","fir_tree_01","fir_tree_01_trunk_b")]:
    gl=folder=="fir_tree_01"
    fern=name=="Fern"
    channels={"Albedo":"diff","Masks":"arm","Relief":"nor_gl" if gl else "nor_dx"}
    if fern: channels["Veins"]="alpha"
    for key,component in channels.items():
        source(key,FOREST/folder/"textures"/(ref+"_"+component+"_2k.jpg"),key!="Albedo")
    outputs=[("Bump",kind.CMOT_FLOAT3,mp.MP_NORMAL),("Occlusion",kind.CMOT_FLOAT1,mp.MP_AMBIENT_OCCLUSION),
             ("Rough",kind.CMOT_FLOAT1,mp.MP_ROUGHNESS)]
    if fern: outputs.append(("Coverage",kind.CMOT_FLOAT1,mp.MP_OPACITY_MASK))
    code="""
float3 base=Albedo.Sample(AlbedoSampler,Coord).rgb;
float3 masks=Masks.Sample(MasksSampler,Coord).rgb;
Bump=normalize(Relief.Sample(ReliefSampler,Coord).rgb*2.-1.);
Occlusion=lerp(.25,1.,masks.r);
Rough=clamp(masks.g*.87,.36,.93);
"""
    if gl: code+="Bump.g*=-1.;\n"
    if fern: code+="Coverage=Veins.Sample(VeinsSampler,Coord).r; return base*float3(.69,.94,.77);"
    else: code+="return base*.76;"
    build("M_"+name,{"Coord":coord, **{key:obj for key in channels}},outputs,code=code,masked=fern,tangent=True)
