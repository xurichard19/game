"""Build the Wynd's temporary scrape from the existing impact decal graph."""
import unreal as ue


CODE = """
// UE decal UV is local Z,Y. Follow the contact from -Y to +Y, tapering
// both ends. Keep the centre of the scrape on the point of contact.
float2 p = Coord.yx * 2. - 1.;
float x = p.x;
float y = p.y - .21*x*x - .009*sin(14.*x) - .003*sin(47.*x);
float aa = clamp(.55*fwidth(y), .004, .16);
float2 cell = floor(float2(x*136., y*21.));
float3 k = frac(cell.xyx*float3(.1031,.103,.0973));
k += dot(k, k.yzx + 33.33);
float grain = frac((k.x+k.y)*k.z);
float grit = (grain-.5)*saturate(1.-4.*aa);
float taper = saturate(1.-1.13*x*x);
float width = (.058+.02*grit)*sqrt(taper);
float groove = 1.-smoothstep(width-aa, width+aa, abs(y));
float shoulder = width + (.058+.062*grit)*taper;
float ridge = 1.-smoothstep(shoulder-aa, shoulder+aa, abs(y));
float3 lip = lerp(float3(.072,.058,.044), float3(.59,.53,.44), smoothstep(-aa, aa, y));
float3 pigment = lerp(lip*(1.+.43*grit), float3(.009,.006,.004), groove);
float chips = smoothstep(.32,.49,grit)*(1.-smoothstep(.09,.32,abs(y)));
float opacity = max(.92*groove, max(.79*ridge,.61*chips))*smoothstep(0.,.18,taper);

// A puff of loose dust follows the fresh edge and falls away quickly.
// The same nine-second lifetime as the other marks drives the final fade.
float age = (1.-Life)*9. - .052*x;
float dustAge = saturate(age*5.);
float dust = (1.-dustAge)*(1.-smoothstep(.02,.24+.52*dustAge,abs(y)+.14*grit))*taper;
Coverage = max(opacity,.55*dust)*smoothstep(-.012,.012,age)*smoothstep(0.,1./6.,Life);
Finish = lerp(.51,.91,groove);
return lerp(pigment,float3(.63,.55,.42),.67*dust);
"""


def rebuild():
    assets = ue.EditorAssetLibrary
    edit = ue.MaterialEditingLibrary
    path = "/Game/Materials/M_WyndSlash"
    # Keep the same decal domain, lifetime input, and roughness/opacity pins.
    if assets.does_asset_exist(path):
        mat = assets.load_asset(path)
    else:
        mat = assets.duplicate_asset("/Game/Materials/M_WyndImpact", path)
    assert mat, path
    shader = edit.get_material_property_input_node(mat, ue.MaterialProperty.MP_BASE_COLOR)
    assert isinstance(shader, ue.MaterialExpressionCustom)
    shader.set_editor_property("description", "M_WyndSlash")
    shader.set_editor_property("code", CODE)
    assert assets.save_loaded_asset(mat, only_if_is_dirty=False)
    ue.log("WYND_SLASH material saved")


rebuild()
