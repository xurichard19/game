// Metre-scale grain and relief on the High Wynd inn's joinery, masonry and fittings.
// A second UV set carries finish ID and local visibility from the workshop.
struct Surface {
    float hash(float2 p) {
        float3 a=frac(p.xyx*float3(.1031,.1030,.0973));
        a+=dot(a,a.yzx+33.33);
        return frac((a.x+a.y)*a.z);
    }
    float noise(float2 p) {
        float2 i=floor(p), w=frac(p);
        w=w*w*(3.-2.*w);
        return lerp(lerp(hash(i),hash(i+float2(1,0)),w.x),
                    lerp(hash(i+float2(0,1)),hash(i+1),w.x),w.y);
    }
} f;
int id=(int)round(Finish.x);
float2 uv=Coord;
float3 tint=pow(max(.005,Paint.rgb),2.2);
float3 p=Pos*.01;
float2 q=p.xy+float2(.47,-.86)*p.z;
float px=max(length(ddx(p)),length(ddy(p)));
float nearDetail=1.-smoothstep(.001,.0075,px);
float high=1.-smoothstep(.004,.035,px);
float weather=f.noise(q*3.7);
float m=(f.noise(q*34.)-.5)*high;
float n=(f.noise(q*179.)-.5)*nearDetail;
float2 grit=(float2(n,(f.noise(q.yx*257.)-.5)*nearDetail));
float ao=clamp(Finish.y,.05,1.);
float3 col=tint;
float2 slope=grit*.093;
Rough=.57;
Spec=.29;
Metal=0.;
Occlusion=ao;
Glow=0.;

if(id==32 || id==27 || id==39 || id==43 || id==45 || id==46) {
    // Layer clean fractured stone with flecks of lichen where the joints hold rain.
    bool flags=id==43;
    float2 coord=uv*(flags?.74:.64);
    float3 rock=RockColor.Sample(RockColorSampler,coord).rgb;
    float2 relief=RockNormal.Sample(RockNormalSampler,coord).rg*2.-1.;
    float3 growth=LichenColor.Sample(LichenColorSampler,uv*.47+float2(.23,.96)).rgb;
    float stain=saturate(.31*(1.-weather)+.6*(1.-ao)+.09*m);
    float moss=smoothstep(.033,.114,growth.g-growth.b+.049*stain+.018*m);
    float lightness=dot(rock,float3(.3,.59,.11));
    float height=flags ? uv.x : uv.y;
    float damp=flags ? .42+.54*weather : .42*(1.-smoothstep(-.09,.62,height));
    col=tint*(.40+min(lightness*14.,1.28))*(.85+.24*weather+.15*m+.09*n);
    col=lerp(col,float3(.064,.075,.033)*(.44+2.*growth.g),moss*(.21+.86*stain));
    if(id==32 || id==45) {
        // Rain has leached the lower courses, leaving fine dark runs.
        float2 run=float2(dot(p.xy,float2(.95,.312))*8.,p.z*.63);
        float catchment=f.noise(p.xy*.41+.038*p.z)+.37*f.noise(p.xy*1.99+p.z*.058);
        float runoff=smoothstep(.56,1.12,catchment+.17*m);
        float rain=smoothstep(.46,.91,f.noise(run+.063*weather)+.15*m)*(.36+.74*runoff);
        col*=lerp(float3(1.04,1.025,.99),float3(.59,.655,.586),runoff*(.83-.37*ao));
        damp=saturate(damp+.46*rain+.18*(1.-ao));
        col*=lerp(float3(.94,.96,1.),float3(.65,.71,.67),rain);
    }
    col*=1.-.39*damp;
    slope=relief*(flags?.59:.71)+grit*.112;
    Spec=.285+.14*damp;
    Rough=clamp(.732+.084*m+.19*n-.51*damp,.19,.89);
    if(flags) {
        float tide=.71*f.noise(p.xy*float2(.64,1.05)+.17*weather)+.29*f.noise(p.xy*.224+.031*m);
        float pool=smoothstep(.37,.71,.56*tide+.44*weather+.14*m+.22*(1.-ao));
        col*=.78-.35*pool;
        Spec=lerp(.39,.51,pool);
        Rough=lerp(Rough,.105+.057*weather,pool);
        slope*=1.-.84*pool;
    }
    if(id==27) {
        col=tint*(.63+6.*lightness);
        Rough=.33+.23*weather;
    }
    if(id==45 || id==46) {
        // Scale the courses in metres, then soften the joints below a pixel.
        // The broad finish continues around corners behind hand-cut dressings.
        bool slate=id==46;
        float2 w=uv+(weather-.5)*float2(.026,.017)+(m*.013+n*.008);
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
        float radius=slate?.006:.012+.025*shade;
        float edge=radius-length(max(radius-d,0.));
        float seam=(1.-smoothstep(joint-aa,joint+aa,edge))*visible;
        float2 chamfer=(1.-smoothstep(.001,.021+aa,d))*sign(tile-.5)*visible;
        float soot=f.noise(q*.41+.88*weather);
        if(slate) {
            // Each overlapping lower lip is weathered on its exposed side.
            chamfer.y*=tile.y<.5?1.:.2;
            float overlap=1.-smoothstep(.71,1.,tile.y);
            col=tint*(.46+min(lightness*6.,.74))*(.82+.37*weather);
            col*=1.+visible*(overlap*.23-.15+(shade-.5)*.29);
            slope*=.43;
            col*=lerp(float3(.76,.81,.85),float3(1.11,1.065,1.),f.noise(p.xy*.079+.01*p.z));
            Rough=.245+.165*weather+.09*shade+.041*m;
            Spec=.40;
        } else {
            col*=(.77+.36*soot)*(1.+(shade-.5)*.37*visible);
            col=lerp(col,float3(.095,.094,.083)*(.5+weather),seam*.35);
        }
        slope+=chamfer*(slate?.51:.68);
        col*=1.-seam*.56;
        Occlusion*=1.-seam*.52;
        Rough=lerp(Rough,.76,seam*.74);
    }
    if(id==39) {
        float3 lime=LimeColor.Sample(LimeColorSampler,uv*.29).rgb;
        col=(lime+.079)*tint*2.15;
        slope=LimeNormal.Sample(LimeNormalSampler,uv*.29).rg*1.19-.595;
        Rough=.88;
    }
}
else if(id==33) {
    // Along-grain coordinates follow the actual posts, rails and staves.
    float2 boards=uv*float2(.545,.407);
    float3 wood=OakColor.Sample(OakColorSampler,boards).rgb;
    slope=OakNormal.Sample(OakNormalSampler,boards).rg*1.42-.71;
    float fibres=(f.noise(uv*float2(11.,428.))-.5)*nearDetail;
    float streak=(f.noise(uv*float2(3.71,88.)+float2(0.,.16*weather))-.5)*high;
    float worn=smoothstep(.52,.91,weather+.35*m+.31*fibres);
    float value=.212+8.7*dot(wood,float3(.43,.42,.15));
    col=tint*float3(.951,1.105,1.29)*value*(1.+.36*fibres+.16*n+.305*streak);
    col=lerp(col,col*.65+float3(.044,.036,.026),worn*.57);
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
    float3 glow=tint*float3(2.3,1.54,.94)*(1.+wick*1.57);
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
