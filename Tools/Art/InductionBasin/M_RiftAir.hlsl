// A shallow volume enclosing only the air over the outer melt. Clip it
// to opaque geometry so rails, exposed rock and players stay sharp.
float3 ray=P-Camera;
float range=max(.1,length(ray));
float3 dir=ray/range;
float3 q=P-float3(0.,0.,-1178.);
float3 exitD=(float3(18500.,15600.,325.)-sign(dir)*q)/max(abs(dir),.0001);
float ds=max(0.,min(min(exitD.x,exitD.y),min(exitD.z,range*(SceneZ/max(.1,PixelZ)-1.))));
float3 mid=P+dir*ds*.58;
float2 edge=float2(18500.,15600.)-abs(mid.xy);
float ring=max(abs(mid.y)-3750.,abs(mid.x)-14000.);
float fade=smoothstep(50.,960.,min(edge.x,edge.y))*smoothstep(0.,1050.,ring);
fade*=smoothstep(50.,460.,ds)*(1.-smoothstep(9100.,17600.,range))*smoothstep(60.,480.,range);
// Independent eddies rise through the layer. Keep the moving noise
// centred and preserve a coherent displacement at grazing angles.
float3 v=float3(mid.xy+float2(22.,-13.)*T,mid.z-T*143.)/2020.;
float a=(Texture3DSampleLevel(Cloud,CloudSampler,v,0.).r-.888)*11.;
float b=(Texture3DSampleLevel(Cloud,CloudSampler,v.yzx*1.42+float3(.11,-.03*T,.27),0.).r-.888)*11.;
float c=(Texture3DSampleLevel(Cloud,CloudSampler,v.zxy*2.77+float3(.04*T,.065*a,.16),0.).r-.888)*10.;
float gust=.44+.56*smoothstep(-.5,.6,Texture3DSampleLevel(Cloud,CloudSampler,v*.29,0.).r*12.-10.55);
Offset=clamp(float2(a+.34*c,b-.28*c)*Shimmer*gust*fade,-.0045,.0045);
Amount=.012*Vapor*fade*gust;
return float3(.84,.142,.021);
