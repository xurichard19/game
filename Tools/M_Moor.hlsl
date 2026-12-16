// Triangles share a surface shader. UV0 selects a family, UV0.y provides road coverage.
// Position is in centimetres, so all textures retain their physical scale on differently sized meshes.
struct Grain {
    // Mix the four lattice corners together. Two integer avalanche rounds
    // give stable, non-periodic variation over negative and positive metres.
    float n(float2 v) {
        uint2 i=asuint(int2(floor(v)));
        const uint stepX=0x9e3779b1u, stepY=0x51a54e6du;
        uint4 h=(i.x*stepX+i.y*stepY)+uint4(0u,stepX,stepY,stepX+stepY);
        h=(h^(h>>16))*0x7feb352du;
        h=(h^(h>>15))*0x846ca68bu;
        float4 taps=float4(h)*(1./4294967296.);
        float2 w=frac(v);
        w=w*w*(3.-2.*w);
        float2 rows=lerp(taps.xz,taps.yw,w.x);
        return lerp(rows.x,rows.y,w.y);
    }
    float lum(float3 c){return dot(c,float3(.2126,.7152,.0722));}
    float3 plate(Texture2D atlas,SamplerState smp,float2 tile,float2 uv,float2 gx,float2 gy) {
        // Mirror within one quadrant. Inset for the filter footprint to keep mips from bleeding.
        float footprint=min(.24,max(length(gx),length(gy))*.65);
        float2 mirrored=abs(frac(uv*.5)*2.-1.);
        float2 coord=.5*(tile+lerp(.018+footprint,.982-footprint,mirrored));
        return atlas.SampleGrad(smp,coord,clamp(.49*gx,-.084,.084),clamp(.49*gy,-.084,.084)).rgb;
    }
} g;
float3 p=Pos*.01;
float3 dx=ddx(p), dy=ddy(p);
float3 N=normalize(cross(dx,dy));
if (dot(N,Eye)<0) N=-N;
// Keep narrow cuts free of paving up close. From across the gorge use
// the shared slope for both lighting and projection, including at tile seams.
float3 faceAxis=abs(N);
int id=(int)round(Style.x);
// Large terrain tiles carry the common slope across border vertices. Blend
// back to the real face direction on abrupt cuts such as a ravine lip.
float range=length(Observer*.01-p);
float ridge=smoothstep(210.,940.,range);
bool terrain=id==47;
if(terrain) {
    // Positive-Z octahedral slope packed by Valley.cpp. Blue holds the
    // signed distance to the middle of a cart road over a ten metre strip.
    float2 oct=Paint.rg*2.-1.;
    float3 uphill=normalize(float3(oct,max(.001,1.-abs(oct.x)-abs(oct.y))));
    float rockBlend=smoothstep(5.,32.,range);
    N=normalize(lerp(N,uphill,lerp(.92*smoothstep(.18,.79,dot(N,uphill)),1.,rockBlend)));
    faceAxis=lerp(faceAxis,abs(uphill),rockBlend);
    id=3;
}
float3 a=abs(N);
float2 uv=(a.z>.74 || id==3) ? p.xy : float2(a.x>a.y?p.y:p.x,-p.z);
float2 gx=ddx(uv),gy=ddy(uv);
float dist=max(length(gx),length(gy));
float fine=1.-smoothstep(.01,.155,dist);
float large=g.n(uv*.23)+.43*g.n(uv*1.67)-.715;
float detail=g.n(uv*9.1)-.5;
[branch] if(fine>0.) detail+=fine*(.56*g.n(uv*28.75)+.42*g.n(uv*87.)-.49);
float3 base=pow(saturate(Paint.rgb),2.15);
float h=.002*detail;
SurfaceRoughness=.81;
Reflectance=.36;
MetalFraction=0.;
Crevices=1.;
float wet=0.;
float2 relief=float2(0.,0.);
if (id==26 || id==32 || id==36) {
    // The same scan works across the entire street. Project at two scales,
    // preserving tiny roughness on the stone even when its edges are wet.
    float rate=id==26?.88:.57;
    float2 q=uv*rate;
    float3 grit=RockColor.SampleGrad(AtlasSampler,q,gx*rate,gy*rate).rgb;
    float2 rough=RockARM.SampleGrad(AtlasSampler,q,gx*rate,gy*rate).rg;
    float2 grain=RockNormal.SampleGrad(AtlasSampler,q,gx*rate,gy*rate).rg*2.-1.;
    float2 fleck=RockNormal.SampleGrad(AtlasSampler,uv*2.31,gx*2.31,gy*2.31).rg*2.-1.;
    float basin=g.n(uv*.89)+.37*detail-.29*rough.r+.28*large;
    base*=clamp(grit*4.,.32,1.69)*(.95+.26*large+.22*detail);
    relief=grain*.92+fleck*.22;
    Reflectance=.44;
    Crevices=.24+.76*rough.r;
    h=.0011*detail;
    if (id==32) {
        // Water stains gather in the sheltered joints under the coping.
        float run=g.n(uv*float2(6.1,.39))+.44*g.n(uv*float2(19.,.81));
        float damp=saturate(.73*basin+.56*run+.18*detail-.3);
        base*=lerp(float3(1.02,1.,.96),float3(.37,.44,.32),smoothstep(.48,.95,damp));
        SurfaceRoughness=.3+.46*rough.g-.17*damp;
        wet=.64*damp*saturate(.17+.88*N.z);
    } else if (id==26) {
        float pools=smoothstep(.17,.74,basin+.57*Style.y);
        wet=lerp(.13,.97,pools)*smoothstep(.38,.95,N.z);
        SurfaceRoughness=.28+.25*rough.g;
        base*=(.56+.44*smoothstep(.28,.99,N.z))*(.87+.39*detail);
    } else {
        // Water between the setts. A rough bed is visible through the film.
        base*=.22;
        wet=1.;
        relief=grain*.21;
        h=0.;
        Reflectance=.31;
        SurfaceRoughness=.14;
    }
} else if (id==30 || id==31) {
    float rim=1.-saturate(dot(N,Eye));
    base*=.89+.57*detail+.45*large+.37*rim*rim;
    if (id==30) base*=float3(.94,.88,.64);
    Reflectance=id==30?.15:.21;
    SurfaceRoughness=id==30?.51+.18*detail:.7;
    h=.00019*detail;
} else if (id==34 || id==35) {
    // Patina breaks the highlights on iron. Stoneware keeps its clear glaze.
    float wear=saturate(.42+.51*large+1.18*detail);
    MetalFraction=id==34?.88-.52*wear:0.;
    base*=id==34?lerp(float3(1.44,1.49,1.54),float3(.86,.55,.39),wear):1.+.12*detail;
    SurfaceRoughness=id==34?.24+.38*wear:.18+.07*detail;
    Reflectance=.53;
    h=id==34?.00046*detail:.00006*detail;
} else if (id==13 || id==14 || id==17 || id==12 || id==18) {
    // Retaining walls use the coursed scan, outcrops a continuous cut.
    // Select the whole scan set once, including its matching normal and AO.
    bool wall=id==13;
    float scale=wall?.48:(id==12?.19:.55);
    float2 q=uv*scale+(wall ? .022*large : Style.y*float2(.43,.68));
    float2 sx=gx*scale,sy=gy*scale;
    float3 stone;
    float2 arm;
    [branch] if(wall) {
        stone=BlocksColor.SampleGrad(AtlasSampler,q,sx,sy).rgb;
        arm=BlocksARM.SampleGrad(AtlasSampler,q,sx,sy).rg;
        relief=BlocksNormal.SampleGrad(AtlasSampler,q,sx,sy).rg*2.-1.;
    } else {
        stone=RockColor.SampleGrad(AtlasSampler,q,sx,sy).rgb;
        arm=RockARM.SampleGrad(AtlasSampler,q,sx,sy).rg;
        relief=RockNormal.SampleGrad(AtlasSampler,q,sx,sy).rg*2.-1.;
    }
    float green=smoothstep(.055,.41,large+.17*detail+.23*(1.-arm.x));
    if(id==14) green*=.26;
    float3 damp=stone*(wall?float3(.81,.93,1.19):float3(1.44,1.64,1.91));
    float3 lichen=lerp(float3(.108,.139,.063),float3(.047,.084,.037),saturate(2.*large+.46*detail));
    base*=lerp(damp,lichen*(.46+2.8*g.lum(stone)),green*.82)*3.12*(1.+.17*detail);
    Crevices=arm.x;
    base*=.28+.72*Crevices;
    relief*=1.17;
    if(id==14 && N.z>.81) {
        float basin=.67*g.n(uv*float2(1.21,3.4))+.33*g.n(uv*float2(4.3,5.6))+.05*detail;
        wet=smoothstep(.17,.63,basin+.15*(1.-arm.x));
    }
    SurfaceRoughness=arm.y*.61+.095+.09*detail+.13*green;
    Reflectance=.44;
    if(wall) {
        // Rain-darkened beds and interrupted runs of lime below the capstones.
        float runoff=g.n(uv*float2(.74,.092))+.35*g.n(uv*float2(5.1,.37))+.13*detail;
        float seepage=smoothstep(.61,.94,runoff)*(1.-a.z);
        float bloom=smoothstep(.47,.86,runoff+.38*large)*(1.-seepage)*arm.x;
        base=base*(1.-.45*seepage)+float3(.025,.023,.015)*bloom;
        SurfaceRoughness=clamp(SurfaceRoughness-.29*seepage+.11*bloom,.25,.91);
        Reflectance=.34+.09*seepage;
    }
    if(id==12 || id==17) {
        float2 q2=uv*.32;
        float spread=smoothstep(-.09,.47,large+.27*(1.-Crevices)+.13*detail);
        float3 lich=LichenColor.SampleGrad(AtlasSampler,q2,gx*.32,gy*.32).rgb;
        float2 n=LichenNormal.SampleGrad(AtlasSampler,q2,gx*.32,gy*.32).rg*2.-1.;
        float2 am=LichenARM.SampleGrad(AtlasSampler,q2,gx*.32,gy*.32).rg;
        base=lerp(base,lich*.72,spread*.79);
        relief=lerp(relief,n,spread);
        Crevices=lerp(Crevices,am.r,spread);
        SurfaceRoughness=lerp(SurfaceRoughness,.94*am.g,spread);
    }
    h=.002*detail;
} else
if(id==0 || id==1 || id==6 || id==21) {
    bool path=id==6 || id==21;
    float scale=path?.316:(id==0?.32:.49);
    float2 q=uv*scale;
    q.x+=.09*g.n(float2(q.y*.7,17.3));
    float2 region=path?float2(1,1):float2(0,0);
    float3 sampleA=g.plate(Atlas,AtlasSampler,region,q,gx*scale,gy*scale);
    float3 sampleB=g.plate(Atlas,AtlasSampler,region,q*1.043+float2(.32,.51),gx*scale*1.043,gy*scale*1.043);
    float blend=smoothstep(.28,.69,g.n(uv*.32+3.7));
    float3 stone=lerp(sampleA,sampleB,blend);
    float2 fieldUV=uv*.46;
    float3 scan=path ? SettsColor.SampleGrad(AtlasSampler,fieldUV,gx*.46,gy*.46).rgb :
                       BlocksColor.SampleGrad(AtlasSampler,fieldUV,gx*.46,gy*.46).rgb;
    float2 masonry=path ? SettsARM.SampleGrad(AtlasSampler,fieldUV,gx*.46,gy*.46).rg :
                          BlocksARM.SampleGrad(AtlasSampler,fieldUV,gx*.46,gy*.46).rg;
    float2 normalRG=path ? SettsNormal.SampleGrad(AtlasSampler,fieldUV,gx*.46,gy*.46).rg :
                           BlocksNormal.SampleGrad(AtlasSampler,fieldUV,gx*.46,gy*.46).rg;
    relief=(normalRG*2.-1.)*(path?.88:.62);
    stone=lerp(stone,scan*(path?.73:1.15),path?.91:(id==0?.73:.19));
    float l=g.lum(stone);
    float face=saturate((l-.007)*11.);
    float rain=g.n(uv*float2(2.1,.15))*.6+g.n(uv*float2(8.,.51))*.4;
    float ageing=.89+.29*large+.22*rain+.11*detail;
    float crust=1.-smoothstep(.2,3.3,p.z+large*1.6+rain*.79);
    if (id==1) stone=.29*stone+.067;
    base*=lerp(l.xxx,stone,.75)*ageing*(path?8.:9.);
    if (!path) base*=lerp(float3(1.,1.,1.),float3(.43,.53,.32),crust);
    h+=.014*face+.022*l;
    Crevices=(.46+.54*face)*masonry.x;
    wet=path ? smoothstep(.54,.83,g.n(uv*.81)+.21*large+.19*detail+.14*(1.-face)) : 0.;
    SurfaceRoughness=path?.525+.12*detail:.82-.18*rain+.13*detail;
    if(id==21) {
        // Hold rain in the joints but leave rough stone crowns exposed.
        float puddle=g.n(uv*float2(.53,1.3))+.23*large+.09*detail;
        wet=smoothstep(.31,.81,puddle+.51*(1.-masonry.r));
        base*=.77+.18*large;
        SurfaceRoughness=.42+.27*masonry.y+.077*detail;
    }
    SurfaceRoughness*=.68+.39*masonry.y;
    if(id==21) {
        base*=.81;
        wet=max(wet,.6*smoothstep(.31,.73,g.n(uv*.42)+.29*large));
    }
} else if(id==2) {
    // Align slate rows with the eaves on both pitches of a roof.
    float2 right=normalize(float2(N.y,-N.x)+.00001);
    float3 down=cross(N,float3(right,0.));
    float2 rate=float2(.335,.39);
    float2 q=rate*float2(dot(p.xy,right),dot(p,down));
    float2 sx=rate*float2(dot(dx.xy,right),dot(dx,down));
    float2 sy=rate*float2(dot(dy.xy,right),dot(dy,down));
    float3 slate=SlateColor.SampleGrad(AtlasSampler,q,sx,sy).rgb;
    float2 slateArm=SlateARM.SampleGrad(AtlasSampler,q,sx,sy).rg;
    relief=(SlateNormal.SampleGrad(AtlasSampler,q,sx,sy).rg*2.-1.)*.63;
    base*=clamp(lerp(slate,g.lum(slate).xxx,.49)*5.6,.28,2.25)*(.95+.18*large);
    Crevices=slateArm.x;
    SurfaceRoughness=lerp(.78,.17+.59*slateArm.y,fine);
    Reflectance=lerp(.156,.29,fine);
    h=.013*g.lum(slate);
} else if(id==19) {
    float2 q=uv*.55;
    float3 lime=LimeColor.SampleGrad(AtlasSampler,q,gx*.55,gy*.55).rgb;
    float2 arm=LimeARM.SampleGrad(AtlasSampler,q,gx*.55,gy*.55).rg;
    relief=(LimeNormal.SampleGrad(AtlasSampler,q,gx*.55,gy*.55).rg*2.-1.)*.63;
    base*=lerp(lime,g.lum(lime).xxx,.64)*3.9*(.9+.38*large+.11*detail);
    Crevices=arm.r;
    SurfaceRoughness=.3+.65*arm.g;
    h=.012*g.lum(lime);
} else if(id==3) {
    // Break up the regular grid of mirrored grass tiles across the valley.
    // Broad bends preserve blade size while changing the pattern from above.
    float broad=g.n(uv*.023)+.37*g.n(uv*.061)-.685;
    float2 warp=float2(broad,g.n(uv*.036+12.5)-.5);
    float2 q=uv+.059*large+3.7*warp;
    float2 meadow=q*.48;
    float3 moss=TurfColor.SampleGrad(AtlasSampler,meadow,gx*.48,gy*.48).rgb*float3(.82,1.3,.82);
    float2 turfN=TurfNormal.SampleGrad(AtlasSampler,meadow,gx*.48,gy*.48).rg*2.-1.;
    float2 turfMask=TurfARM.SampleGrad(AtlasSampler,meadow,gx*.48,gy*.48).rg;
    // Valley.cpp packs wall shelter and tree cover on opposite sides of
    // 128. Keep the surveyed forest edge even where the last tree is culled.
    float shelter=terrain?(Exposure*255.-128.)/127.:0.;
    float shade=saturate(-shelter);
    float canopy=smoothstep(.14,.78,shelter);
    float field=g.n(uv*.096)+.68*g.n(uv*.037)-.84+.33*broad;
    // Let turf and pockets of washed grit bite into the compacted verge.
    // Preserve the worn centre and the full paving footprint in town.
    float fringe=saturate(1.-abs(Style.y-.49)*1.93);
    float cuts=(turfMask.x-.81)+.51*(turfMask.y-.61)+.48*field+.42*detail;
    // The downhill verge washes back into the track, especially on bends.
    // Weight the existing coverage so bare patches cannot cut a second trail.
    float path=smoothstep(.095,.88,Style.y+(.41+.19*canopy)*large+.28*detail+.28*(turfMask.x-.81)
                           +fringe*(.62*cuts+.21*field+.17*broad));
    if(terrain) path*=smoothstep(.0,.16,Style.y);
    // The carter follows the hard shoulder round each bend. Repeated
    // journeys polish the ruts, leaving a broken grassy spine between them.
    float cart=terrain?saturate((Style.x-47.)/.375):0.;
    float wheel=0.;
    float shoulder=fringe;
    if(cart>.001) {
        float offset=(Paint.b-.5)*10.+.34*(g.n(p.xy*.104)-.5)+.091*large;
        float track=abs(abs(offset)-.774+.047*detail);
        float imprint=cart*path*(1.-smoothstep(.11,.51,dist));
        wheel=(1.-smoothstep(.065,.28,track))*imprint;
        shoulder=max(shoulder,imprint*smoothstep(.09,.32,track)*(1.-smoothstep(.41,.83,track)));
        float spine=(1.-smoothstep(.19,.61,abs(offset)+.19*detail))*imprint;
        path*=1.-spine*smoothstep(-.38,.4,large+.37*field+.19*detail)*.85;
    }
    float3 heather=lerp(float3(.41,.74,.51),float3(1.28,1.11,.76),saturate(.43+field+large*.44));
    float3 grass=lerp(moss,g.lum(moss).xxx,.24)*heather;
    float slopeZ=terrain?min(faceAxis.z+.025,a.z):a.z;
    float aspect=1.-slopeZ;
    float rind=.13*field+.11*large+.055*detail;
    float highland=smoothstep(149.,267.,p.z+24.*broad);
    float bedrock=smoothstep(.052,.31,aspect+rind+.14*highland);
    float steep=terrain?1.-smoothstep(.67,.89,slopeZ):0.;
    bedrock=max(bedrock,steep);
    path*=1.-steep;
    // Fifteen metres of photographed turf and weathered stone span the
    // transition between tussocks and exposed ledges. Wind scours ridges,
    // while the lee and sheltered hollows retain the finer grass layer.
    float exposure=smoothstep(-.39,.58,field+.67*broad+1.9*aspect-.49*N.y+.19*large);
    float fell=terrain?(1.-bedrock)*(1.-canopy)*(1.-shade)*(1.-path)*(1.-steep):0.;
    fell*=smoothstep(.07,.75,exposure+.23*ridge);
    [branch] if(fell>.012) {
        float2 matUV=(uv+warp*6.2)*(.92/15.);
        float2 mx=gx*(.92/15.),my=gy*(.92/15.);
        float3 patch=FellColor.SampleGrad(AtlasSampler,matUV,mx,my).rgb;
        float gravel=1.-smoothstep(.006,.061,patch.g-patch.b);
        float3 cropped=lerp(patch,g.lum(patch).xxx,.42)*float3(.54,.74,.68);
        float mixFell=fell*(.61+.25*gravel);
        grass=lerp(grass,cropped*(.87+.43*large),mixFell);
        // The broad colour persists on distant hills, the pore and normal
        // maps contribute only while the outcrops span several pixels.
        float closeFell=mixFell*(1.-smoothstep(.11,.39,dist));
        [branch] if(closeFell>.01) {
            float2 shingle=FellNormal.SampleGrad(AtlasSampler,matUV,mx,my).rg*2.-1.;
            float2 patina=FellARM.SampleGrad(AtlasSampler,matUV,mx,my).rg;
            turfN=lerp(turfN,turfN*.48+shingle*1.13,closeFell);
            turfMask=lerp(turfMask,patina,closeFell);
        }
    }
    // Friable soil and small fragments show through where the turf stops
    // binding the hillside. Keep undisturbed grass off the aggregate scan.
    float slip=terrain?smoothstep(.047,.169,aspect+.62*rind)*(1.-bedrock):0.;
    slip=max(slip,fringe*.51*saturate(.55+.84*large-.5*cuts));
    float margin=smoothstep(.026,.83,shade*(1.18+.47*large+.61*detail));
    float scuff=max(slip,margin)*(1.-path);
    float3 soil=0.;
    float2 trackN=0.,trackMask=0.;
    [branch] if(path+scuff>0. || Style.y<-.001) {
        float2 groundUV=q*.79+.07*warp.yx;
        float3 earth=TrackColor.SampleGrad(AtlasSampler,groundUV,gx*.79,gy*.79).rgb;
        trackN=TrackNormal.SampleGrad(AtlasSampler,groundUV,gx*.79,gy*.79).rg*2.-1.;
        trackMask=TrackARM.SampleGrad(AtlasSampler,groundUV,gx*.79,gy*.79).rg;
        soil=lerp(earth,g.lum(earth).xxx,.51)*float3(.41,.385,.345)*(.98+.27*detail+.29*field);
        // Loose aggregate collects beside the wheel line, on eroded banks
        // and in the shoulders of forest paths. Leave polished mud in the rut.
        float crushed=saturate(.34+shoulder*.69+.54*slip+.32*field+.58*large+.26*detail);
        crushed*=(1.-wheel*.91)*(1.-smoothstep(.024,.14,dist))*(1.-smoothstep(1.,1.44,Style.y));
        [branch] if(terrain && crushed>.012) {
            float2 stones=(uv+.94*warp)*.52;
            float2 rx=gx*.52,ry=gy*.52;
            float3 chips=GritColor.SampleGrad(AtlasSampler,stones,rx,ry).rgb;
            float2 grain=GritNormal.SampleGrad(AtlasSampler,stones,rx,ry).rg*2.-1.;
            float2 pits=GritARM.SampleGrad(AtlasSampler,stones,rx,ry).rg;
            crushed=saturate(crushed*(1.32-.5*pits.x+.39*detail));
            soil=lerp(soil,chips*float3(.328,.391,.428)*(.88+.34*large),crushed);
            trackN=lerp(trackN,grain*1.14,crushed);
            trackMask=lerp(trackMask,pits,crushed);
        }
    }
    base=lerp(grass,soil,path)*(.93+.39*large+.17*detail);
    // Bracken and sedge follow the contours. A second, broad-scale layer
    // retains colour in the valley when individual stalks fall below a pixel.
    float drain=g.n(uv*.016+float2(p.z*.058,.61*broad))+.33*g.n(uv*.124);
    float bracken=smoothstep(.54,1.04,drain+.27*field+.19*detail);
    base*=lerp(float3(.93,1.,.91),float3(1.41,.91,.77),bracken*(1.-path));
    // Dead tips bleach along the exposed folds. Dark peat stays in the
    // same striations as the surviving roots. Reuse the turf scan's AO.
    float straw=smoothstep(.22,.79,field+.48*large+.57*(1.-turfMask.x)-.33*canopy);
    float tuft=saturate(.79+.65*(turfMask.x-.65)+.32*detail);
    base*=lerp(1.,lerp(float3(.69,.76,.67),float3(1.56,1.19,.82),tuft)*(.79+.41*tuft),
               (1.-path)*(1.-bedrock)*(.23+.77*straw));
    base*=1.-.31*wheel;
    float pool=0.;
    [branch] if(path+shade>0. || Style.y>1.02)
        pool=g.n(uv*float2(.56,1.4))+.45*g.n(uv*float2(.24,.86))-.28*large+wheel*.41;
    wet=path*smoothstep(.83,1.56,pool+.37*detail)*(1.-.24*shoulder);
    Reflectance=lerp(.095,.29+.17*wet,path);
    float2 soilMask=lerp(turfMask,trackMask,path);
    relief=lerp((.73+.24*fine)*turfN,1.04*trackN,path);
    relief+=.17*fine*fringe*turfN;
    SurfaceRoughness=lerp(.49,.23+.13*detail+.17*large-wheel*.08,path)+.56*soilMask.y;
    h=.015*g.lum(base)+.004*detail-.038*wheel-.009*path*(1.-trackMask.x);
    Crevices=.28+.72*soilMask.x;
    float worn=scuff*saturate(.87+1.16*(.79-turfMask.x)+.43*detail);
    base=lerp(base,soil*lerp(float3(.92,.81,.65),float3(.63,.68,.64),margin),worn);
    relief=lerp(relief,trackN*1.12,worn);
    Crevices=lerp(Crevices,trackMask.x,worn);
    SurfaceRoughness=lerp(SurfaceRoughness,.25+.64*trackMask.y,worn);
    wet=max(wet,worn*shade*smoothstep(.64,1.16,pool+.21*detail)*.58);
    // Continue the street beneath the modelled courses and through junctions.
    if(Style.y>1.02) {
        float join=smoothstep(1.02,1.77,Style.y)*(1.-steep);
        float2 street=uv*.46;
        float3 sets=SettsColor.SampleGrad(AtlasSampler,street,gx*.46,gy*.46).rgb;
        float2 sn=SettsNormal.SampleGrad(AtlasSampler,street,gx*.46,gy*.46).rg;
        float2 mask=SettsARM.SampleGrad(AtlasSampler,street,gx*.46,gy*.46).rg;
        // The scan's golden stone is much lighter than the burgh's basalt.
        // Match the adjoining dressed flags and hold rain in the lower seams.
        float3 paving=lerp(g.lum(sets).xxx,sets,.24)*float3(.938,1.,1.09);
        base=lerp(base,paving*(.346+.14*large+.091*detail),join);
        relief=lerp(relief,(sn*2.-1.)*1.07,join);
        Crevices=lerp(Crevices,mask.r,join);
        SurfaceRoughness=lerp(SurfaceRoughness,.18+.39*mask.g,join);
        Reflectance=lerp(Reflectance,.355,join);
        wet=lerp(wet,smoothstep(.55,.93,pool+.21*detail+.32*(1.-mask.r)),join);
    }
    // The duff collects in drifts on the sheltered shoulder. A few needles
    // reach the trail itself, except where traffic has polished the mud.
    float trodden=smoothstep(.25,1.08,Style.y+.21*large);
    float forest=canopy*(1.-bedrock)*(1.-wheel)*(1.-smoothstep(.01,.4,-Style.y));
    forest*=lerp(1.,.53-.45*trodden,path)*(1.-smoothstep(1.,1.34,Style.y));
    [branch] if(forest>.001) {
        float2 litterUV=(uv+warp*5.2)*.333+.056*large;
        float3 litter=LitterColor.SampleGrad(AtlasSampler,litterUV,gx*.333,gy*.333).rgb;
        float farField=smoothstep(.054,.26,dist);
        // At altitude fade regular leaf details into the colour of each stand.
        litter=lerp(litter,LitterColor.SampleLevel(AtlasSampler,litterUV,10.).rgb,
                    .89*farField)*(.98+.42*broad);
        float2 lr=LitterARM.SampleGrad(AtlasSampler,litterUV,gx*.333,gy*.333).rg;
        float2 nr=LitterNormal.SampleGrad(AtlasSampler,litterUV,gx*.333,gy*.333).rg;
        float needle=smoothstep(.22,.89,drain+.42*large+.39*detail+.27*field+.57*(.82-lr.x));
        float mixAmount=forest*(.29+.71*needle);
        float3 humus=lerp(float3(.48,.72,.51),float3(.84,.77,.66),needle);
        base=lerp(base,litter*humus*(.96+.29*large),mixAmount);
        relief=lerp(relief,nr*2.-1.,mixAmount);
        Crevices=lerp(Crevices,lr.x,mixAmount);
        SurfaceRoughness=lerp(SurfaceRoughness,lr.g*.77+.12,mixAmount);
        h=lerp(h,.045*g.lum(litter),mixAmount);
    }
    [branch] if(terrain && bedrock>.001) {
        // Rock layers follow the cliff in both directions. Sampling along
        // the vertical avoids smearing a horizontal turf scan over a wall.
        // Match the basalt projection on the instanced crags in M_Inn.
        const float3 axis=float3(.085,-.038,1.);
        float level=dot(p,axis),lx=dot(dx,axis),ly=dot(dy,axis);
        float2 wx=float2(p.y,-level)*.239;
        float2 wy=float2(p.x,-level)*.239;
        float2 axes=lerp(a.xy,faceAxis.xy,.76*steep);
        float along=smoothstep(.18,.82,axes.y/(axes.x+axes.y+.0001));
        float2 sx=float2(dx.y,-lx)*.239,sy=float2(dy.y,-ly)*.239;
        float2 tx=float2(dx.x,-lx)*.239,ty=float2(dy.x,-ly)*.239;
        // On a sloping shelf the vertical projection collapses to thin
        // stripes. Carry the bedding over the crown from a top projection.
        float shelf=smoothstep(.64,.94,slopeZ);
        float2 topUV=p.xy*.239,topDx=dx.xy*.239,topDy=dy.xy*.239;
        float seam=g.n(float2((p.x+.7*p.y)*.103,p.z*.13)+.09*large);
        // Blending coordinates collapses a diagonal seam to a single column.
        // Instead blend the filtered samples, each with its own Jacobian.
        const float2 scaleXZ=float2(.58,.75);
        float3 cliff=0.,strata=0.,reliefRock=0.;
        [branch] if(shelf<1.) {
            cliff=lerp(StrataColor.SampleGrad(AtlasSampler,wx,sx,sy).rgb,
                       StrataColor.SampleGrad(AtlasSampler,wy,tx,ty).rgb,along);
            float2 nx=StrataNormal.SampleGrad(AtlasSampler,wx,sx,sy).rg*2.-1.;
            float2 ny=StrataNormal.SampleGrad(AtlasSampler,wy,tx,ty).rg*2.-1.;
            strata=lerp(LichenColor.SampleGrad(AtlasSampler,wx*scaleXZ+.026*seam,sx*scaleXZ,sy*scaleXZ).rgb,
                        LichenColor.SampleGrad(AtlasSampler,wy*scaleXZ+.026*seam,tx*scaleXZ,ty*scaleXZ).rgb,along);
            reliefRock=lerp(float3(0.,nx.x,-nx.y),float3(ny.x,0.,-ny.y),along);
        }
        [branch] if(shelf>0.) {
            float3 cap=StrataColor.SampleGrad(AtlasSampler,topUV,topDx,topDy).rgb;
            float2 capN=StrataNormal.SampleGrad(AtlasSampler,topUV,topDx,topDy).rg*2.-1.;
            float3 growth=LichenColor.SampleGrad(AtlasSampler,topUV*scaleXZ+.026*seam,
                                                 topDx*scaleXZ,topDy*scaleXZ).rgb;
            cliff=lerp(cliff,cap,shelf);
            strata=lerp(strata,growth,shelf);
            reliefRock=lerp(reliefRock,float3(capN,0.),shelf);
        }
        cliff*=float3(.221,.387,.72);
        float seep=smoothstep(.36,.86,seam+.32*a.z+.09*detail);
        float3 vein=lerp(cliff*float3(.78,.97,1.15),strata*float3(.34,.42,.31),seep*.75)*(.66+.68*seam);
        bedrock=saturate(bedrock+bedrock*(1.-bedrock)*(.83*detail+.49*large-.62*seep));
        base=lerp(base,vein,bedrock);
        relief*=1.-bedrock;
        N=normalize(N+bedrock*.93*(reliefRock-dot(reliefRock,N)*N));
        wet*=1.-bedrock;
        h*=1.-.95*bedrock;
        float trickle=smoothstep(.67,1.02,drain+.24*detail+.09*large)*(1.-seep);
        SurfaceRoughness=lerp(SurfaceRoughness,.51+.32*seep-.28*trickle,bedrock);
        Reflectance=lerp(Reflectance,.32+.13*trickle,bedrock);
    }
    if(terrain) {
        // The ground carries the footprint of the nearest wall. Shade, foot
        // traffic and runoff interrupt the green strip around each doorway.
        base*=1.-.46*shade;
        Crevices*=1.-.43*shade;
        // Negative road coverage encodes the height above the river bed.
        float shore=smoothstep(.01,.94,-Style.y+min(.0,.32*large)+.11*detail);
        if(Style.y<-.001) {
            float2 stones=p.xy*.87+warp*.17;
            float3 pebbles=TrackColor.SampleGrad(AtlasSampler,stones,gx*.87,gy*.87).rgb;
            float2 grit=TrackNormal.SampleGrad(AtlasSampler,stones,gx*.87,gy*.87).rg*2.-1.;
            float soaked=smoothstep(.42,.99,-Style.y+.22*large+.22*detail);
            float3 beach=lerp(soil*.72,pebbles*float3(.32,.34,.37),.69+.21*field);
            base=lerp(base,beach*(.97-.45*soaked),shore);
            relief=lerp(relief,grit*.76,shore);
            SurfaceRoughness=lerp(SurfaceRoughness,.86-.58*soaked,shore);
            Reflectance=lerp(Reflectance,.24+.19*soaked,shore);
        }
        // Large seams run obliquely across the slope. Distance filters out
        // unresolved detail, especially the tiny bright rims of wet rock.
        float bedding=.074*dot(p,float3(.085,-.038,1.))+.21*broad;
        float trace=g.n(float2(.045*p.x+.027*p.y,bedding));
        float crag=bedrock*lerp(.29,.97,smoothstep(25.,110.,range));
        // Long cooling joints cut through the gentler flow boundaries.
        float fracture=g.n((p.xy-p.z*float2(.085,-.038))*.53+.19*trace);
        float joint=1.-smoothstep(.045,.3,abs(fracture-.46));
        base*=lerp(1.,(.58+.81*trace+.22*field)*(1.12-.35*joint),crag);
        Crevices*=1.-.29*crag*joint;
        float farRock=smoothstep(430.,840.,range);
        float granite=saturate(.32*trace+.26*broad+.21*field+.19*a.z+.23);
        base=lerp(base,float3(.045,.057,.066)*(.42+granite),farRock*.75);
        float film=smoothstep(.5,.97,drain-.26*broad+.07*detail);
        float frost=highland*smoothstep(.50,.91,a.z+.28*field)*film;
        base=lerp(base,float3(.185,.212,.238),frost*.58);
        SurfaceRoughness=lerp(SurfaceRoughness,.978,smoothstep(61.,362.,range));
        Reflectance*=1.-.96*smoothstep(37.,198.,range);
        relief*=1.-ridge;
        wet*=1.-smoothstep(37.,170.,range);
        h*=1.-smoothstep(9.,102.,range);
    }
} else if(id==4 || id==10 || id==20 || id==33) {
    float2 wood=uv*float2(id==10?27.:71.,1.83);
    float f=wood.x+g.n(uv*float2(3.,1.03))*4.+detail*.18;
    float fibre=g.n(float2(f,wood.y))*.76+.24*g.n(float2(f*3.5,wood.y));
    float knot=smoothstep(.07,.41,fibre);
    float moss=saturate(1.-p.z*.6+large-.18*detail);
    base*=.56+.84*fibre+.37*large+.22*detail;
    if(id==10) base=lerp(base,float3(.065,.077,.038),moss*.53);
    h+=(id==10?.014:.004)*knot;
    Crevices=.57+.43*knot;
    SurfaceRoughness=id==10?.875:.68;
    if(id!=10) {
        bool horizontal=Style.y>.5 || a.z>.74;
        float2 oq=(horizontal?uv:uv.yx)*.52;
        float2 sx=(horizontal?gx:gx.yx)*.52,sy=(horizontal?gy:gy.yx)*.52;
        float3 oak=OakColor.SampleGrad(AtlasSampler,oq,sx,sy).rgb;
        float2 arm=OakARM.SampleGrad(AtlasSampler,oq,sx,sy).rg;
        float2 grain=OakNormal.SampleGrad(AtlasSampler,oq,sx,sy).rg*2.-1.;
        relief=(horizontal?grain:grain.yx)*.71;
        base*=clamp(oak*6.2,.26,2.3);
        Crevices*=.41+.59*arm.x;
        SurfaceRoughness=.14+.63*arm.y;
        h+=.016*g.lum(oak);
        if(id==33) {
            h*=.47;
            SurfaceRoughness=.28+.41*arm.y;
            base*=.75+fibre*.43;
        }
    }
} else {
    base*=1.+large*.37+detail*.27;
    h=.0006*detail;
    if(id==24) {
        float grazing=1.-saturate(dot(N,Eye));
        float2 thread=sin(uv*1800.)*saturate(1.-dist*680.);
        base*=1.+.65*grazing*grazing+.18*detail+.09*(thread.x+thread.y);
        SurfaceRoughness=.91;
        h=.00018*detail;
    }
    if(id==25) {
        float tarnish=saturate(.27+.58*large+.74*detail);
        base*=1.27-.56*tarnish;
        Reflectance=.63;
        MetalFraction=.79-.42*tarnish;
        SurfaceRoughness=.21+.31*tarnish;
        h=.00016*detail;
    }
    if(id==11) {
        base*=1.58;
        Reflectance=.115;
        SurfaceRoughness=.97;
    }
}
SurfaceRoughness=clamp(lerp(SurfaceRoughness,(id==14?.2:.145)+.054*detail,wet),.09,.99);
base*=1.-.48*wet;
// Convert a metre-scale height derivative to a world-space normal. Pooled rain is level.
float3 r1=cross(dy,N),r2=cross(N,dx);
float det=dot(dx,r1);
float3 grad=sign(det)*(ddx(h)*r1+ddy(h)*r2);
float3 faceNormal=normalize(max(abs(det),1.e-8)*N-grad);
// Project the measured DirectX normal onto the two material axes.
float3 U=(a.z>.74 || id==3 || a.x<=a.y) ? float3(1,0,0):float3(0,1,0);
float3 V=(a.z>.74 || id==3) ? float3(0,1,0):float3(0,0,-1);
float3 slope=relief.x*U+relief.y*V;
faceNormal=normalize(faceNormal+slope-dot(slope,N)*N);
SurfaceNormal=normalize(lerp(faceNormal,N,.19+(id==26?.54:.744)*wet));
if(id==11) SurfaceNormal=normalize(float3(faceNormal.xy*.39,.88));
return max(base,.001);
