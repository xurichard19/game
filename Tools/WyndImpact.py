"""Build the Wynd's short-lived surface mark with UE's Python commandlet."""
import unreal as ue


# Deferred decals project onto the rendered geometry, even on the little
# fittings and boards that have no collision mesh. No texture dependencies.
CODE = """
float2 p = Coord * 2.0 - 1.0;
float r = length(p);
float aa = clamp(fwidth(r), 0.004, 0.14);
float a = atan2(p.y, p.x + 1.e-6);
float2 cells = floor(p * 53.0);
float3 k = frac(cells.xyx * float3(.1031, .1030, .0973));
k += dot(k, k.yzx + 33.33);
float grain = frac((k.x + k.y) * k.z);
float grit = (grain - .5) * saturate(1. - 6. * aa);

// Torn lip, fractured material, and the light-catching side of the recess.
float edge = .176 + .011 * sin(3.*a) + .008 * cos(7.*a) + .012 * sin(11.*a) + .023 * grit;
float chip = .052 + .023 * cos(5.*a) + .012 * sin(13.*a) + .082 * grit;
float d = r - edge;
float hole = 1. - smoothstep(-aa, aa, d);
float lip = 1. - smoothstep(chip - aa, chip + aa, d);
float bevel = saturate(.44 + .37 * cos(a + .65) + .67 * grit);
float3 tint = lerp(float3(.056,.045,.036), float3(.48,.418,.33), bevel);
float3 pigment = lerp(tint, float3(.003,.002,.0015), hole);
float halo = 1. - smoothstep(.14, .49, r);
float flecks = smoothstep(.30, .48, grit) * (1. - smoothstep(.22, .58, r));
float stain = max(.55 * halo, .85 * flecks);
pigment *= .18 + .82 * max(lip, flecks);
float opacity = max(stain, max(.86 * lip, hole));

// The short bloom of powdered material shares the surface and its lighting.
// Lifetime falls from one to zero over nine seconds. Fade in the last 1.5 s.
float t = saturate((1. - Life) * 74.);
float radius = .23 + .48 * t * (2. - t);
float plume = (1. - smoothstep(.05, radius, r + .12 * grit + .045 * cos(6.*a))) * (1. - t);
float motes = smoothstep(.35, .47, grit) * (1. - smoothstep(.04, .16, abs(r - radius))) * (1. - t);
// Keep the new chip legible while the debris fans out around it.
float dust = saturate(.53 * plume * smoothstep(.04, .21, r) + .65 * motes);
Coverage = max(dust, opacity) * smoothstep(0., 1./6., Life);
Finish = .87;
return lerp(pigment, float3(.68,.58,.43), dust);
"""


def rebuild():
    name = "M_WyndImpact"
    path = "/Game/Materials/" + name
    assets = ue.EditorAssetLibrary
    edit = ue.MaterialEditingLibrary
    if assets.does_asset_exist(path):
        mat = assets.load_asset(path)
        edit.delete_all_material_expressions(mat)
    else:
        mat = ue.AssetToolsHelpers.get_asset_tools().create_asset(
            name, "/Game/Materials", ue.Material, ue.MaterialFactoryNew())
    mat.set_editor_property("material_domain", ue.MaterialDomain.MD_DEFERRED_DECAL)
    mat.set_editor_property("blend_mode", ue.BlendMode.BLEND_TRANSLUCENT)
    shader = edit.create_material_expression(mat, ue.MaterialExpressionCustom, -420, 0)
    shader.set_editor_property("description", name)
    shader.set_editor_property("code", CODE)
    shader.set_editor_property("output_type", ue.CustomMaterialOutputType.CMOT_FLOAT3)
    inputs = {"Coord": ue.MaterialExpressionTextureCoordinate,
              "Life": ue.MaterialExpressionDecalLifetimeOpacity}
    outputs = {"Coverage": ue.MaterialProperty.MP_OPACITY,
               "Finish": ue.MaterialProperty.MP_ROUGHNESS}
    sockets = []
    for label in inputs:
        socket = ue.CustomInput()
        socket.set_editor_property("input_name", label)
        sockets.append(socket)
    shader.set_editor_property("inputs", sockets)
    sockets = []
    for label in outputs:
        socket = ue.CustomOutput()
        socket.set_editor_property("output_name", label)
        socket.set_editor_property("output_type", ue.CustomMaterialOutputType.CMOT_FLOAT1)
        sockets.append(socket)
    shader.set_editor_property("additional_outputs", sockets)
    for i, (label, cls) in enumerate(inputs.items()):
        node = edit.create_material_expression(mat, cls, -840, 170*i)
        assert edit.connect_material_expressions(node, "", shader, label)
    assert edit.connect_material_property(shader, "", ue.MaterialProperty.MP_BASE_COLOR)
    for label, prop in outputs.items():
        assert edit.connect_material_property(shader, label, prop)
    edit.layout_material_expressions(mat)
    assert assets.save_loaded_asset(mat, only_if_is_dirty=False)
    ue.log("WYND_IMPACT material saved")


rebuild()
