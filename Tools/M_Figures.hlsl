// A single draw per static figure. UV1 packs discrete finish and baked ambient visibility.
struct Grain {
    float n(float2 v) {
        uint2 i=asuint(int2(floor(v)));
        const uint sx=0x9e3779b1u, sy=0x51a54e6du;
        uint4 h=(i.x*sx+i.y*sy)+uint4(0u,sx,sy,sx+sy);
        h=(h^(h>>16))*0x7feb352du;
        h=(h^(h>>15))*0x846ca68bu;
        float4 taps=float4(h)*(1./4294967296.);
        float2 f=frac(v);
        f=f*f*(3.-2.*f);
        return lerp(lerp(taps.x,taps.y,f.x),lerp(taps.z,taps.w,f.x),f.y);
    }
    float field(float3 v) {
        return .52*n(v.xy+v.z*float2(.435,.673))+.48*n(v.zy+v.x*float2(.29,-.374));
    }
} noiseField;
int index=(int)round(Finish.x);
int id=index & 15;
float3 p=Pos*.01;
float ao=clamp(Finish.y,.20,1.);
// The skeletal converter writes the linear MeshDescription colors to the
// skin stream. Decoding them as packed static-mesh sRGB crushes the wool.
float3 dye=max(.001,Paint.rgb);
float large=noiseField.field(p*11.);
float grain=noiseField.field(p*96.);
float micro=noiseField.field(p*431.);
float2 dx=ddx(Coord),dy=ddy(Coord);
float3 normal=float3(0.,0.,1.);
Rough=.68; Metal=0.; Spec=.39; Glow=0.;
Occlusion=ao;
if(id>0 && id<5) {
    float3 scars=0.;
    if(index>=16) scars=Texture2DSampleGrad(Scores,ScoresSampler,Coord,dx,dy).rgb;
    float soil=1.-smoothstep(.31,.49,large*.44+grain*.34+micro*.22);
    soil=max(soil,.81*(1.-ao));
    // Only the projected steel uses the packed score atlas. The heel and
    // instep are the lower portion of the upright model's projection.
    float mud=index>=16 ? smoothstep(.37,.58,.38*grain+.44*large+.18*micro-(1.-Coord.y)*.65) : 0.;
    float bare=saturate(scars.g+.33*scars.b);
    dye=lerp(dye,lerp(float3(.025,.018,.012),float3(.144,.072,.03),grain),.86*soil);
    dye=lerp(dye,float3(.62,.59,.53),bare);
    dye=lerp(dye,float3(.013,.01,.007),scars.r);
    dye=lerp(dye,float3(.094,.051,.027)*(.66+grain),mud);
    float dirt=max(mud,soil);
    Rough=clamp(.265+(id==3?.16:0.)+.48*dirt+.14*micro-.174*bare,.17,.93);
    Metal=.945-.82*dirt;
    normal.xy=(float2(micro,grain)-.5)*(.09+.12*dirt)+float2(.176,-.176)*(scars.g-scars.r);
} else if(id==5) {
    Spec=.016; Rough=1.; dye*=.31;
} else if(id==15) {
    // Silt wicks into the bottom of the train and catches on the
    // embroidered borders. All layers share one field in actor space.
    float3 cloth=Sculpt*.01;
    float cloud=noiseField.field(cloth*5.7);
    float fleck=noiseField.field(cloth*42.);
    float grit=noiseField.field(cloth*296.);
    float runoff=noiseField.field(cloth*float3(31.,31.,5.));
    float load=.41*cloud+.25*fleck+.18*grit+.16*runoff;
    float hem=1.-smoothstep(.025,.52,cloth.z+( .5-load)*1.18);
    float silt=smoothstep(.46,.66,load+.22*hem);
    float border=index==31 ? .49 : .13;
    float marks=smoothstep(.56,.72,load)*(.33+border);
    float mud=saturate(max(hem*(.44+.56*silt),marks)+.09*border);
    float3 soil=lerp(float3(.009,.005,.003),float3(.096,.057,.03),
                     smoothstep(.27,.75,fleck*.65+grit*.35));
    dye*=.52+.37*runoff+.38*grit+.28*cloud;
    dye*=1.-.39*smoothstep(.49,.64,load);
    dye=lerp(dye,soil,mud);
    normal.xy=(float2(grit,fleck)-.5)*(.19+.28*mud);
    Spec=.115+.058*grit;
    Rough=clamp(.81+.14*grit-.18*hem*silt,.64,.96);
} else if(id==6 || id==14) {
    dye*=.54+.45*large+.36*grain+.21*micro;
    normal.xy=(float2(micro,grain)-.5)*.21;
    Spec=id==6?.22:.36;
    Rough=id==6?.84:.56;
} else if(id==7) {
    float veining=1.-smoothstep(.001,.018,abs(noiseField.field(p*4.+large*.56)-.39));
    dye*=(.83+.16*large+.17*micro-.19*veining);
    Rough=.52+.19*grain;
    normal.xy=(float2(grain,micro)-.5)*.073;
} else if(id==8) {
    Spec=.7;Rough=.119;
} else if(id==9) {
    float3 face=Texture2DSampleGrad(Portrait,PortraitSampler,Coord,dx,dy).rgb;
    dye=lerp(dye,face*1.62,.9); Rough=.56;Spec=.28;
} else if(id==10 || id==11) {
    dye*=.6+grain*.43+micro*.48;
    normal.xy=(float2(micro,grain)-.5)*.18;
    Rough=id==10?.61:.86;
} else if(id==12) {
    // Preserve a narrow warm glint on the darkest locks without a
    // broad grey reflection across the scalp.
    dye*=.62+.63*grain+.18*micro;
    Spec=.085+.052*grain;
    Rough=.55+.13*micro;
} else if(id==13) {
    Rough=.26;
}
Bump=normalize(normal);
return saturate(dye*(.53+.47*ao));
