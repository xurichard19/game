// The river mesh samples long gravity waves at 75 cm intervals. Leave the
// separate headwater sheets and ballistic spray alone (vertex alpha 255).
// Keep phases and amplitudes in sync with Greywater::SurfaceHeight.
if (Alpha>.999) return 0.;
float2 phase=Stream.x*float2(1.13,1.72)+Stream.y*float2(.56,-.83)+TimeSec*float2(2.52,3.09);
float height=dot(float2(.024,.015),sin(phase))*(.14+.86*Paint.g);
return float3(0.,0.,100.*height);
