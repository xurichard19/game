// Opaque, default-lit water. Pooled spray uses the same sky, shadows and SSR as
// the river. Its upper red range carries a normal written by FRiverWake::Draw.
if (Paint.r>.5) {
    SurfaceNormal=normalize((Paint.rgb*255.-float3(192.,128.,128.))/float3(63.,127.,127.));
    Reflectance=.26;
    SurfaceRoughness=.085;
    Crevices=1.;
    return float3(.19,.27,.28);
}

struct Current {
    float hash(float2 p) {
        float3 q=frac(p.xyx*float3(.1031,.1030,.0973));
        q+=dot(q,q.yzx+33.33);
        return frac((q.x+q.y)*q.z);
    }
    // One compact radial kernel and its analytic XY derivatives. A triangular
    // lattice avoids the long straight seams of separable value noise.
    float3 kernel(float2 cell, float2 d) {
        float a=4.*hash(cell)-2.;
        float2 g=float2(1.-abs(a),a-sign(a)*max(0.,2.*abs(a)-2.));
        g*=rsqrt(max(.01,dot(g,g)));
        float s=max(0.,.5-dot(d,d));
        float b=dot(g,d);
        return s*s*s*float3(s*b,s*g-8.*b*d);
    }
    float3 band(float2 p, float2 axis, float stretch) {
        float2 across=float2(-axis.y,axis.x)*stretch;
        float2 q=float2(dot(p,axis),dot(p,across));
        float2 i=floor(q+.3660254*(q.x+q.y));
        float2 v=q-i+.2113249*(i.x+i.y);
        float2 j=(v.x>v.y)?float2(1,0):float2(0,1);
        float3 h=kernel(i,v)+kernel(i+j,v-j+.2113249)+kernel(i+1.,v-.5773503);
        return float3(.5+37.*h.x,14.*(axis*h.y+across*h.z));
    }
    // Each saved footfall expands into a crest and shorter trailing ripples.
    // The disturbed patch is carried downstream while the white water disperses.
    float3 wake(float4 hit, float2 p, float t, float variation) {
        float age=t-hit.z;
        [branch] if (hit.w<=0. || age<0. || age>1.68) return 0.;
        float2 r=p-hit.xy+float2(.42*age,0.);
        float d=length(r);
        [branch] if (d>3.62) return 0.;
        float u=.14+age*(1.46+.48*hit.w)-d+.073*variation;
        float crest=smoothstep(-.18,.015,u)*(1.-smoothstep(.02,.76,u));
        float tail=hit.w*(1.-smoothstep(.1,1.68,age))/(.65+.9*age);
        float2 ripple=crest*tail*.48*sin(23.*u-2.*age)*r/max(.04,d);
        float spray=(1.-smoothstep(.08,.39+age*.65,d))*(1.-smoothstep(.08,.83,age));
        return float3(ripple,tail*(.62*crest+.87*spray));
    }
    // Match the compact, smoothly fading ring on wet stone. The maximum
    // radius plus the half-width stays inside the cell throughout the hit.
    float2 impact(float2 p, float t, float intensity) {
        float2 cell=floor(p);
        float seed=hash(cell);
        float age=frac(t*(1.04+seed*.62)+seed*27.);
        float2 offset=frac(p)-.5+.28*(frac(seed*float2(19.,71.))-.5);
        float r=length(offset);
        float x=r-.28*age;
        float crest=saturate(1.-64.*x*x);
        float fade=smoothstep(0.,.13,age)*(1.-smoothstep(.16,.82,age));
        float weight=saturate((intensity-hash(cell+23.13))*13.);
        return offset/max(.04,r)*(x*crest*crest*crest*fade*weight);
    }
} flow;

float2 p=Pos.xy*.01;
float2 dx=ddx(p),dy=ddy(p);
float pixel=max(length(dx),length(dy));
float4 visible=1.-smoothstep(float4(.83,.23,.056,.016),float4(3.2,.83,.24,.068),pixel);
float t=TimeSec;
// Bridge shade darkens the channel without exposing gravel in deep water.
float cover=saturate(Paint.r*(255./127.));
float water=Paint.g*cover;
float bank=1.-smoothstep(.05,.53,Paint.g);
float boulder=smoothstep(.014,.88,Paint.b);
float3 lee=flow.band(p*.51,float2(.56,.829),.94);
float shallows=max(boulder,bank*smoothstep(.08,.81,lee.x+.18*bank));
float2 turn=float2(-lee.z,lee.y)*shallows;
turn+=boulder*float2(.68*sin(2.8*p.y+1.7*t),.51*cos(3.8*p.x+2.1*t+lee.x));
// Large swells move downriver. Ripples curl around the fixed shallows and
// break into shorter, faster waves at the foot of the banks.
float3 swell=flow.band(p*.235+turn*.14+t*float2(.246,.021),float2(.852,.524),.87);
float2 warp=turn*.22+.18*swell.yz;
float3 chop=flow.band(p*.91+warp+t*float2(.702,-.103),float2(.79,-.613),.74);
// Stop sampling finer waves once the pixel footprint erases them.
float3 riffle=float3(.5,0.,0.), glint=riffle;
[branch] if (visible.z>0.)
    riffle=flow.band(p*3.31+chop.yz*.19+turn+t*float2(2.11,.34),float2(.621,.784),.64);
[branch] if (visible.w>0.)
    glint=flow.band(p*11.32+warp+t*float2(4.17,-.93),float2(.971,-.239),.59);
float2 slope=.067*visible.x*swell.yz+.094*visible.y*chop.yz
            +.116*visible.z*riffle.yz+.075*visible.w*glint.yz;
float eddy=saturate(.5+(swell.x-.5)*visible.x+.51*(chop.x-.5)*visible.y);
float fleck=.5;
[branch] if (visible.w>0.) fleck=flow.band(p*24.7+t*float2(5.4,.27),float2(.6,.8),.94).x;
float bubbles=saturate(.5+(riffle.x-.5)*visible.z+.47*(glint.x-.5)*visible.w);
slope=slope*(.86+.34*eddy+.48*shallows)+.046*turn*visible.y;
float froth=shallows*smoothstep(.51,.82,.51*eddy+.49*bubbles)*visible.y;
froth+=boulder*visible.x*smoothstep(.53,.93,.26*lee.x+.49*bubbles+.4*eddy);
// Torn filaments of old foam stream away from the standing wave behind
// each stone. The slower eddy in its lee gathers the brighter bubbles.
[branch] if(shallows>.01 && visible.y>0.) {
    float2 spindle=float2(p.x+.83*t,p.y+.19*lee.x+.083*chop.y);
    float streak=flow.band(spindle*1.39,float2(.993,.118),3.8).x;
    float lace=smoothstep(.575,.79,streak+.17*(bubbles-.5)+.12*(fleck-.5));
    froth+=visible.y*lace*(.47*boulder+.13*shallows);
    slope+=.049*visible.y*shallows*chop.yz;
}

// The six dynamic parameters are only updated on contact. Inactive waves
// expire in game time without per-frame CPU material updates.
float variation=(bubbles-.5)+.51*(eddy-.5);
float3 disturbance=flow.wake(Wake0,p,t,variation)+flow.wake(Wake1,p,t,variation)
                  +flow.wake(Wake2,p,t,variation)+flow.wake(Wake3,p,t,variation)
                  +flow.wake(Wake4,p,t,variation)+flow.wake(Wake5,p,t,variation);
slope+=disturbance.xy*visible.z;
froth=saturate(froth+disturbance.z*visible.z*smoothstep(.11,.93,bubbles*.67+.33*fleck));
froth*=.76+.24*saturate(.5+visible.w*(fleck-.5));
// Fade each ring size independently before the pixel footprint spans
// the crest. The remaining rain disturbance is represented by roughness.
[branch] if (RainStrength>0. && pixel<.014) {
    slope+=(1.-smoothstep(.003,.014,pixel))*flow.impact(p*3.3,t,RainStrength);
    [branch] if(pixel<.008)
        slope+=(1.-smoothstep(.002,.008,pixel))*flow.impact(p*5.86+11.,t*1.189,RainStrength);
}
float upstream=(p.x+22.5)/142.5;
float grade=.011+.038*saturate(1.-upstream*upstream);
SurfaceNormal=normalize(float3(-slope-float2(grade,0.),1.));
// Water's normal-incidence reflectance is close to .02 in linear light.
Reflectance=lerp(.255,.37,froth);
SurfaceRoughness=.051+.054*eddy+.067*(1.-visible.z)+.029*bank+.35*froth+.099*RainStrength;
Crevices=.48+.52*smoothstep(.015,.78,water);
float3 body=lerp(float3(.004,.011,.014),float3(.021,.043,.046),bank);
// Looking down through the ford reveals the same aggregate as the banks.
// Mask the bed at grazing angles, where the sky reflection dominates.
float ford=1.-smoothstep(9.,32.,abs(p.x+328.));
float bottom=max(ford,.83*bank)*smoothstep(.11,.79,Eye.z)*visible.z;
[branch] if(bottom>0.) {
    float2 gravel=p*.87+(.052+.093*Paint.g)*slope-.13*Eye.xy;
    float3 silt=TrackColor.SampleGrad(TrackColorSampler,gravel,dx*.87,dy*.87).rgb;
    silt*=lerp(float3(.37,.36,.28),float3(.12,.23,.24),Paint.g);
    body=lerp(body,silt,bottom*(.73+.27*bank));
}
body*=.61+.58*eddy;
body*=.68+.32*water;
return lerp(body,float3(.32,.362,.36),froth);
