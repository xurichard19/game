// Dry interiors. UVs follow each timber and the joints of the stone coursing.
// BTK3 carries local vertex visibility and an sRGB dye or mineral tint.
int id=(int)round(Finish.x);
float ao=clamp(Finish.y,.06,1.);
float3 tint=pow(max(Paint.rgb,.003),2.2);
float3 p=Pos*.01;
float2 uv=Coord;
float2 dx=ddx(uv),dy=ddy(uv);
float px=max(length(ddx(p)),length(ddy(p)));
float detail=1.-smoothstep(.0007,.004,px);
float2 plane=p.xy+p.z*float2(.78,.63);
float2 grain=frac(plane*float2(623.,487.));
float2 grit=(frac(51.83*frac(grain.xy*.737+grain.yx*.229))-.5)*detail;
float2 wear=uv*float2(.44,-.39)+float2(.132,.86);
float3 mineral=RockColor.SampleGrad(RockColorSampler,wear,dx*.44,dy*.44).rgb;
float2 relief=RockNormal.SampleGrad(RockNormalSampler,wear,dx*.44,dy*.44).rg*2.-1.;
float stain=saturate(dot(mineral,float3(4.,9.,3.)));
float3 col=tint;
float2 slope=grit*.077;
Glow=0.;
Metal=0.;
Spec=.26;
Rough=.78;
Occlusion=ao;
[branch] if(id==33) {
    float2 k=float2(.52,.427);
    float3 wood=BeamColor.SampleGrad(RockColorSampler,uv*k,dx*k,dy*k).rgb;
    float2 checks=BeamARM.SampleGrad(RockNormalSampler,uv*k,dx*k,dy*k).rg;
    slope=BeamNormal.SampleGrad(RockNormalSampler,uv*k,dx*k,dy*k).rg*1.77-.885;
    // The softwood has worn away between the long fibres. The remaining
    // ridges are smoother, particularly on the faces of the wide floorboards.
    float ray=sin(uv.y*1372.+relief.x*2.+uv.x*5.)*detail;
    float polish=smoothstep(.11,.77,checks.x)*smoothstep(.42,.85,stain);
    col*=float3(.135,.15,.17)+wood*float3(10.8,14.2,19.9);
    col*=.97+.088*ray+.18*grit.x+.15*stain;
    slope.y+=ray*.036;
    Rough=clamp(.25+.65*checks.g-.137*polish,.29,.84);
    Occlusion*=.32+.68*checks.r;
    // A second scan picks up nail holes, grease and wear along the grain.
    // Keep the grooves of the cut planks and let worn ridges take the light.
    float2 cut=uv*float2(.66,.42);
    float3 plank=PlankColor.SampleGrad(RockColorSampler,cut,dx*float2(.66,.42),dy*float2(.66,.42)).rgb;
    float2 grooves=PlankNormal.SampleGrad(RockNormalSampler,cut,dx*float2(.66,.42),dy*float2(.66,.42)).rg*2.-1.;
    float2 patina=PlankARM.SampleGrad(RockNormalSampler,cut,dx*float2(.66,.42),dy*float2(.66,.42)).rg;
    col*=clamp(.37+plank*float3(2.9,5.8,11.5),.23,1.36)*(.58+.42*patina.x);
    Rough=clamp(lerp(Rough,patina.y,.44)+.04,.38,.91);
    slope=slope*.77+grooves*.86;
}
else if(id==45 || id==39) {
    float2 st=uv*float2(.37,-.37);
    float3 stone=RubbleColor.SampleGrad(RockColorSampler,st,dx*.37,dy*.37).rgb;
    float2 joints=RubbleNormal.SampleGrad(RockNormalSampler,st,dx*.37,dy*.37).rg*2.-1.;
    float cavity=RubbleARM.SampleGrad(RockNormalSampler,st,dx*.37,dy*.37).r;
    float3 wash=LimeColor.SampleGrad(LimeColorSampler,uv*.32,dx*.32,dy*.32).rgb;
    float2 flakes=LimeNormal.SampleGrad(LimeNormalSampler,uv*.32,dx*.32,dy*.32).rg*2.-1.;
    // Chipped lime above a belt of exposed rubble. V is height on upright faces.
    float edge=uv.y-.41+.32*stain+.64*wash.r+.23*relief.y;
    float plaster=id==39 ? smoothstep(.37,.44,edge)*smoothstep(.035,.09,wash.g+.043*stain) : 0.;
    float3 rock=stone*float3(4.05,4.54,5.31)*(.6+.54*cavity);
    col*=lerp(rock,(wash+.065)*1.94,plaster)*(.74+.46*stain);
    // Smoke accumulates below ceiling joists. Water stains only rise a few
    // hand spans above the floor, leaving the dry mid-wall lime visible.
    float soot=smoothstep(2.05,3.19,uv.y+.27*relief.x+.37*(1.-stain));
    float damp=1.-smoothstep(.12,.73,uv.y+.34*relief.y+.29*stain);
    col*=lerp(1.,float3(.27,.235,.2),soot*.83);
    col*=lerp(1.,float3(.31,.36,.24),damp);
    slope=lerp(joints*float2(.96,-.96),flakes*.94,plaster)+relief*.21;
    Occlusion*=lerp(.35+.65*cavity,1.,plaster);
    Rough=.77+.13*plaster;
}
else if(id==32 || id==27 || id==43) {
    float2 st=uv*.89+float2(.37,.61);
    float3 crag=StrataColor.SampleGrad(RockColorSampler,st,dx*.89,dy*.89).rgb;
    float2 split=StrataNormal.SampleGrad(RockNormalSampler,st,dx*.89,dy*.89).rg*2.-1.;
    float2 face=StrataARM.SampleGrad(RockNormalSampler,st,dx*.89,dy*.89).rg;
    float polish=id==43?.79:id==27?.6:.19;
    col*=clamp(.19+crag*float3(3.5,4.5,6.5),.2,1.65)*(.63+.79*stain);
    slope=(relief*.81+split*.72)*(1.-.56*polish);
    Occlusion*=.26+.74*face.r;
    Rough=.47+.41*face.g-.28*polish;
}
else if(id==36 || id==44 || id==53) {
    float3 weave=Twill.SampleGrad(TwillSampler,uv*3.9,dx*3.9,dy*3.9).rgb;
    float2 yarn=sin(uv*float2(2037.,2653.))*detail;
    // Red yarn marks the dyed wool. Leave the linen, binding and straw
    // alone so patches and hand stitching remain distinct on every cover.
    float wool=smoothstep(.045,.087,tint.r-tint.g*1.7)*Dye.a;
    col=lerp(col,Dye.rgb*tint.r,wool);
    slope=grit*.26+yarn*.086;
    col*=clamp(.69+weave*float3(2.1,2.54,3.42),.65,1.5)*(.68+.35*stain+.18*grit.y+.078*(yarn.x+yarn.y));
    col=lerp(col,dot(col,float3(.3,.54,.16))*float3(.84,.73,.61),.17+.32*(1.-stain));
    if(id==44) col*=.69+.31*smoothstep(.5,.74,uv.y+.2*stain);
    if(id==53) {
        float2 border=abs(uv)/float2(1.12,.69);
        float d=max(border.x,border.y);
        float lozenge=abs(frac(uv.x*3.)-.5)+abs(frac(uv.y*3.)-.5);
        float motif=smoothstep(.41,.44,lozenge)-smoothstep(.52,.55,lozenge);
        float braid=smoothstep(.74,.76,d)-smoothstep(.88,.9,d);
        col*=lerp(float3(.46,.63,.70),float3(1.43,1.15,.82),abs(braid-motif)*(.5+.45*stain));
    }
    Spec=.16;
    Rough=.89;
}
else if(id==34 || id==25 || id==38) {
    float oxide=saturate(.69-stain+.65*(1.-ao));
    slope+=relief*.23;
    col=lerp(tint*(.77+.49*stain),id==34?float3(.091,.052,.025):float3(.032,.093,.079),oxide*.83);
    Metal=.89-.57*oxide;
    Rough=.296+.31*oxide;
    Spec=.46;
}
else if(id==83) {
    // Old bone, polished on the high spots with ochre caught in the pores.
    float pore=smoothstep(.64,.92,.56*stain+.48*relief.g+.35*grit.x);
    float earth=saturate(.59*(1.-ao)+.27*(1.-stain)+.33*pore);
    col*=lerp(float3(1.08,1.03,.91),float3(.47,.31,.17),earth);
    slope=relief*.15+grit*.11;
    Rough=.59+.24*earth;
}
else if(id==51) {
    float pulse=4.5+.72*sin(6.*TimeSec+8.*p.y)+.56*sin(11.*TimeSec+13.*p.x);
    Glow=tint*pulse*(.74+.26*ao);
}
else if(id==52) {
    // Thin, discoloured horn panes set behind the real crossed leads.
    float3 sky=lerp(float3(1.35,1.47,1.59),float3(.65,.89,1.13),Overcast);
    float height=smoothstep(.94,2.26,uv.y+.12*relief.x);
    Glow=lerp(sky,float3(.081,.169,.27),Moonlight)*tint*(.48+height+.23*stain)*ao;
    slope+=relief*.175;
    Rough=.27;
    col*=.12;
}
else {
    col*=.78+.43*stain+.13*grit.x;
    Rough=id==35?.29:.72;
    slope.y+=sin(p.z*675.)*.047*detail;
}
// Low-lying houses in the Close. Project the waterline in metres across
// separate wall sections, corner stones and posts. Keep the upper lime dry.
float2 seep=float2(p.x+.63*p.y,p.z+.43*p.y)*float2(.57,.23);
float2 seepDx=ddx(seep),seepDy=ddy(seep);
[branch] if(CloseSill.w>0. && (id==32 || id==33 || id==39 || id==43 || id==45)) {
    float3 room=p-CloseSill.xyz;
    float3 gritStone=RockColor.SampleGrad(RockColorSampler,seep,seepDx,seepDy).rgb;
    float vein=saturate(dot(gritStone,float3(2.7,5.2,1.4))+.21*relief.x+.15*stain);
    float cellar=1.-smoothstep(-1.,-.3,room.z);
    float height=room.z+cellar*3.32;
    float waterline=.34+.57*vein+.063*relief.y;
    float damp=1.-smoothstep(waterline-.36,waterline+.03,height);
    float corner=.29+.71*smoothstep(.04,.72,vein+.13*relief.y);
    float mud=1.-smoothstep(.24,2.24,length(room.xy)+.61*vein);
    float wet=saturate(corner*damp+.5*mud*damp)*saturate(CloseSill.w);
    // Hearth tar clings under beams. Foot traffic polishes the wet flags.
    float tar=smoothstep(2.04,2.91,room.z+.44*vein)*(1.-smoothstep(3.,3.46,room.z));
    col*=lerp(1.,float3(.45,.39,.35),tar*saturate(CloseSill.w));
    col*=lerp(1.,float3(.31,.36,.24),wet);
    Rough=lerp(Rough,id==43?.33:.58,wet);
    [branch] if(CloseSill.w>1.1 && (id==32 || id==39 || id==45 || id==43)) {
        // Overlapping blooms on the lime, thin spreading margins and
        // rain trails from above. Fade the film where boots wear it off.
        float2 fine=seep*float2(3.9,2.7);
        float3 spores=RockColor.SampleGrad(RockColorSampler,fine,seepDx*float2(3.9,2.7),seepDy*float2(3.9,2.7)).rgb;
        float dust=saturate(dot(spores,float3(3.,7.,2.)));
        float rim=1.-smoothstep(.03,1.68,height)+.78*smoothstep(1.68,3.01,height);
        float bloom=.42*vein+.31*dust+.21*stain+.23*rim+.086*relief.x+.12*(1.-ao);
        if(id==43) bloom-=.15;
        float colony=smoothstep(.51,.68,bloom);
        col*=lerp(1.,float3(.41,.52,.295),colony);
        col*=lerp(1.,float3(.18,.21,.19),smoothstep(.698,.834,bloom));
        slope+=relief*.19*colony;
        Rough=lerp(Rough,.68,colony*.74);
    }
}
Bump=normalize(float3(slope,1.));
return max(.0001,col*lerp(.24,1.,ao));
