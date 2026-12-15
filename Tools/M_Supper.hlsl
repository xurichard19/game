// RGB stores finish, colour variation and baked visibility. Keep the engine's
// interpolated tangent frame across the curves, including the rolled hem.
struct Finish {
    float hash(float2 p) {
        float3 v=frac(p.xyx*float3(.1031,.1030,.0973));
        v+=dot(v,v.yzx+33.33);
        return frac((v.x+v.y)*v.z);
    }
    float noise(float2 p) {
        float2 k=floor(p), t=frac(p);
        t=t*t*(3.-2.*t);
        return lerp(lerp(hash(k),hash(k+float2(1,0)),t.x),
                    lerp(hash(k+float2(0,1)),hash(k+1),t.x),t.y);
    }
    float stroke(float d,float halfWidth,float aa){
        return 1.-smoothstep(halfWidth-aa,halfWidth+aa,abs(d));
    }
} f;

int id=(int)round(Paint.r*255.);
float2 uv=Coord;
float2 p=(Pos.xy+float2(.61,-.79)*Pos.z)*.01;
float footprint=max(length(ddx(Pos)),length(ddy(Pos)))*.01;
float close=1.-smoothstep(.0006,.003,footprint);
float aa=clamp(footprint*.55,.00013,.004);
float m=f.noise(p*57.)-.5;
float n=f.noise(p*251.)-.5;
float fleck=(f.noise(p*850.)-.5)*close;
float2 grain=float2(fleck,f.noise(p.yx*703.)-.5)*close;
float3 col=0;
Metal=0.;
Spec=.32;
Rough=.62;
Occlusion=clamp(Paint.b,.06,1.);
Glow=0.;
float2 slope=grain*.06;
if(id==40 || id==41) {
    // Textile coordinates are pinned before the drape solver runs.
    float2 yarn=uv/.256+float2(.325,.11);
    float3 wool=Twill.Sample(TwillSampler,yarn).rgb;
    col=(wool*float3(.46,.61,.82)+float3(.004,.0022,.003))*(.94+.14*m+.23*fleck);
    if(id==41) {
        float2 sel=abs(uv);
        float edge=max(sel.x,sel.y);
        float stitch=f.stroke(edge-.6095,.00057,aa)*smoothstep(-.53,-.05,sin(min(sel.x,sel.y)*1380.));
        col=lerp(col*.58,float3(.24,.14,.057),stitch*close);
    }
    slope=grain*.31+float2(n,m)*.086;
    Rough=.9;
    Spec=.145;
}
else if(id>=50 && id<=52) {
    // Turned pewter and aged brass. Vary the polish along the tool marks.
    float wear=saturate(1.34*(1.-Occlusion)+.55*m+.45*n+.32*fleck);
    float turned=(f.noise(float2(uv.y*1124.,uv.x*9.))-.5)*close;
    float3 pewter=float3(.285,.292,.30);
    float3 brass=float3(.36,.182,.049);
    col=id==51 ? brass : (id==52 ? pewter*.22 : pewter);
    float scratch=smoothstep(.84,.95,f.noise(float2(uv.y*1760.+uv.x*33.,uv.x*23.)))*close;
    col*=1.+.19*n+.14*m+.15*turned+.13*fleck+.36*scratch;
    Rough=.286+.17*wear+.105*n+.095*turned+.18*scratch;
    Spec=.42;
    Metal=.86-.26*wear;
    col=lerp(col,float3(.031,.024,.015),wear*.64);
    slope=grain*.086+float2(m*.071,turned*.09+n*.052);
    if(id==50 && abs(uv.y-.099)<.0118) {
        // Two interlaced brass wires let into an oxidised belt.
        float y=uv.y-.099;
        float t=uv.x*62.83185;
        float strand=f.stroke(abs(y)-abs(sin(t))*.0065,.00085,aa);
        float rim=f.stroke(abs(y)-.009,.00055,aa);
        float metal=max(strand,rim);
        col=lerp(col*.325,brass*(1.15+.3*m),metal);
        Rough+=.07-.15*metal;
        slope.y+=.14*metal*sign(y);
    }
}
else if(id==53 || id==54) {
    col=id==53 ? float3(.008,.0024,.0008) : float3(.38,.21,.09);
    Rough=id==53 ? .105 : .29;
    slope*=.15;
}
else if(id==55 || id==56) {
    col=id==55 ? float3(.51,.337,.167)*(1.+m*.15+n*.06) : float3(.007,.003,.001);
    Rough=.48+.17*m;
    if(id==55) Glow=float3(.198,.047,.006)*smoothstep(.36,1.,Occlusion);
}
else if(id==60 || id==61) {
    // Reuse one mipmapped peel for three varieties. The dots and grain
    // follow the skin as the fruit turns around its stem.
    bool gold=Paint.g>.64;
    float2 q=float2(uv.x+(gold?.34:(id==61?.68:0.)),clamp(uv.y,.01,.99));
    float3 skin=Peel.Sample(PeelSampler,q).rgb;
    float blush=smoothstep(.16,.86,skin.r);
    float russet=smoothstep(.27,.46,abs(q.y-.51)+.059*(skin.b-.5));
    float3 lo=id==61?float3(.07,.15,.011):float3(.071,.002,.003);
    float3 hi=id==61?float3(.325,.365,.023):(gold?float3(.51,.139,.022):float3(.38,.033,.009));
    col=lerp(lo,hi,blush);
    col=lerp(col,float3(.27,.114,.028),russet*.77);
    col=lerp(col,float3(.59,.38,.16),skin.g*.76);
    col*=.91+.28*(skin.b-.5);
    Occlusion=.45+.55*smoothstep(.04,.42,q.y)-.53*smoothstep(.82,.99,q.y);
    slope=grain*.084+float2(skin.b-.5,skin.g)*.079;
    Rough=.227+.174*skin.b+.085*russet;
    Spec=.31;
    Glow=col*float3(.095,.073,.043)*smoothstep(.062,.44,q.y)*Occlusion;
}
else if(id>=62 && id<=64) {
    float vein=f.stroke(frac(uv.x*10.-abs(uv.y)*.74)-.5,.032,.03);
    col=id==62 ? float3(.066,.023,.006) :
        lerp(float3(.022,.059,.006),float3(.113,.151,.03),id==64 ? .9 : .19+.36*vein);
    col*=1.+.35*m+.53*n+.27*fleck;
    Rough=.61;
}
else if(id>=70) {
    float2 timber=uv*.87;
    float3 wood=OakColor.Sample(OakColorSampler,timber).rgb;
    float2 pores=OakNormal.Sample(OakNormalSampler,timber).rg*2.-1.;
    col=(.003+wood)*(id==70 ? float3(.7,.5,.36) : float3(.49,.35,.23));
    Rough=.5+.12*n+.15*m;
    Spec=.27;
    slope=pores*.62;
}
else {
    // Hand-painted cobalt vine on ivory slip, with fine pinholes in the glaze.
    float r=length(uv);
    float3 ink=float3(.002,.022,.068);
    col=id==65 ? float3(.30,.278,.236) : (id==66 ? ink : float3(.174,.062,.026));
    if (r>.103 && r<.133) {
        float a=atan2(uv.y,uv.x)*16.;
        float y=r-.118+.00038*n;
        float painted=f.stroke(y-.0036*sin(a),.00082,aa);
        float bud=length(float2(.007*cos(a),y-.007*sin(a)));
        painted=max(painted,f.stroke(bud,.00226,aa));
        painted=max(painted,f.stroke(abs(y)-.010,.00066,aa));
        col=lerp(col,ink*(1.+n*.3),painted);
    }
    col*=1.+.07*m+.058*n-.55*smoothstep(.32,.49,fleck);
    Rough=id==67 ? .74 : .268+.09*n+.05*m;
    Spec=.32*Occlusion;
    col*=lerp(.56,1.,smoothstep(.09,.82,Occlusion));
    slope*=.49;
}
Bump=normalize(float3(slope,1.));
return max(.0001,col*lerp(.046,1.,Occlusion*Occlusion));
