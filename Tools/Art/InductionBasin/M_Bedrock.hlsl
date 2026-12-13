// World-scale stratified dolerite, welded onto the exposed lava channels.
float3 p=Pos*.01;
float3 face=normalize(cross(ddx(p),ddy(p)));
face*=sign(dot(face,Eye));
float3 n=abs(face);
float3 w=n*n*n*n;
w/=max(.0001,dot(w,1.));
float4 macro=Texture2DSample(Flow,FlowSampler,(p.xy+p.z*float2(.26,.71))/88.);
float2 v=float2(.19*p.x-.085*p.y,p.z+.09*p.x+.043*p.y+1.13*macro.g);
float4 layer=Texture2DSample(Flow,FlowSampler,v/22.);
float3 q=p+float3(1.7,-2.4,.32)*(macro.g-.5);
float3 rock=Texture2DSample(Face,FaceSampler,q.zy/9.7).rgb*w.x+
 Texture2DSample(Face,FaceSampler,q.xz/10.4).rgb*w.y+
 Texture2DSample(Top,TopSampler,q.xy/6.7).rgb*w.z;
float3 grit=Texture2DSample(Top,TopSampler,float2(p.x+.72*p.y,p.z+.41*p.y)/3.7).rgb;
float3 m1=UnpackNormalMap(Texture2DSample(Nrm,NrmSampler,q.zy/9.7)).xyz;
float3 m2=UnpackNormalMap(Texture2DSample(Nrm,NrmSampler,q.xz/10.4)).xyz;
float3 m3=UnpackNormalMap(Texture2DSample(Nrm,NrmSampler,q.xy/6.7)).xyz;
float3 dn=float3(0,m1.y,m1.x)*w.x+float3(m2.x,0,m2.y)*w.y+float3(m3.xy,0)*w.z;
Normal=normalize(face+1.4*(dn-face*dot(face,dn)));
float3 grain=Texture2DSample(Masks,MasksSampler,q.xy/7.2).rgb;
float wet=1.-smoothstep(-15.,-11.,p.z+layer.g*1.3);
float seam=1.-smoothstep(.028,.121,layer.b);
float foot=1.-smoothstep(-15.,-14.2,p.z+.43*macro.r);
float heat=foot*(.31+.7*layer.r)*(.62+.6*macro.g)+wet*seam*smoothstep(.37,.64,macro.a);
Emissive_Color=float3(1.43,.095,.004)*heat;
Roughness=lerp(.65+.27*grain.g,.43,wet);
return (rock*.77+grit*.4)*float3(.68,.70,.79)*(.46+macro.r*.72+layer.g*.32)*(.55+.51*grain.r)*(1.-.6*wet);
