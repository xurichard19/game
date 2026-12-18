// The skinned card already carries the gait. Add live movement in the
// horse's local frame. UV0.y runs along the lock, not down the texture page.
float u=saturate((Coord.y-.005)/.99);
float freeEnd=smoothstep(.055,1.,u);
if(Finish.x>4.5 || freeEnd<=0.) return float3(0.,0.,0.); // lashes and whiskers
float3 p=Sculpt*.01;
float lane=floor(Coord.x*8.);
float head=smoothstep(1.073,1.119,p.x);
float tail=1.-smoothstep(-.73,-.46,p.x);
float3 lower=lerp(Withers,Ridge,smoothstep(.30,.64,p.x));
float3 mane=lerp(lower,Crest,smoothstep(.63,.93,p.x));
float3 shift=lerp(lerp(mane,Brow,head),Brush,tail);

// An unmounted asset in the editor gets a breeze too. Gameplay supplies
// five independent, inertial offsets from the physical motion of the horse.
float t=TimeSec;
if(LiveFlow<.5)
{
    float wave=sin(2.46*t+4.*p.x)+.46*sin(4.95*t+2.*p.x);
    shift=lerp(float3(-.034*wave,-.025*(1.+.63*wave),.014*abs(wave)),
               float3(.012,-.033*wave,.01),head);
    shift=lerp(shift,float3(-.04,.089*wave,.026*abs(wave)),tail);
}

// Carry neighbouring locks on one travelling wave. Independent fast motion
// throughout the dense layer made bright edges trade places every frame.
// The outer tips can still break away from the much heavier underlayer.
float loose=smoothstep(4.,5.,lane);
float flutter=sin(t*7.4+lane*2.73+4.4*p.x-3.2*u)*lerp(.20,.74,loose)*freeEnd;
float travel=sin(t*4.8-3.7*u+lane*.16+4.2*p.x);
float force=length(shift);
float flex=.82+.15*loose+.10*travel+.06*flutter;
float3 d=shift*flex;
d.z+=force*(.092*flutter+.12*travel)*u;
d.y+=force*(.13*flutter+.14*travel)*u;
d.x+=force*(.14*travel-.053*flutter)*u;

// Sweep over the neck instead of into it. Short reverse-side locks move
// less. Lift the tips with the arc and stop the tail at the rump.
float side=2.*smoothstep(-.024,.024,p.y)-1.;
float3 fall=d;
fall.y=side*max(-.006,d.y*side+.23*force);
fall.x-=.26*abs(min(d.y*side,0.));
fall.z=max(-.012,fall.z)+min(.023,1.12*dot(fall.xy,fall.xy));
fall*=lerp(1.,.58,smoothstep(.01,.11,p.y));
// At speed the crest lies back in the slipstream. Keep the centre
// together and let the lighter outer hairs stream off over the shoulder.
float stream=smoothstep(.016,.116,-shift.x-.58*abs(shift.y));
float rooted=1.-smoothstep(.035,.145,abs(p.y));
fall.x*=1.+stream*(.1+.26*loose);
fall.y=lerp(fall.y,d.y*.6,rooted);
fall.z*=1.-.64*stream*rooted;
fall.z+=stream*(.005+.008*loose)*sin(7.2*p.x-4.6*u+9.*t);
fall*=lane==4.?.57:1.;

// A pulse travels from poll to withers, then takes longer to reach the
// end of each lock. Keep the undercoat together behind the moving fringe.
// Slipstream is supplied for both the current and previous rendered pose.
float phase=Slipstream.y+8.8*p.x-3.75*u;
float sheet=sin(phase+.53*sin(.43*phase+1.95*p.x));
float tip=sin(phase*1.56+lane*1.73-1.6*u);
float feather=lerp(.16,.52,loose)*u;
float curl=sheet+feather*tip;
// The middle of an arched lock bows before its tip streams back. The
// outer multiplier below still falls to zero at the skin attachment.
float run=Slipstream.x*(.48+.52*u)*(lane==4.?.76:1.);
fall.x+=run*(.024*sheet-.015*tip*feather-.013);
fall.z+=run*(.028+.041*curl+.012*loose*sheet);
fall.y+=run*(.043*cos(phase)+.022*tip*feather+.025*Slipstream.z)*rooted;
fall.y+=run*side*(1.-rooted)*(.019+.024*curl);
float3 fringe=float3(max(-.004,d.x),d.y,max(-.006,d.z));
fringe+=run*float3(-.009,.012*sheet,.010+.013*curl);
float3 end=float3(min(.028,d.x),d.y,max(-.006,d.z));
float3 offset=lerp(lerp(fall,fringe,head),end,tail);
return 100.*offset*freeEnd*lerp(.77+.23*u,u,tail);
