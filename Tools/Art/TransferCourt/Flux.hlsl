// The hub stays dark directly beneath the live ball. Two moving bands show charge direction.
float r=length(P.xy);
float2 v=P.xy/max(r,.01);
float2 spin=float2(cos(T*.54),sin(T*.54));
float wave=dot(v,spin);
float hot=pow(abs(wave),14.);
float theta=atan2(v.y,v.x+.00001);
float ring=exp(-abs(r-94.)*.26)+.36*exp(-abs(r-110.)*.8);
float pulse=exp(-abs(frac(r/81.-T*.32)-.5)*20.);
float lobes=pow(.5+.5*cos(6.*theta-T*1.45+.083*r),3.);
float mid=(.08+1.7*ring+.41*pulse+lobes*.48)*smoothstep(23.,59.,r);
float sweep=pow(.5+.5*cos(theta*3.+T*.91),8.);
float split=smoothstep(.05,.17,abs(sin(theta*16.)));
float outer=(r<300.? .37+1.85*hot : .16+.43*sweep+.59*hot);
if (r>575. && r<624.) outer*=.23+.77*split;
if (r>820.) outer=.27+.46*sweep;
float3 cold=lerp(float3(.085,.52,1.24),float3(.52,1.15,1.32),hot);
return Gain*(r<174.?mid:outer)*cold;
