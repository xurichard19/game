// Metre-scale grain and relief on the High Wynd inn's joinery, masonry and fittings.
// A second UV set carries finish ID and local visibility from the workshop.
struct Surface {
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
float2 q=p.xy+float2(.47,-.86)*p.z;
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
    const float3 rate=float3(.49,.49,-.59);
    float3 P=p*rate, X=dx*rate, Y=dy*rate;
    float3 stone=RockColor.SampleGrad(RockColorSampler,P.yz,X.yz,Y.yz).rgb*w.x
                +RockColor.SampleGrad(RockColorSampler,P.xz,X.xz,Y.xz).rgb*w.y
                +RockColor.SampleGrad(RockColorSampler,P.xy,X.xy,Y.xy).rgb*w.z;
    float2 a=RockNormal.SampleGrad(RockNormalSampler,P.yz,X.yz,Y.yz).rg*2.-1.;
    float2 b=RockNormal.SampleGrad(RockNormalSampler,P.xz,X.xz,Y.xz).rg*2.-1.;
    float2 c=RockNormal.SampleGrad(RockNormalSampler,P.xy,X.xy,Y.xy).rg*2.-1.;
    float3 cut=w.x*float3(0.,a.x,-a.y)+w.y*float3(b.x,0.,-b.y)+w.z*float3(c,0.);
    float2 grain=mul(Parameters.TangentToWorld,cut).xy;
    float2 seam=float2(dot(p.xy,float2(.34,.23)),p.z+.29*p.y-.14*p.x);
    float strata=f.noise(seam*float2(.92,2.11));
    float wash=f.noise(p.xy*1.19+.089*p.z+.07*strata);
    float3 lichen=LichenColor.SampleGrad(LichenColorSampler,q*.235,
        (dx.xy+float2(.47,-.86)*dx.z)*.235,(dy.xy+float2(.47,-.86)*dy.z)*.235).rgb;
    float value=dot(stone,float3(7.,17.,4.));
    float moss=smoothstep(.38,.84,.28*normal.z+3.5*(lichen.g-lichen.b)+.36*wash+.35*(1.-ao));
    float wet=smoothstep(.46,.82,wash+.23*strata+.36*(1.-value))*(1.-moss);
    float3 basalt=tint*clamp(value,.26,1.76)*(.48+.94*strata)*(1.-.4*wet);
    float3 col=lerp(basalt,lichen*float3(.42,.51,.19),moss);
    Rough=lerp(.58+.22*strata,.161+.12*value,wet)+.16*moss;
    Spec=.27+.14*wet-.12*moss;
    Bump=normalize(float3(grain*1.26,1.));
    // The thin film on exposed ridges picks up the grey sky at a grazing angle.
    float rim=1.-saturate(dot(mul(Parameters.TangentToWorld,Eye),Bump));
    Glow=float3(.017,.02,.024)*rim*rim*rim*wet*ao;
    return col*(.29+.71*ao);
}
float nearDetail=1.-smoothstep(.001,.0075,px);
float high=1.-smoothstep(.004,.035,px);
float weather=f.noise(q*3.7);
// Close grain vanishes below a pixel, so avoid evaluating its hashes there.
float m=0.;
float2 grit=0.;
[branch] if (high>0.) m=(f.noise(q*34.)-.5)*high;
[branch] if (nearDetail>0.) grit=(float2(f.noise(q*179.),f.noise(q.yx*257.))-.5)*nearDetail;
float n=grit.x;
float3 col=tint;
float2 slope=grit*.093;
Rough=.57;
Spec=.29;

[branch] if(id==32 || id==27 || id==43 || id==45 || id==46) {
    // The two scans share a physical scale across trim, joints and whole walls.
    bool flags=id==43;
    float rate=flags?.78:.63;
    float3 rock=RockColor.SampleGrad(RockColorSampler,uv*rate,ux*rate,uy*rate).rgb;
    float2 relief=RockNormal.SampleGrad(RockNormalSampler,uv*rate,ux*rate,uy*rate).rg*2.-1.;
    float3 growth=LichenColor.SampleGrad(LichenColorSampler,uv*.42+float2(.23,.96),ux*.42,uy*.42).rgb;
    float lightness=dot(rock,float3(.3,.59,.11));
    float cut=clamp(lightness*29.,.23,1.87);
    float pore=.25*(1.-cut)+.14*m+.055*n;
    float moss=smoothstep(.048,.155,growth.g-growth.b+.084*(1.-ao)+.034*pore);
    slope=relief*(flags?.82:1.06)+grit*.125;
    col=tint*(.14+.85*cut)*(.78+.31*weather+.21*m+.13*n);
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
        float damp=saturate(.37*foot+.77*rain);
        float mat=moss*saturate(.105+.64*damp+.81*(1.-ao));
        col*=lerp(float3(.96,.99,1.),float3(.42,.483,.452),damp);
        col=lerp(col,growth*float3(.37,.43,.28),mat)+float3(.042,.038,.028)*bloom;
        // Charcoal mould spreads up from splash zones and collects in recesses.
        // Dry colonies mute glints while narrow runnels remain reflective.
        float spores=basin+.34*streak+.24*weather+.18*m+.22*moss+.51*(1.-ao);
        float colony=wall*smoothstep(1.24,1.59,spores+.42*foot);
        col*=lerp(1.,float3(.108,.155,.108),colony);
        Rough=clamp(.69-.45*damp+.18*mat+.105*m+.13*n+.29*colony,.21,.93);
        Spec=.29+.16*damp-.12*mat-.21*colony;
    }
    if(flags) {
        // Water settles in the hollows first. The drier crowns scatter
        // skylight instead of carrying one unbroken mirror down a stair.
        float tide=.71*f.noise(p.xy*float2(.64,1.05)+.14*weather)+.29*f.noise(p.xy*.224+.031*m);
        float fall=.67*tide+.33*weather+pore+.19*(1.-ao)-.22*growth.g;
        // Cut a distinct meniscus round the shallow pools. Keep runoff out
        // of vertical joints and attenuate the edge at grazing distance.
        float lip=.04+.065*(1.-high);
        float pool=smoothstep(.504-lip,.504+lip,fall)*smoothstep(.58,.94,abs(Parameters.TangentToWorld[2].z));
        col*=.274-.17*pool;
        col=lerp(col,growth*float3(.24,.29,.14),moss*(.13+.49*(1.-ao)));
        Spec=lerp(.26,.46,pool);
        Rough=lerp(.465+.16*pore,.058+.076*weather,pool);
        slope*=1.-.89*pool;
        // The small sky reflection breaks into slivers on chipped wet
        // crowns. Keep it visible where SSR loses the source at the horizon.
        float3 ray=mul(Parameters.TangentToWorld,Eye);
        float graze=1.-saturate(abs(ray.z)+dot(ray.xy,slope));
        float glint=smoothstep(.525,.719,fall+.24*dot(ray.xy,relief));
        Glow=float3(.096,.121,.142)*graze*graze*pool*glint*ao;
    }
    if(id==27 || id==46) {
        col=tint*(.44+.43*cut)*(.83+.31*weather);
        Rough=.264+.18*weather+.092*m;
        slope*=.43;
        Spec=.4;
    }
    if(id==45 || id==46) {
        // Scale the courses in metres, then soften the joints below a pixel.
        // The broad finish continues around corners behind hand-cut dressings.
        bool slate=id==46;
        float2 w=uv+(weather-.5)*float2(.032,.022)+float2(.098,.052)*pore;
        float bed=slate?.194:.289;
        float row=floor(w.y/bed);
        float offset=f.hash(row.xx+3.27);
        float breadth=slate?.293:.526+.211*offset;
        float2 bond=float2(w.x/breadth+offset*5.73,w.y/bed);
        float shade=f.hash(floor(bond));
        float2 tile=frac(bond);
        float2 d=min(tile,1.-tile)*float2(breadth,bed);
        float joint=slate?.003:.008;
        float aa=clamp(px*.53,.001,.045);
        float visible=1.-smoothstep(.036,.147,px);
        float radius=slate?.006:.017+.032*shade;
        float edge=radius-length(max(radius-d,0.));
        float seam=(1.-smoothstep(joint-aa,joint+aa,edge))*visible;
        float2 chamfer=(1.-smoothstep(.001,.021+aa,d))*sign(tile-.5)*visible;
        if(slate) {
            // Overlapping slates have a sharper lower lip and pale worn edge.
            chamfer.y*=tile.y<.5?1.:.2;
            float overlap=1.-smoothstep(.71,1.,tile.y);
            col*=1.+visible*(overlap*.31-.23+(shade-.5)*.43-.28*chamfer.y);
            col*=lerp(float3(.72,.79,.82),float3(1.21,1.17,1.08),f.noise(p.xy*.079+.01*p.z));
            Rough+=.11*(shade-.5)*visible;
        } else {
            col*=1.+(shade-.5)*.48*visible;
            col=lerp(col,float3(.085,.087,.074)*(.36+weather),seam*.51);
        }
        slope+=chamfer*(slate?.51:.86);
        col*=1.-seam*.56;
        Occlusion*=1.-seam*.52;
        Rough=lerp(Rough,.76,seam*.74);
    }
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
    float3 wood=OakColor.SampleGrad(OakColorSampler,uv*rate,ux*rate,uy*rate).rgb;
    slope=OakNormal.SampleGrad(OakNormalSampler,uv*rate,ux*rate,uy*rate).rg*1.6-.8;
    float fibres=(f.noise(uv*float2(11.,428.))-.5)*nearDetail;
    float streak=(f.noise(uv*float2(3.71,88.)+float2(0.,.16*weather))-.5)*high;
    float worn=smoothstep(.52,.91,weather+.35*m+.31*fibres);
    float value=.212+8.7*dot(wood,float3(.43,.42,.15));
    col=tint*float3(.951,1.105,1.29)*value*(1.+.36*fibres+.16*n+.305*streak);
    col=lerp(col,col*.65+float3(.034,.031,.025),worn*.48);
    slope.y+=fibres*.11+.086*streak;
    Rough=.427+.146*weather+.147*fibres+.122*m;
    Spec=.29;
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
    // The hazy shelf and back wall shift by different amounts behind each
    // diamond. World-space viewing direction projected onto the plane of the inn.
    float2 across=float2(dot(Eye.xy,float2(.95,.312)),-Eye.z);
    float2 ray=across/max(.42,dot(Eye.xy,float2(-.312,.95)));
    float2 ripple=float2(.025*m,.009*n)+.025*(uneven-.5)+.022*bevel;
    float2 through=pane+.52*ray+ripple;
    float room=.41+.18*sin(through.x*4.+1.45*sin(through.y*2.9))+.125*uneven;
    float flame=pow(saturate(.5+.5*sin(through.x*5.7+1.33*sin(through.y*1.51))),4.);
    float wick=smoothstep(.062,.23,tint.r);
    float3 glow=tint*float3(1.41,.90,.52)*(1.+wick*.88);
    // A single low rushlight behind the inn's shop glass.
    if(id==42) glow*=low?.46:.24;
    if(low) {
        float2 shelf=glass+ray*.16+ripple;
        float bottle=frac(shelf.x*5.8)-.5;
        float pick=f.hash(floor(shelf.x*5.8).xx);
        float fromBase=shelf.y-.229;
        float h=fromBase/(.24+.125*pick);
        float r=lerp(.275,.092,smoothstep(.35,.64,h));
        float obscured=(1.-smoothstep(r-.11,r+.16,abs(bottle)))*(1.-smoothstep(.89,1.04,h))
                       *smoothstep(-.065,.025,fromBase)*smoothstep(.18,.46,pick);
        float plank=1.-smoothstep(.008,.067,abs(fromBase+.026));
        float shadow=1.-.78*max(plank,obscured);
        float vignette=1.-.5*smoothstep(.47,.91,length(glass-float2(.88,.775)));
        float2 pool=through-float2(-2.079,1.747);
        flame=.48*flame+.89*exp(-dot(pool,pool)*5.7);
        glow*=shadow*vignette*(.62+.458*uneven);
    }
    float3 sky=float3(.014,.023,.038)*max(.12,.8+Eye.z+bevel*.6);
    Glow=glow*(room+.89*flame+.113*m+.062*n)*(1.-.267*bevel)+sky;
    col=float3(.037,.031,.023);
    slope+=float2(m*.07,uneven*.062);
    Rough=.158+.16*weather;
    Spec=.455;
    ao=1.;
}
else if(id==41) {
    // Still water just inside the fired clay rim.
    Rough=.085;
    Spec=.32;
    slope=grit*.004;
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
