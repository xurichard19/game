// UV.y measures hanging length, in metres. Only the loose hems catch
// the gusts. The rope and pegs are in the static hardware section.
float weight=smoothstep(.15,1.52,Coord.y);
float fade=1.-smoothstep(2800.,6100.,length(Pos-Observer));
float front=dot(Pos.xy,float2(.0052,-.0026))-TimeSec*1.61;
float pulse=.55+.45*sin(front*.43);
float curl=sin(2.1*front+Coord.y*4.8+sin(Coord.x*3.2));
float travel=weight*fade*pulse*(5.7+5.1*sin(front)+2.4*curl);
return float3(travel,-.52*travel,.058*travel*weight+.62*curl*weight*fade);
