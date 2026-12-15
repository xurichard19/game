// The head colour varies per drop. The tail tapers to 38/255 in Weather.cpp.
// Fade coverage so bright reflections remain visible through a falling drop.
float head=saturate((Paint.r-38./255.)*(255./209.));
Density=head*lerp(.36,.46,Moonlight);
float3 sky=lerp(float3(.74,.55,.32),float3(.089,.138,.224),Moonlight);
return lerp(sky,float3(.42,.52,.6),Overcast);
