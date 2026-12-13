// One depth-tested entry surface. Integrate only the segment inside the bore,
// stopping at the first opaque receiver, player, grate bar or thermal surface.
float3 delta = P-Camera;
float nearD = max(.1,length(delta));
float3 D = delta/nearD;
float3 extent = float3(2310.,2620.,416.);
float3 q = P-float3(11550.,0.,-884.);
float3 endD = (extent-sign(D)*q)/max(abs(D),float3(.0001,.0001,.0001));
float ds = min(min(endD.x,endD.y),endD.z);
ds = max(0.,min(ds,nearD*(SceneZ/max(.1,PixelZ)-1.)));
float3 sum = 0.;
float2 bend = 0.;
float scatter = 0.;
float fade = smoothstep(0.,52.,nearD);
const int steps = 8;
float stride = ds/float(steps);
// Stable quadrature. No random jitter, screen noise or history buffers.
[unroll] for(int i=0;i<steps;i++){
    float3 p = P + D*((i+.5)*stride);
    float2 xy = float2(p.x,abs(p.y));
    float h = saturate((p.z+1280.)/780.);
    float edge = min(2600.-xy.y,2280.-abs(p.x-11550.));
    float envelope = smoothstep(0.,134.,edge)*(1.-smoothstep(.63,1.,h));
    float2 source = float2(11780.+870.*clamp(round((p.x-11780.)/870.),0.,2.),xy.y<1660.?1250.:2070.);
    float phase = dot(source,float2(.01247,.01439))+sign(p.y)*1.75;
    float age = saturate((p.z+1120.)/620.);
    float time = T*(.92+.18*sin(phase*3.3));
    float cycle = .5+.5*sin(phase+time*1.57-age*4.1+.69*sin(time*.75+phase*1.8));
    float pulse = smoothstep(.49,.97,cycle);
    // The engine cloud shape is single-channel with mean .888 and sigma
    // .046. Sample independent axes to get a centered vector velocity.
    float3 v = float3(p.xy,p.z-T*91.)/1520.;
    float a = (Texture3DSampleLevel(Cloud,CloudSampler,v+float3(T*.008,-T*.005,0.),0.).r-.888)*10.;
    float b = (Texture3DSampleLevel(Cloud,CloudSampler,v.yzx*1.28+float3(-T*.009,-T*.022,.31),0.).r-.888)*10.;
    float3 fine = float3(p.xy+float2(-T*16.,T*9.),p.z-T*145.)/717.+float3(a,b,a-b)*.056;
    float w = (Texture3DSampleLevel(Cloud,CloudSampler,fine,0.).r-.888)*10.;
    float2 move = float2(a,b)+float2(w,-w)*.34;
    float2 origin = xy-source+float2(sin(time*.64+phase+age*3.)*60.,-65.)*age
                   + move*(40.+82.*age);
    float spread = 57.+105.*age;
    float column = exp2(-dot(origin,origin)/(spread*spread));
    float well = column*(.12+.88*pulse)*smoothstep(-1170.,-1020.,p.z);
    float trench = (1.-smoothstep(360.,750.,xy.y))*(1.-smoothstep(12000.,12400.,xy.x));
    float skin = 1.-smoothstep(.16,.89,h);
    float ripple = (.23+.77*skin)*(1.+.65*trench+.86*column);
    bend += envelope*ripple*(move+.52*float2(w,b-a));
    float cloud = smoothstep(.02,.87,.16-.55*a+.28*b-.67*w);
    float steam = well*(.07+2.28*cloud);
    float mist = (.031+.05*trench)*cloud*skin;
    float density = (steam+mist+.003*skin)*envelope;
    float3 tint = lerp(float3(1.52,.43,.105),float3(.56,.53,.54),smoothstep(.14,.78,h));
    sum += tint*density;
    scatter += density;
}
float optical = scatter*min(stride,190.)*.00165*Vapor;
Amount = (.31*(1.-exp(-optical/.31)))*fade;
float attenuation = fade*saturate(ds/470.)*rsqrt(max(1.,nearD/810.));
Offset = clamp(bend*(Shimmer*attenuation/float(steps)),float2(-.004,-.004),float2(.004,.004));
return sum/max(.0001,scatter);
