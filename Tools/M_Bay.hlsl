// UV0 follows the skinned hide. The coat map's alpha holds roughness.
struct FibreNoise
{
    float noise(float2 p)
    {
        uint2 i=asuint(int2(floor(p)));
        const uint u=0x9e3779b1u, v=0x51a54e6du;
        uint4 h=(i.x*u+i.y*v)+uint4(0u,u,v,u+v);
        h=(h^(h>>16))*0x7feb352du;
        h=(h^(h>>15))*0x846ca68bu;
        float4 r=float4(h)*(1./4294967296.);
        float2 f=frac(p);
        f=f*f*(3.-2.*f);
        return lerp(lerp(r.x,r.y,f.x),lerp(r.z,r.w,f.x),f.y)-.5;
    }
} field;
float3 p=Sculpt*.01;
float2 axis=p.xz+float2(.31,-.67)*p.y;
float fade=1.-smoothstep(.001,.009,length(fwidth(axis)));
int id=(int)round(Finish.x);
float3 dye=max(Paint.rgb,.0015);
float occlusion=clamp(Finish.y,.30,1.);
float2 grad=0.;
Spec=.32;
Rough=.66;
if(id==0)
{
    // Fade to the per-vertex markings before distant mips blur neighbouring
    // islands together. TextureSample supplies an unpacked tangent normal.
    float detail=1.-smoothstep(.006,.024,length(fwidth(Coord)));
    dye=lerp(dye*float3(.82,.94,1.),Coat,.98*detail);
    // The baked mask separates the wet fetlocks from the dry winter coat.
    // Broaden the highlight on short fur without flattening the mud or nap.
    float base=lerp(.62,SurfaceRoughness,detail);
    float dry=smoothstep(.38,.54,base);
    Rough=base+dry*max(0.,.292-.34*base);
    Spec=lerp(.41,.225,dry);
    grad=Nap.xy*((1.34-.18*dry)*detail);
}
else if(id==2)
{
    // Wet cornea. The iris tint comes from the sculpt.
    Rough=.135;
    Spec=.64;
}
else
{
    // Fine horn fibres run down the foot. The chipped bearing edge is
    // darker and wetter than the dry growth rings below the coronet.
    float2 wall=float2(p.x+.63*p.y,p.z);
    float grain=field.noise(wall*float2(392.,39.))*fade;
    float ring=field.noise(wall*float2(26.,292.))*fade;
    float dirt=field.noise(axis*98.);
    float wet=1.-smoothstep(.009,.044,p.z+.015*dirt);
    float worn=smoothstep(.075,.11,p.z+.016*dirt);
    dye*=float3(.82,.91,1.04)*(.96+.58*grain+.25*ring+.33*dirt+.23*worn-.43*wet);
    Rough=.53+.14*dirt+.15*worn-.21*wet;
    grad=float2(.24*grain,.14*ring);
}
Bump=normalize(float3(grad,1.));
AO=occlusion;
return saturate(dye*(.65+.35*occlusion));
