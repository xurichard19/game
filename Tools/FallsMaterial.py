"""Rebuild M_Falls through the Unreal Python commandlet with rendering enabled."""
from pathlib import Path

import unreal as ue


def build():
    edit, assets = ue.MaterialEditingLibrary, ue.EditorAssetLibrary
    prop, kind = ue.MaterialProperty, ue.CustomMaterialOutputType
    name = "M_Falls"
    path = "/Game/Materials/" + name
    if assets.does_asset_exist(path):
        mat = assets.load_asset(path)
        edit.delete_all_material_expressions(mat)
    else:
        mat = ue.AssetToolsHelpers.get_asset_tools().create_asset(
            name, "/Game/Materials", ue.Material, ue.MaterialFactoryNew())
    assert mat, path

    # Let Greywater's lighting and depth fog shade both the water and the mist.
    mat.set_editor_property("blend_mode", ue.BlendMode.BLEND_TRANSLUCENT)
    mat.set_editor_property("two_sided", True)
    mat.set_editor_property("tangent_space_normal", False)
    mat.set_editor_property("translucency_lighting_mode",
                            ue.TranslucencyLightingMode.TLM_SURFACE_PER_PIXEL_LIGHTING)
    mat.set_editor_property("translucency_pass", ue.MaterialTranslucencyPass.MTP_BEFORE_DOF)
    mat.set_editor_property("use_translucency_vertex_fog", True)
    mat.set_editor_property("compute_fog_per_pixel", True)
    # Fast droplet masks move independently of their carrier geometry.
    mat.set_editor_property("enable_responsive_aa", True)

    inputs = {
        "FlowUV": ue.MaterialExpressionTextureCoordinate,
        "Paint": ue.MaterialExpressionVertexColor,
        "FallFraction": ue.MaterialExpressionVertexColor,
        "Seconds": ue.MaterialExpressionTime,
        "Eye": ue.MaterialExpressionCameraVectorWS,
        "RockDepth": ue.MaterialExpressionSceneDepth,
        "SheetDepth": ue.MaterialExpressionPixelDepth,
        "Cloud": ue.MaterialExpressionTextureObject,
    }
    outputs = [
        ("SurfaceNormal", kind.CMOT_FLOAT3, prop.MP_NORMAL),
        ("Reflectance", kind.CMOT_FLOAT1, prop.MP_SPECULAR),
        ("SurfaceRoughness", kind.CMOT_FLOAT1, prop.MP_ROUGHNESS),
        ("Density", kind.CMOT_FLOAT1, prop.MP_OPACITY),
    ]
    shader = edit.create_material_expression(mat, ue.MaterialExpressionCustom, -440, 0)
    shader.set_editor_property("description", "Greywater falls and drifting spray")
    shader.set_editor_property("code", Path(__file__).with_name(name + ".hlsl").read_text(encoding="utf-8"))
    shader.set_editor_property("output_type", kind.CMOT_FLOAT3)
    sockets = []
    for label in inputs:
        pin = ue.CustomInput()
        pin.set_editor_property("input_name", label)
        sockets.append(pin)
    shader.set_editor_property("inputs", sockets)
    ports = []
    for label, output_type, _ in outputs:
        port = ue.CustomOutput()
        port.set_editor_property("output_name", label)
        port.set_editor_property("output_type", output_type)
        ports.append(port)
    shader.set_editor_property("additional_outputs", ports)
    for row, (label, source) in enumerate(inputs.items()):
        node = edit.create_material_expression(mat, source, -900, (row - 3) * 210)
        if label == "Cloud":
            # Shared with the existing low cloud banks in M_Haar.
            texture = ue.load_asset("/Engine/EngineSky/VolumetricClouds/T_VolumeNoiseShape64")
            assert texture, label
            node.set_editor_property("texture", texture)
            node.set_editor_property("sampler_type", ue.MaterialSamplerType.SAMPLERTYPE_MASKS)
        channel = "A" if label == "FallFraction" else ""
        assert edit.connect_material_expressions(node, channel, shader, label), label
    assert edit.connect_material_property(shader, "", prop.MP_BASE_COLOR)
    for label, _, output in outputs:
        assert edit.connect_material_property(shader, label, output), label
    errors = edit.recompile_material(mat)
    if errors:
        raise RuntimeError("\n".join(errors))
    stats = edit.get_statistics(mat)
    assert assets.save_loaded_asset(mat, only_if_is_dirty=False), name
    ue.log(f"FALLS_MATERIAL {path} compiled, saved, samplers={stats.num_samplers} "
           f"pixel_ops={stats.num_pixel_shader_instructions} texture_reads={stats.num_pixel_texture_samples}")


build()
