// UV.x runs from the centre to the edge of one radial patch. The other
// channel keeps all vertices on a vent in phase and different vents apart.
float r=UV.x;
float seed=UV.y;
float cycle=3.35+2.22*frac(seed*13.31);
float age=frac(T/cycle+seed)*cycle;
float4 grain=Texture2DSampleLevel(Flow,FlowSampler,Pos.xy/1320.,2.);
float4 crust=Texture2DSampleLevel(Flow,FlowSampler,Pos.xy/425.+.028*grain.gr,2.);
float2 p=Pos.xy*.01;
float tear=sin(p.x*4.+p.y*2.4+seed*9.)*.55+.45*cos(p.y*5.6-p.x*1.3+seed*4.);
float radial=r*(1.+.09*tear);
float rise=smoothstep(.0,1.13,age);
float shell=sqrt(saturate(1.-pow(radial/max(.05,.19+.58*rise),2.)));
float ringR=.32+.58*smoothstep(1.05,2.02,age);
float rim=1.-smoothstep(.012,.145,abs(radial-ringR));
float crown=smoothstep(1.06,1.31,age)*(1.-smoothstep(1.34,1.99,age));
float crest=crown*rim;
float seam=1.-smoothstep(.085,.32,grain.b+.15*(crust.a-.5));
float fringe=1.-smoothstep(.03,.54,shell);
float shine=smoothstep(.36,.91,crust.g+.32*grain.r);
float3 glaze=float3(.115,.009,.002)*(.32+grain.a)+float3(.74,.055,.003)*shine;
float3 lit=glaze+float3(1.14,.097,.007)*seam+float3(2.14,.34,.027)*fringe*(.59+.81*grain.r);
return lit+float3(1.62,.52,.046)*crest*(.13+crust.r);

