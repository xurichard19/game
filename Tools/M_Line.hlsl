// Reuse the inn linen weave. Damp wool darkens along the lower folds.
float2 st=Coord*1.73;
float3 threads=Twill.Sample(TwillSampler,st).rgb;
float fibre=dot(threads,float3(.24,.64,.12))-.36;
float damp=smoothstep(.74,1.19,Coord.y+.093*sin(Coord.x*7.)+.16*fibre);
float detail=1.-smoothstep(.001,.008,length(fwidth(Coord)));
Bump=normalize(float3(.18*detail*(threads.rg-.5),1.));
Rough=.88-.18*damp;
Spec=.18;
return pow(max(.008,Paint.rgb),2.2)*(.91+.66*fibre)*(.36+.64*Finish.y)*(1.-.36*damp);
