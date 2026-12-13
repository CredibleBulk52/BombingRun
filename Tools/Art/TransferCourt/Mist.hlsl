// Depth limited refraction in the two manifold trenches. Eight metres of air from bed to vents.
float3 ray=P-Camera;
float l=max(.01,length(ray));
float3 dir=ray/l;
float3 q=P-float3(0.,sign(P.y)*4000.,-250.);
float3 exitD=(float3(5250.,495.,350.)-sign(dir)*q)/max(.0001,abs(dir));
float ds=max(0.,min(min(exitD.x,exitD.y),min(exitD.z,l*(SceneZ/max(.1,PixelZ)-1.))));
float2 bend=0.;
float steam=0.;
[unroll]for(int i=0;i<6;i++){
 float3 p=P+dir*(ds*(i+.5)/6.);
 float2 uv=float2(p.x*sign(p.y),abs(p.y)-4000.);
 float h=saturate((p.z+600.)/700.);
 float3 wind=float3(uv.x+.08*p.z,uv.y,p.z-106.*T)/1320.;
 float a=Texture3DSampleLevel(Cloud,CloudSampler,wind,0).r;
 float b=Texture3DSampleLevel(Cloud,CloudSampler,wind.zxy*1.86+float3(0.,.029*T,.19),0).r;
 float plume=length(float2(abs(uv.x)-1640.,uv.y-292.)+float2(a-.88,b-.88)*330.);
 float fall=smoothstep(0.,100.,min(495.-abs(uv.y),5250.-abs(uv.x)))*(1.-smoothstep(.66,1.,h));
 float smoke=(1.-smoothstep(28.,118.+h*76.,plume))*smoothstep(.83,.985,a*.62+b*.38);
 steam+=fall*(.022+.69*smoke);
 bend+=fall*float2(a-.881,b-.881)*11.;
}
float scale=smoothstep(35.,460.,ds)*(1.-smoothstep(6000.,11600.,l))*smoothstep(20.,170.,l)/6.;
Offset=clamp(bend*scale*Shimmer,-.003,.003);
Amount=saturate(steam*scale*Vapor);
return float3(.65,.52,.42);
