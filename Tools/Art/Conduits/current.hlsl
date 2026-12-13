// UV.x = 2*lane + turn, UV.y = signed distance from the junction (metres).
// Shade an opaque containment window. Sample the near sheath and inner
// current at different depths along the view ray. No transparent sorting.
float lane = floor((UV.x + .5)*.5);
float seed = frac(.381966 * lane + .17 + .314*step(0.,UV.y));
float radius = lane < 4 ? (abs(UV.y)>7.52 ? .85 : 1.) : .84;
float speed = Speed * (.84 + .4 * seed);
float t = T * speed + 13. * seed;
float angle = (UV.x - 2.*lane)*6.2831853;
float2 N = float2(cos(angle),-sin(angle));
float2 eye = ViewDir.xz;
float sideView = max(.24, length(eye));
float2 V = eye / sideView;
float nd = saturate(dot(N,V));
float chord = N.x * V.y - N.y * V.x;
float depth = radius * nd / sideView;
float s = -abs(UV.y) + depth * ViewDir.y * sign(UV.y);
float flow = s - t * 2.15;
float2 advection = float2(flow * .067, chord * .115 + seed);
float4 warp = Texture2DSample(Fx, FxSampler, advection);
float4 eddy = Texture2DSample(Fx, FxSampler, float2(s*.138-t*.211, seed + chord*.39+t*.034) + .11 * warp.gr);
float shear = (warp.r-.5)*.52 + (eddy.g-.5)*.17;
float arc = s * (.86+.58*seed) - t * 1.78 + seed*17. + 2.55*shear;
float pulseD = abs(frac((s-3.45*t)*.104 + seed)*2.-1.);
float packet = exp2(-pulseD*pulseD*82.);
float pinch = .65 + .13*sin(arc*.69) + .23*packet;
float u = (chord + shear*.61 + .085*sin(arc*1.41)) / pinch;
float body = exp2(-u*u*4.9);
float2 cloudUV = float2(flow*.095, u*.42 + warp.r*.12);
float threads = Texture2DSample(Marble, MarbleSampler,cloudUV).r;
float4 hot = Texture2DSample(Fx,FxSampler,cloudUV*float2(2.1,1.6) + .09*eddy.gr - float2(.11*t,0.));
float streak = .58*hot.a + .42*hot.r;
float pulse = .49 + 1.18*packet + .37*warp.g;
float3 col = float3(.065,.006,.038) + float3(.27,.017,.056)*(.12+.88*eddy.g);
col += float3(1.55,.123,.02)*body*(.31 + .98*streak + threads)*pulse;
float core = exp2(-u*u*26.)*(.38 + .81*streak + .49*threads);
col += float3(2.91,1.27,.46)*core*pulse;
// Three helical flux strands. The side facing the camera eclipses the
// opposite strand. Drift the winding pitch independently of the hot core.
float2 orth = float2(V.y, -V.x);
float aa = min(.055, .55*fwidth(chord));
[unroll] for(int i=0; i<3; i++){
    float theta = arc + 2.094395*i + .52*sin(arc*.83 + i*4. + .53*t) + .56*(hot.g-.5);
    float2 winding = float2(cos(theta),sin(theta));
    float front = dot(winding,V);
    float path = dot(winding,orth)*(.61+.28*shear+.12*sin(arc*1.7+i)) + .24*shear;
    float d = abs(chord-path);
    float width = .017+aa+.032*hot.a+.014*packet;
    float density = (.20+.8*smoothstep(-.72,.64,front))*(.19+.97*hot.g+.49*packet);
    col += density*(float3(1.5,.19,.038)*exp2(-d*11.) +
                   float3(3.55,1.84,.91)*exp2(-d*d/(width*width)));
}
// Surface refraction stays inside the bore, independent of screen resolution.
float2 skinUV = float2(-abs(UV.y)*.087-t*.155, dot(N,float2(.37,.21))+.1*warp.g);
float4 skin = Texture2DSample(Fx,FxSampler,skinUV);
float skinRidge = abs(sin(12.*dot(N,float2(.7,.43))+3.*skin.g+1.7*warp.r));
float falloff = smoothstep(.035,.76,nd);
col *= (.13+.87*falloff)*(.72+.4*skin.a);
col += float3(.38,.19,.72)*(1.-falloff)*(.13+.62*skin.a+.68*exp2(-skinRidge*13.));
col += float3(.44,.32,.71)*exp2(-abs(nd-.23)*22.);
return Gain * col * (.81+.28*seed);
