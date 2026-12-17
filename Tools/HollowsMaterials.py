"""Build and compile only the Bell Hollows surfaces.

Run the project editor with -run=pythonscript -EnablePlugins=PythonScriptPlugin
-AllowCommandletRendering -RenderOffscreen -script=<full path to this file>.
The scans are already shared by the keep and the outdoor terrain.
Set BLACKTHORN_HOLLOWS_POOL_ONLY=1 to rebuild only the moving water.
"""
import os
from pathlib import Path

import unreal as ue


TOOLS = Path(__file__).parent
EDIT = ue.MaterialEditingLibrary
ASSETS = ue.EditorAssetLibrary
MP = ue.MaterialProperty
FLOAT = ue.CustomMaterialOutputType.CMOT_FLOAT1
RGB = ue.CustomMaterialOutputType.CMOT_FLOAT3
SURFACE = [
    ("SurfaceNormal", RGB, MP.MP_NORMAL),
    ("Reflectance", FLOAT, MP.MP_SPECULAR),
    ("SurfaceRoughness", FLOAT, MP.MP_ROUGHNESS),
]


def build(name, inputs, layers, pool=False):
    if not pool and os.environ.get("BLACKTHORN_HOLLOWS_POOL_ONLY") == "1":
        return
    path = "/Game/Materials/" + name
    if ASSETS.does_asset_exist(path):
        material = ASSETS.load_asset(path)
        EDIT.delete_all_material_expressions(material)
    else:
        material = ue.AssetToolsHelpers.get_asset_tools().create_asset(
            name, "/Game/Materials", ue.Material, ue.MaterialFactoryNew())
    assert material, path
    material.set_editor_property("tangent_space_normal", False)
    material.set_editor_property("two_sided", True)
    if pool:
        material.set_editor_property("blend_mode", ue.BlendMode.BLEND_TRANSLUCENT)
        material.set_editor_property("translucency_lighting_mode",
                                     ue.TranslucencyLightingMode.TLM_SURFACE_PER_PIXEL_LIGHTING)
        material.set_editor_property("translucency_pass", ue.MaterialTranslucencyPass.MTP_BEFORE_DOF)
        material.set_editor_property("use_translucency_vertex_fog", True)
        material.set_editor_property("compute_fog_per_pixel", True)
        material.set_editor_property("screen_space_reflections", True)
    else:
        EDIT.set_base_material_usage(material, ue.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)

    shader = EDIT.create_material_expression(material, ue.MaterialExpressionCustom, -450, 0)
    shader.set_editor_property("description", name)
    shader.set_editor_property("code", (TOOLS / (name + ".hlsl")).read_text(encoding="utf-8"))
    shader.set_editor_property("output_type", RGB)
    sockets = []
    for label in inputs:
        socket = ue.CustomInput()
        socket.set_editor_property("input_name", label)
        sockets.append(socket)
    shader.set_editor_property("inputs", sockets)
    outputs = []
    for label, kind, _ in layers:
        port = ue.CustomOutput()
        port.set_editor_property("output_name", label)
        port.set_editor_property("output_type", kind)
        outputs.append(port)
    shader.set_editor_property("additional_outputs", outputs)
    for i, (label, source) in enumerate(inputs.items()):
        y = (i - 2) * 220
        if isinstance(source, str):
            tex = ASSETS.load_asset("/Game/Scans/" + source)
            assert tex, source
            node = EDIT.create_material_expression(material, ue.MaterialExpressionTextureObject, -900, y)
            node.set_editor_property("texture", tex)
            # The scans' DirectX normals and ARM are packed as linear masks.
            expected = "_diff_" in source
            assert tex.get_editor_property("srgb") == expected, source
            node.set_editor_property("sampler_type", ue.MaterialSamplerType.SAMPLERTYPE_COLOR
                                     if expected else ue.MaterialSamplerType.SAMPLERTYPE_MASKS)
        else:
            node = EDIT.create_material_expression(material, source, -900, y)
        parameter = source == ue.MaterialExpressionVectorParameter
        if parameter:
            node.set_editor_property("parameter_name", label)
            node.set_editor_property("default_value", ue.LinearColor(0., 0., 0., 0.))
        assert EDIT.connect_material_expressions(node, "RGBA" if parameter else "", shader, label), label
    assert EDIT.connect_material_property(shader, "", MP.MP_BASE_COLOR)
    for label, _, prop in layers:
        assert EDIT.connect_material_property(shader, label, prop), label

    errors = EDIT.recompile_material(material)
    if errors:
        raise RuntimeError(name + " failed compilation\n" + "\n".join(errors))
    stats = EDIT.get_statistics(material)
    assert ASSETS.save_loaded_asset(material, only_if_is_dirty=False), name
    ue.log(f"HOLLOWS_MATERIAL {name} compiled, saved, samplers={stats.num_samplers} "
           f"pixel_ops={stats.num_pixel_shader_instructions} texture_reads={stats.num_pixel_texture_samples}")


build("M_Hollows", {
    "Pos": ue.MaterialExpressionWorldPosition,
    "Paint": ue.MaterialExpressionVertexColor,
    "Wear": ue.MaterialExpressionTextureCoordinate,
    "StoneColor": "rock_face_03_diff_4k",
    "StoneRelief": "rock_face_03_nor_dx_4k",
    "StoneARM": "rock_face_03_arm_4k",
    "ShaleColor": "dark_rock_02_diff_4k",
    "ShaleRelief": "dark_rock_02_nor_dx_4k",
    "GravelColor": "rocky_trail_diff_2k",
    "GravelRelief": "rocky_trail_nor_dx_2k",
    "GravelARM": "rocky_trail_arm_2k",
}, SURFACE + [("Occlusion", FLOAT, MP.MP_AMBIENT_OCCLUSION)])

build("M_HollowsPool", {
    "Pos": ue.MaterialExpressionWorldPosition,
    "Eye": ue.MaterialExpressionCameraVectorWS,
    "Seconds": ue.MaterialExpressionTime,
    "BedDepth": ue.MaterialExpressionSceneDepth,
    "PoolDepth": ue.MaterialExpressionPixelDepth,
    **{f"Wake{i}": ue.MaterialExpressionVectorParameter for i in range(6)},
}, SURFACE + [
    ("Density", FLOAT, MP.MP_OPACITY),
    ("Scattering", RGB, MP.MP_EMISSIVE_COLOR),
], pool=True)
