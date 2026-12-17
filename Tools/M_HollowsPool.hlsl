// The standing pools share a local water table with their real stone bed.
// Opaque depth is only sampled at the current pixel, so rocks interrupt the
// surface at their silhouettes and the edges remain transparent at the bank.
struct Drip
{
    float hash(float2 p)
    {
        float3 q=frac(p.xyx*float3(.1031,.1030,.0973));
        q+=dot(q,q.yzx+33.33);
        return frac((q.x+q.y)*q.z);
    }
    // Gradient of a compact pressure kernel on an equilateral lattice.
    float2 wave(float2 cell, float2 d)
    {
        float a=4.*hash(cell)-2.;
        float2 g=normalize(float2(1.-abs(a),a-sign(a)*max(0.,2.*abs(a)-2.)));
        float s=max(0.,.5-dot(d,d));
        return s*s*s*(s*g-8.*dot(d,g)*d);
    }
    float2 swell(float2 p)
    {
        float2 i=floor(p+.3660254*(p.x+p.y));
        float2 v=p-i+.2113249*(i.x+i.y);
        float2 j=v.x>v.y?float2(1,0):float2(0,1);
        return wave(i,v)+wave(i+j,v-j+.2113249)+wave(i+1.,v-.5773503);
    }
    // Wake.xy in metres, z in game seconds and w the force of the footfall.
    // The mere has no river current. Leave each disturbance at its origin.
    float3 wake(float4 hit, float2 p, float t)
    {
        float age=t-hit.z;
        float2 r=p-hit.xy;
        [branch] if(hit.w<=0. || age<0. || age>1.68 || dot(r,r)>9.) return 0.;
        float d=length(r);
        float u=.15+1.48*age-d;
        float wavefront=smoothstep(-.16,.04,u)*(1.-smoothstep(.04,.83,u));
        float fade=hit.w*(1.-smoothstep(.16,1.68,age))/(1.+d);
        float impact=(1.-smoothstep(.04,.35,d))*(1.-smoothstep(.01,.36,age));
        float slope=.31*wavefront*sin(24.*u-3.*age);
        return fade*float3(slope*r/max(.02,d),impact+.24*wavefront);
    }
    // An impact never reaches the edge of its cell. Two incommensurate
    // grids keep the ripples from appearing in evenly spaced rows.
    float3 ring(float2 p, float t, float cellSize)
    {
        float2 q=p/cellSize;
        float2 cell=floor(q);
        float seed=hash(cell);
        float age=frac(t*(.16+.33*seed)+seed*31.);
        float2 r=frac(q)-.5+.30*(frac(float2(53.2,33.4)*seed)-.5);
        float d=length(r);
        float u=age*.48-d;
        float fade=smoothstep(.0,.028,age)*(1.-smoothstep(.21,.70,age));
        float crest=smoothstep(-.023,.0,u)*(1.-smoothstep(.012,.16,u))*fade;
        float wave=sin(116.*u-4.6*age)*crest;
        return float3(wave*r/max(.002,d),crest);
    }
} drip;
float2 p=Pos.xy*.01;
float px=max(length(ddx(p)),length(ddy(p)));
float t=Seconds;
float fine=1.-smoothstep(.018,.116,px);
float2 swell=drip.swell(p*1.27+float2(.097,-.061)*t);
float2 ripple=.25*swell+.15*drip.swell(p.yx*3.46+float2(-.147,.089)*t+1.4*swell).yx;
ripple+=.094*fine*drip.swell(p*9.6+float2(-.26,-.17)*t);
float3 drops=drip.ring(p,t,2.47)+drip.ring(p.yx+14.86,t,3.61).yxz;
float3 wake=drip.wake(Wake0,p,t)+drip.wake(Wake1,p,t)+drip.wake(Wake2,p,t)
           +drip.wake(Wake3,p,t)+drip.wake(Wake4,p,t)+drip.wake(Wake5,p,t);
ripple+=.051*fine*drops.xy+wake.xy;
float3 N=normalize(float3(ripple,1.));
SurfaceNormal=N;

float ray=max(0.,(BedDepth-PoolDepth)*.01);
float fresnel=pow(1.-saturate(dot(N,Eye)),5.);
float depth=ray*max(.16,abs(Eye.z));
float meniscus=1.-smoothstep(.0,.12,depth);
float water=1.-exp2(-1.17*ray);
float cover=smoothstep(.0,.036,ray);
float rings=saturate(.42*drops.z*fine+wake.z);
Reflectance=.265+.024*rings;
SurfaceRoughness=.091+.052*meniscus+.038*rings;
Density=cover*saturate(.11+.68*water+.29*fresnel+.060*rings);

// Dim retracing of the mineral sky light. The actual reflected highlights
// come from the per-pixel cave lamps and the projected wave normal.
float3 shallows=float3(.006,.036,.031);
float3 deep=float3(.0018,.009,.012);
float3 tint=lerp(shallows,deep,smoothstep(.015,1.04,depth));
Scattering=tint*(.016+.023*rings);
return tint*(1.+.18*meniscus+.29*rings);
