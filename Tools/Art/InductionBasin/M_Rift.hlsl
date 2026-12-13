// Stable basalt plates. Heat affects only light escaping from the fissures.
float2 p=Pos.xy*.01;
float4 r=Texture2DSample(Flow,FlowSampler,p/242.);
float2 q=p+(r.rg-.5)*12.;
float4 a=Texture2DSample(Flow,FlowSampler,q/67.);
float4 b=Texture2DSample(Flow,FlowSampler,(p*.91+float2(-p.y,p.x)*.43)/19.);
float2 uv=(p+(a.rg-.5)*1.54+(r.gr-.5)*7.2)/6.6;
float2 uv2=mul(float2x2(.42,.91,-.91,.42),p)/13.5;
float blend=smoothstep(.26,.76,a.g);
float3 slate=Texture2DSample(Basalt,BasaltSampler,uv).rgb;
float3 grain=Texture2DSample(Masks,MasksSampler,uv).rgb;
slate=lerp(slate,Texture2DSample(Basalt,BasaltSampler,uv2).rgb,blend);
grain=lerp(grain,Texture2DSample(Masks,MasksSampler,uv2).rgb,blend);
float fault=abs(r.r-.46+.2*(a.r-.43)+.07*(b.g-.5));
float stream=1.-smoothstep(.012,.071,fault);
float hot=saturate(stream*.88+.37*(a.a-.38)+.2*(b.a-.4));
float cracks=1.-smoothstep(.09,.24+.14*hot,min(a.b,b.b+.075));
float e=saturate(hot*hot+cracks*(.18+.62*hot+.24*r.g));
// Local refractive shimmer in the melt. No offset is applied to the camera,
// silhouettes, cool rock, or the bed's texture coordinates.
float4 air=Texture2DSample(Flow,FlowSampler,p/12.+float2(.009,-.026)*TimeS);
float4 fire=Texture2DSample(Flow,FlowSampler,q/29.+(air.rg-.5)*.014*e);
float energy=e*(.56+fire.a+.22*(air.g-.5)*e);
float3 light=energy*float3(1.,.019+.139*e*e,.002+.014*pow(e,5.));
Emissive_Color=Heat*.58*light;
float3 baseNormal=lerp(UnpackNormalMap(Texture2DSample(Detail,DetailSampler,uv)).xyz,UnpackNormalMap(Texture2DSample(Detail,DetailSampler,uv2)).xyz,blend);
Normal=normalize(lerp(baseNormal,float3(0,0,1),.65*e));
Roughness=lerp(.65+.27*grain.g,.38,e);
return slate*grain.r*(.38+.8*r.g)*(1.-.65*e);
