// Metre-scale grain and relief on the High Wynd inn's joinery, masonry and fittings.
// A second UV set carries finish ID and local visibility from the workshop.
struct Surface {
    float2 stepWave(float3 p,float4 foot,float time) {
        float age=time-foot.w;
        float3 d=p-foot.xyz;
        if(age<0. || age>.64 || abs(d.z)>.115 || dot(d.xy,d.xy)>.48) return 0.;
        float r=length(d.xy);
        float x=r-.08-age*.83;
        float ridge=sin(x*63.)*exp(-246.*x*x);
        return d.xy/max(.054,r)*ridge*(1.-smoothstep(.05,.64,age));
    }
    float2 drop(float2 cell,float seed,float time) {
        // Ease in from a flat surface and let the last crest die before
        // it can reach the cell boundary or the next drop starts.
        float t=frac(time*(1.04+seed*.62)+seed*27.);
        float2 d=frac(cell)-.5+.28*(frac(seed*float2(19.,71.))-.5);
        float r=length(d);
        float x=r-.28*t;
        float crest=saturate(1.-64.*x*x);
        float fade=smoothstep(0.,.13,t)*(1.-smoothstep(.16,.82,t));
        return d/max(.04,r)*(x*crest*crest*crest*fade);
    }
    float hash(float2 p) {
        float3 a=frac(p.xyx*float3(.1031,.1030,.0973));
        a+=dot(a,a.yzx+33.33);
        return frac((a.x+a.y)*a.z);
    }
    // Mix the four lattice corners together. Two integer avalanche rounds
    // give stable, non-periodic variation over negative and positive metres.
    float noise(float2 v) {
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
} f;
int id=(int)round(Finish.x);
float2 uv=Coord;
float3 tint=pow(max(.005,Paint.rgb),2.2);
float3 p=Pos*.01;
const float2 washAxis=float2(.47,-.86);
float2 q=p.xy+washAxis*p.z;
float3 dx=ddx(p),dy=ddy(p);
float2 ux=ddx(uv),uy=ddy(uv);
float px=max(length(dx),length(dy));
float ao=clamp(Finish.y,.05,1.);
Metal=0.;
Glow=0.;
Occlusion=ao;

// Crags rotate and scale independently. Project one continuous field over
// their joints, weighting each pair of axes by the smoothed surface normal.
[branch] if (id==48) {
    float3 normal=Parameters.TangentToWorld[2];
    float3 w=normal*normal;
    w*=w;
    w/=max(.001,w.x+w.y+w.z);
    // Continuous basalt fabric across the crag roots and the terrain.
    // Use the flow plane and texture scale from M_Moor and Escarpments.
    const float3 axis=float3(.085,-.038,1.);
    float level=dot(p,axis);
    float3 P=float3(p.xy,-level)*.239;
    float3 X=float3(dx.xy,-dot(dx,axis))*.239, Y=float3(dy.xy,-dot(dy,axis))*.239;
    float3 stone=StrataColor.SampleGrad(RockColorSampler,P.yz,X.yz,Y.yz).rgb*w.x
                +StrataColor.SampleGrad(RockColorSampler,P.xz,X.xz,Y.xz).rgb*w.y
                +StrataColor.SampleGrad(RockColorSampler,P.xy,X.xy,Y.xy).rgb*w.z;
    float2 a=StrataNormal.SampleGrad(RockNormalSampler,P.yz,X.yz,Y.yz).rg*2.-1.;
    float2 b=StrataNormal.SampleGrad(RockNormalSampler,P.xz,X.xz,Y.xz).rg*2.-1.;
    float2 c=StrataNormal.SampleGrad(RockNormalSampler,P.xy,X.xy,Y.xy).rg*2.-1.;
    float3 cut=w.x*float3(0.,a.x,-a.y)+w.y*float3(b.x,0.,-b.y)+w.z*float3(c,0.);
    float2 grain=mul(Parameters.TangentToWorld,cut).xy;
    float2 seam=float2(dot(p.xy,float2(.34,.23)),level);
    float strata=f.noise(seam*float2(.92,2.11));
    float wash=f.noise(p.xy*1.19+.089*p.z+.07*strata);
    float3 lichen=LichenColor.SampleGrad(LichenColorSampler,q*.235,
        (dx.xy+float2(.47,-.86)*dx.z)*.235,(dy.xy+float2(.47,-.86)*dy.z)*.235).rgb;
    float value=dot(stone,float3(1.38,4.05,.57));
    float moss=smoothstep(.43,.91,.35*normal.z+2.9*(lichen.g-lichen.b)+.36*wash+.35*(1.-ao));
    float wet=smoothstep(.51,.94,wash+.23*strata+.36*(1.-value))*(1.-moss);
    float3 basalt=tint*clamp(value,.16,2.2)*(.36+1.03*strata)*(1.-.52*wet);
    // Rust-coloured inclusions accumulate at the edge of the wet strata.
    float iron=smoothstep(.61,.88,strata+.24*(stone.r-stone.b));
    basalt*=lerp(float3(.93,.97,1.),float3(1.24,.97,.71),iron);
    float3 col=lerp(basalt,lichen*float3(.28,.31,.18),moss);
    Rough=lerp(.63+.22*strata,.164+.11*value,wet)+.12*moss;
    Spec=.27+.14*wet-.12*moss;
    Bump=normalize(float3(grain*1.46,1.));
    // Basalt darkens on the open faces in driving rain.
    float exposed=RainStrength*saturate(normal.z+.46)*(1.-moss);
    col*=1.-.26*exposed;
    Rough=lerp(Rough,.244,exposed*.73);
    return col*(.29+.71*ao);
}
float nearDetail=1.-smoothstep(.001,.0075,px);
float high=1.-smoothstep(.004,.035,px);
// On a round drum the wash plane can turn edge-on and stretch a single
// texel across several courses. Crossfade to a perpendicular projection
// there, keeping both fields anchored to the world across masonry joints.
const float2 crossAxis=float2(.86,.47);
float2 across=p.xy+crossAxis*p.z;
float coverage=abs(dot(Parameters.TangentToWorld[2],float3(-washAxis,1.)));
float crossFade=(id==32 || id==45) ? 1.-smoothstep(.12,.405,coverage) : 0.;
float weather=f.noise(q*3.7);
// Close grain vanishes below a pixel, so avoid evaluating its hashes there.
float m=0.;
float2 grit=0.;
[branch] if (high>0.) m=(f.noise(q*34.)-.5)*high;
[branch] if (nearDetail>0.) grit=(float2(f.noise(q*179.),f.noise(q.yx*257.))-.5)*nearDetail;
[branch] if (crossFade>0.) {
    weather=lerp(weather,f.noise(across*3.7),crossFade);
    if (high>0.) m=lerp(m,(f.noise(across*34.)-.5)*high,crossFade);
    if (nearDetail>0.) grit=lerp(grit,(float2(f.noise(across*179.),f.noise(across.yx*257.))-.5)*nearDetail,crossFade);
}
float n=grit.x;
float3 col=tint;
float2 slope=grit*.093;
Rough=.57;
Spec=.29;

[branch] if(id==32 || id==27 || id==43 || id==45) {
    // Course heights stay fixed on each facade. Lichen and fractures cross
    // instance boundaries, so adjacent flags do not repeat a single stain.
    bool flags=id==43;
    float rate=flags?.78:.63;
    float3 rock=RockColor.SampleGrad(RockColorSampler,uv*rate,ux*rate,uy*rate).rgb;
    float2 relief=RockNormal.SampleGrad(RockNormalSampler,uv*rate,ux*rate,uy*rate).rg*2.-1.;
    float2 qx=dx.xy+washAxis*dx.z, qy=dy.xy+washAxis*dy.z;
    float3 growth=LichenColor.SampleGrad(LichenColorSampler,q*.42+float2(.23,.96),qx*.42,qy*.42).rgb;
    [branch] if (crossFade>0.) {
        float3 other=LichenColor.SampleGrad(LichenColorSampler,across*.42+float2(.23,.96),
            (dx.xy+crossAxis*dx.z)*.42,(dy.xy+crossAxis*dy.z)*.42).rgb;
        growth=lerp(growth,other,crossFade);
    }
    float lightness=dot(rock,float3(.3,.59,.11));
    float cut=clamp(lightness*29.,.23,1.87);
    float pore=.25*(1.-cut)+.14*m+.055*n;
    float moss=smoothstep(.048,.155,growth.g-growth.b+.084*(1.-ao)+.034*pore);
    slope=relief*(flags?.82:1.06)+grit*.125;
    col=tint*(.14+.85*cut)*(.78+.31*weather+.21*m+.13*n);
    [branch] if(id==45) {
        // Trace the 4K rubble height field only where the mortar is resolved.
        // Cast from the stone face into the joints and interpolate the crossing.
        float2 scale=float2(.334,-.334);
        float2 st=uv*scale, sx=ux*scale, sy=uy*scale;
        float3 view=mul(Parameters.TangentToWorld,Eye);
        float depth=(1.-smoothstep(.005,.018,px))*smoothstep(.14,.42,abs(view.z));
        [branch] if(depth>0.) {
            float2 stepUV=view.xy*scale*(.059*depth/max(.28,abs(view.z)));
            float2 origin=st+.215*stepUV;
            float prior=1.-RubbleHeight.SampleGrad(RockNormalSampler,origin,sx,sy).r;
            float hit=1.;
            [loop] for(int k=1;k<=8;k++) {
                float t=k*.125;
                float gap=1.-t-RubbleHeight.SampleGrad(RockNormalSampler,origin-stepUV*t,sx,sy).r;
                if(gap<=0.) {
                    hit=t+.125*gap/max(.0001,prior-gap);
                    break;
                }
                prior=gap;
            }
            st=origin-hit*stepUV;
        }
        float3 masonry=RubbleColor.SampleGrad(RockColorSampler,st,sx,sy).rgb;
        float2 chisels=RubbleNormal.SampleGrad(RockNormalSampler,st,sx,sy).rg*2.-1.;
        float2 mask=RubbleARM.SampleGrad(RockNormalSampler,st,sx,sy).rg;
        float body=dot(masonry,float3(.22,.7,.08));
        float cavity=1.-smoothstep(.12,.56,mask.x);
        float3 stone=lerp(body.xxx,masonry*float3(.84,.98,1.4),.58);
        col=tint*stone*(3.55+1.04*weather)*(.79+.24*cut)*(1.-.38*cavity);
        slope=float2(chisels.x,-chisels.y)*.91+relief*.22+grit*.09;
        Occlusion*=.4+.6*saturate(mask.x*1.78);
        pore+=.19*cavity+.24*(.5-mask.y);
    } else {
        // A finer cleft cuts across the broad, dark whinstone slab.
        float2 st=uv*1.23+float2(.38,.72);
        float3 chip=StrataColor.SampleGrad(RockColorSampler,st,ux*1.23,uy*1.23).rgb;
        float2 gritN=StrataNormal.SampleGrad(RockNormalSampler,st,ux*1.23,uy*1.23).rg*2.-1.;
        float2 pits=StrataARM.SampleGrad(RockNormalSampler,st,ux*1.23,uy*1.23).rg;
        float value=dot(chip,float3(1.38,4.05,.57));
        col*=lerp(float3(1.,1.,1.),chip*float3(4.,6.5,10.6),.37);
        slope+=gritN*(flags?.49:.72);
        pore+=.29*(1.-pits.x)+.105*(1.-value);
        Occlusion*=.38+.62*pits.x;
    }
    if(id==32 || id==45) {
        // Runoff follows gravity across stone courses. The local vertical UV
        // starts at each building's sill, even on the steep streets.
        float wall=1.-smoothstep(.34,.82,abs(Parameters.TangentToWorld[2].z));
        float2 run=float2(dot(p.xy,float2(.86,.51))*6.4,p.z*.58);
        float streak=f.noise(run+.11*weather);
        float basin=f.noise(p.xy*.51+.079*p.z)+.37*f.noise(p.xy*1.99+p.z*.092);
        float seep=basin+.36*streak+pore+.30*(1.-ao);
        float rain=smoothstep(.76,1.34,seep);
        float bloom=saturate(1.-abs(seep-.78)*5.)*smoothstep(.12,.31,growth.r);
        float foot=1.-smoothstep(-.08,1.48,uv.y+.39*(weather-.5)+.23*m);
        // Water collects on the top of a course before trailing down the
        // exposed face. Leave a lighter mineral line at the drying front.
        float channel=smoothstep(.53,.82,streak+.095*m+.16*(1.-ao));
        float flush=RainStrength*(.16+.41*channel)*(.37+.63*ao);
        float damp=saturate(.38*foot+.72*rain+flush);
        float mat=moss*saturate(.105+.64*damp+.81*(1.-ao));
        col*=lerp(float3(.96,.99,1.),float3(.42,.483,.452),damp);
        col=lerp(col,growth*float3(.37,.43,.28),mat)+float3(.042,.038,.028)*bloom;
        // Charcoal mould spreads up from splash zones and collects in recesses.
        // Dry colonies mute glints while narrow runnels remain reflective.
        float spores=basin+.34*streak+.24*weather+.18*m+.22*moss+.51*(1.-ao);
        float colony=wall*smoothstep(1.24,1.59,spores+.42*foot);
        float wash=wall*channel*smoothstep(.24,.81,damp)*(1.-.72*colony);
        col*=lerp(1.,float3(.16,.20,.15),colony)*(1.-.24*wash);
        col+=float3(.025,.023,.017)*wall*(1.-RainStrength)*channel*saturate(1.-abs(damp-.45)*10.);
        Rough=clamp(.69-.45*damp+.18*mat+.105*m+.13*n+.29*colony,.21,.93);
        Rough=lerp(Rough,.216,.56*wash);
        Spec=max(.08,.29+.12*damp-.12*mat-.21*colony);
    }
    if(flags) {
        // Broad hollows collect a film of water. Keep the pores in the
        // surface normal without cutting a sharp puddle edge around each one.
        float tide=.71*f.noise(p.xy*float2(.64,1.05)+.14*weather)+.29*f.noise(p.xy*.224+.031*m);
        float fall=.78*tide+.22*weather+.29*pore+.12*(1.-ao)-.16*growth.g;
        float up=smoothstep(.58,.94,abs(Parameters.TangentToWorld[2].z));
        // The covered passage crosses the lane 21 metres uphill from the inn.
        // Its lee stays pale while water runs off the broken west gutter.
        float2 lane=p.xy-float2(-61.,-191.);
        float2 local=float2(dot(lane,float2(.99705,.07670)),dot(lane,float2(-.07670,.99705)));
        float shelter=1.-smoothstep(1.18,2.04,max(abs(local.x-21.),abs(local.y)*.46)+.25*m);
        float drip=1.-smoothstep(.16,.76,length(local-float2(19.32,-2.89))+.1*m);
        float open=up*(1.-.85*shelter);
        float pool=smoothstep(.335,.702,fall+.13*RainStrength+.23*drip)*open;
        col*=lerp(.36,.18,pool)*(1.+.26*shelter);
        col=lerp(col,growth*float3(.24,.29,.14),moss*(.13+.49*(1.-ao)));
        // Water reflects the actual sky, lamps and surrounding stone.
        // Broaden distant highlights as the normal detail falls below a pixel.
        Spec=lerp(.31,.27,pool);
        Rough=lerp(.449+.105*pore+.16*shelter,.096+.051*weather+.052*RainStrength,pool)+.06*(1.-high);
        slope*=1.-.81*pool;
        // Resolve individual drops only while each side of the crest
        // spans a pixel. Beyond that the film just broadens the highlight.
        [branch] if(RainStrength>0. && px<.012 && pool>.16) {
            float2 cell=p.xy*3.65;
            float seed=f.hash(floor(cell));
            float show=step(seed,.19+.73*RainStrength)*smoothstep(.16,.76,pool);
            float3 normal=mul(Parameters.TangentToWorld,float3(f.drop(cell,seed,TimeSec),0.));
            slope+=normal.xy*.28*show*(1.-smoothstep(.003,.012,px));
        }
    }
    if(id==27) {
        col=tint*(.44+.43*cut)*(.83+.31*weather);
        Rough=.264+.18*weather+.092*m;
        slope*=.43;
        Spec=.4;
    }
}
// Follow the eave on either pitch. Steep roofs use local height for V.
// The narrow caps and turret courses already have modelled lower lips.
else if(id==46) {
    float2 tile=uv*float2(.267,-.229);
    float2 tx=ux*float2(.267,-.229),ty=uy*float2(.267,-.229);
    float3 slate=SlateColor.SampleGrad(RockColorSampler,tile,tx,ty).rgb;
    float2 sn=SlateNormal.SampleGrad(RockNormalSampler,tile,tx,ty).rg*2.-1.;
    float2 sa=SlateARM.SampleGrad(RockNormalSampler,tile,tx,ty).rg;
    float wash=f.noise(p.xy*.19+p.z*.15);
    float mat=smoothstep(.52,.91,.64*wash+.36*weather+.34*(1.-ao));
    float mineral=dot(slate,float3(.24,.65,.11));
    col=tint*clamp(mineral*3.64,.22,1.72)*(.68+.42*weather+.23*wash);
    col*=lerp(float3(.84,.93,1.),float3(1.06,1.02,.83),mat);
    slope=sn*float2(.85,-.85)+grit*.074;
    Occlusion*=.31+.69*sa.x;
    Rough=clamp(.12+.36*sa.y+.18*mat+.08*m,.18,.76);
    Spec=.38-.13*mat;
}
else if(id==39) {
    float3 lime=LimeColor.SampleGrad(LimeColorSampler,uv*.29,ux*.29,uy*.29).rgb;
    // Vertical deposits on failing limewash below the timber frame.
    float drip=f.noise(float2(dot(p.xy,float2(3.94,5.81)),p.z*.64)+.13*weather);
    float soot=smoothstep(.69,1.11,drip*.81+.37*weather+.54*(1.-ao)+.26*m);
    col=(lime+.054)*tint*(1.38+.64*weather)*lerp(1.,float3(.19,.21,.172),soot);
    slope=LimeNormal.SampleGrad(LimeNormalSampler,uv*.29,ux*.29,uy*.29).rg*1.48-.74;
    Rough=.88;
}
else if(id==33) {
    // Along-grain coordinates follow the actual posts, rails and staves.
    const float2 rate=float2(.545,.407);
    float3 wood=BeamColor.SampleGrad(RockColorSampler,uv*rate,ux*rate,uy*rate).rgb;
    float2 checks=BeamARM.SampleGrad(RockNormalSampler,uv*rate,ux*rate,uy*rate).rg;
    slope=BeamNormal.SampleGrad(RockNormalSampler,uv*rate,ux*rate,uy*rate).rg*1.85-.925;
    float fibres=(f.noise(uv*float2(11.,428.))-.5)*nearDetail;
    float streak=(f.noise(uv*float2(3.71,88.)+float2(0.,.16*weather))-.5)*high;
    float worn=smoothstep(.43,.92,weather+.35*m+.31*fibres+.12*streak);
    float3 value=.12+float3(10.3,13.6,18.8)*wood;
    col=tint*value*(1.+.36*fibres+.16*n+.305*streak);
    float rain=f.noise(float2(dot(p.xy,float2(1.9,3.7)),p.z*.39));
    float damp=smoothstep(.38,.92,rain+.33*(1.-ao)-.16*streak);
    col=lerp(col,col*.55+float3(.052,.057,.053),worn*.62)*(1.-.39*damp);
    Occlusion*=.21+.79*checks.r;
    slope.y+=fibres*.11+.086*streak;
    Rough=.197+.65*checks.g+.147*fibres+.122*m-.24*damp;
    Spec=.29+.083*damp;
}
else if(id==25 || id==34 || id==38) {
    // Dark scale on iron, verdigris in copper seams and worn, bright brass.
    float scale=saturate((1.-ao)*.84+.35*(1.-weather)+.36*m+.21*n);
    float scratches=smoothstep(.77,.96,f.noise(uv*float2(21.,514.)))*nearDetail;
    float3 patina=id==34?float3(.053,.026,.014):float3(.022,.066,.053);
    float dull=smoothstep(.38,.84,scale);
    col=lerp(tint*(.875+.23*m+.11*n),patina,dull*.71);
    col+=scratches*.097;
    slope=grit*.106+float2(.043*m,scratches*.19);
    Metal=.862-.39*dull;
    Rough=(id==34?.318:.242)+.22*scale+.075*m+.148*n;
    Spec=.42;
    Glow=col*(id==25?.043:.012)*ao;
}
else if(id==23 || id==42) {
    // Blown glass reflects the overcast sky. The lead lattice is actual geometry.
    float2 pane=uv+float2(.008*m,.011*n);
    bool low=id==42 && uv.y<3.;
    float2 glass=low?uv-float2(-3.12,.92):uv;
    float2 grid=(glass.x+float2(-1,1)*glass.y/1.47)*(9./1.76);
    float uneven=f.hash(floor(grid));
    float2 edge=abs(frac(grid)-.5);
    float bevel=smoothstep(.36,.5,max(edge.x,edge.y))*high;
    // The glazing turns with its bay, including on the opposite bank.
    float3 localEye=mul(Parameters.TangentToWorld,Eye);
    float2 ray=-localEye.xy/max(.39,abs(localEye.z));
    float2 ripple=float2(.025*m,.009*n)+.025*(uneven-.5)+.022*bevel;
    float2 through=pane+.52*ray+ripple;
    float room=.41+.18*sin(through.x*4.+1.45*sin(through.y*2.9))+.125*uneven;
    float flame=pow(saturate(.5+.5*sin(through.x*5.7+1.33*sin(through.y*1.51))),4.);
    float wick=smoothstep(.062,.23,tint.r);
    float3 glow=tint*float3(1.41,.90,.52)*(1.+wick*.88);
    // A single low rushlight behind the inn's shop glass.
    if(id==42) glow*=low?.46:.24;
    if(low) {
        float vignette=1.-.5*smoothstep(.47,.91,length(glass-float2(.88,.775)));
        float2 pool=through-float2(-2.079,1.747);
        flame=.48*flame+.89*exp(-dot(pool,pool)*5.7);
        glow*=vignette*(.62+.458*uneven);
    }
    float3 reflected=reflect(-Eye,Parameters.TangentToWorld[2]);
    float glancing=pow(1.-saturate(abs(localEye.z)),4.);
    float skyward=smoothstep(.08,.68,reflected.z+.12*(uneven-.5));
    float3 skylight=lerp(float3(.026,.025,.023),float3(.004,.007,.012),Moonlight);
    float3 sky=lerp(skylight,float3(.034,.043,.05),Overcast)*(.17+skyward+.37*bevel+glancing*1.47);
    // A deeper row of dark beams only interrupts lamplit panes.
    float lintel=smoothstep(.38,.47,abs(frac(through.y*.93)-.5));
    // A second set of uprights behind the lead moves more slowly than
    // the near casement. Leave the inn's real shelf unobstructed.
    float post=1.-smoothstep(.035,.106,abs(frac(through.x*.72+.25)-.5));
    glow*=1.-.46*max(lintel,post)*wick;
    Glow=glow*(room+.89*flame+.113*m+.062*n)*(1.-.267*bevel)+sky;
    col=float3(.037,.031,.023);
    slope+=float2(m*.07,uneven*.062);
    Rough=.158+.16*weather-.066*RainStrength;
    Spec=.455;
    ao=1.;
}
else if(id==49) {
    // Ivy is folded geometry. The UVs span one leaf along the midrib.
    // Two pairs of veins follow the lobes and disappear below a pixel.
    float footprint=max(length(ux),length(uy));
    float along=uv.x, across=abs(uv.y);
    float mainRib=across;
    float lobes=min(abs(.86*along-.51*across),abs(along+.09*across));
    float vein=min(mainRib,lobes);
    float width=lerp(.016,.004,saturate(length(uv)));
    float raised=1.-smoothstep(.001,width+footprint,vein);
    raised*=1.-smoothstep(.018,.087,footprint);
    float age=f.noise(p.xy*1.61+p.z*.71);
    float wax=f.noise(uv*18.)-.5;
    float3 green=lerp(float3(.32,.51,.45),float3(.63,.70,.41),age);
    col=tint*green*(.68+.32*ao+.17*wax+.2*m);
    col+=float3(.071,.077,.023)*raised*(.36+.64*ao);
    slope=grit*.09+float2(.03*wax,.089*sign(uv.y)*raised);
    Rough=.41+.23*age+.11*wax+.13*raised;
    Spec=.214;
}
else if(id==41) {
    // Puddles in the ruts and water left in bowls and troughs.
    Rough=.085+.091*RainStrength;
    Spec=.32;
    slope=grit*.004;
    [branch] if(px<.024) {
        float2 wave=.104*(f.stepWave(p,StepLeft,TimeSec)+f.stepWave(p,StepRight,TimeSec));
        if(RainStrength>0. && px<.014) {
            float2 cell=p.xy*3.22;
            wave+=f.drop(cell,f.hash(floor(cell)),TimeSec)*RainStrength*.56*(1.-smoothstep(.003,.014,px));
        }
        slope+=mul(Parameters.TangentToWorld,float3(wave,0.)).xy*(1.-smoothstep(.006,.024,px));
    }
    col*=.46;
}
else if(id==35 || id==40) {
    float lathe=(f.noise(float2(p.x*8.,p.z*393.))-.5)*nearDetail;
    float kiln=smoothstep(.7,.98,weather+.3*m+.29*n);
    col*=.88+.24*m+.18*n+.28*lathe-.23*kiln;
    Rough=(id==40?.716:.312)+.052*m+.073*lathe;
    Spec=id==40?.25:.455;
    slope=grit*.029+float2(.012*m,.038*lathe);
}
else if(id==36 || id==44) {
    float2 yarn=sin(uv*float2(2135.,2665.))*(1.-smoothstep(.00048,.002,px));
    slope=grit*.28+yarn*.064;
    col*=1.+.15*m+.19*n+.092*(yarn.x+yarn.y);
    Rough=.86;
    Spec=.177;
    Glow=col*.022;
    if(id==44) {
        // The damp end of the rag has a broken tide mark.
        float wet=1.-smoothstep(.519,.592,uv.y+.056*weather+.017*m);
        col*=saturate(1.-(.46-.21*weather-.20*m)*wet);
        Rough-=.21*wet;
    }
}
else {
    // Wet fallen leaves.
    col*=.92+.27*m+.22*n+.22*weather;
    Glow=col*.051*ao;
    Rough=.58+.14*m;
    Spec=.241;
}
Bump=normalize(float3(slope,1.));
return max(.0001,col*lerp(.23,1.,ao));
