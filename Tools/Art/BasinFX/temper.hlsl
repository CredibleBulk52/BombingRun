// The two banks share a continuous field in centimetres. Mask the lower
// machinery and the skirt, which share material slots with the cross ties.
float2 xy = P.xy;
float side = abs(P.y);
float mask = smoothstep(820.,856.,side)*(1.-smoothstep(2620.,2680.,side))
    * smoothstep(-1087.,-1060.,P.z)*smoothstep(9250.,9310.,P.x);
float2 uv = float2(P.x+.41*P.z,P.y-.63*P.z);
float2 grainUV = uv/156.;
float grit = Texture2DSample(Pits,PitsSampler,grainUV).r;
float4 temper = Texture2DSample(Fx,FxSampler,uv*.0038);
float2 baseUV = (xy - float2(11550,0))/1170.;
float4 broad = Texture2DSample(Fx,FxSampler,baseUV*.43+T*float2(-.009,.004));
float2 bend = (broad.rg-.5)*.23;
float4 eddy = Texture2DSample(Fx,FxSampler,baseUV + bend + T*float2(.013,-.008));
float4 plume = Texture2DSample(Fx,FxSampler,baseUV*1.88+eddy.gr*.17-T*float2(.019,.007));
// Twelve regeneration wells, four primary conduits and the steel junctions.
float2 well = float2(11780.+870.*clamp(round((P.x-11780.)/870.),0.,2.),side<1660.?1250.:2070.);
float2 dw = float2(P.x,side)-well;
float wellHeat = exp2(-dot(dw,dw)/57000.);
float tubeX = 9530.+430.*clamp(round((P.x-9530.)/430.),0.,3.);
float feed = exp2(-pow(abs(P.x-tubeX)*.0076,2.));
float tieY = abs(frac((side-870.)/288.+.5)-.5)*288.;
float postX = P.x<11200.?9420.+650.*clamp(round((P.x-9420.)/650.),0.,2.)
                         :11350.+870.*clamp(round((P.x-11350.)/870.),0.,3.);
float2 joint = float2(P.x-postX,tieY);
float joints = exp2(-dot(joint,joint)/4600.);
float bias = .18*wellHeat+.118*feed+.14*joints+.04*saturate((-P.z-1010.)*.028);
float field = .39 + bias + .54*(broad.r-.5) + .41*(eddy.g-.5) + .23*(plume.r-.5)
                   + .09*(temper.a-.5) + .06*(grit-.5);
float hot = smoothstep(.46,.91,field);
float red = smoothstep(.415,.765,field);
float scale = mask * Heat;
float stress = mask*smoothstep(.29,.71,field+.13*(temper.g-.5));
float3 stain = lerp(float3(.67,.54,.68),float3(.94,.38,.17),smoothstep(.18,.82,temper.r));
float3 steel = Original*lerp(float3(1,1,1),stain,stress*.85);
RoughOut = lerp(RoughIn,clamp(.31+.24*grit+.09*temper.a-.15*hot,.24,.77),.71*mask);
Glow = scale*(float3(.82,.022,.002)*red*red + float3(2.12,.465,.026)*hot*hot*hot)
            * (.77+.3*grit+.17*temper.g);
// Underlit oxidised steel, with the brightest patches close to the vents.
Glow += mask * (.012+.042*wellHeat+.022*feed) * float3(1.,.146,.023) * (.58+eddy.g);
return steel;
