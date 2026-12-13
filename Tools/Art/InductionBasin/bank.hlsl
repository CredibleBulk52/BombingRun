// Custom material expression on the original orbital dome. UV.y = (89.9 - elevation) / 110.
// Soft moving banks along the two lateral skylines. Only two additional samples.
float elev = 89.9 - UV.y * 110.0;
float wind = 0.013 * sin(Seconds * 0.026);
float2 a = float2(0.5 + (UV.x - 0.235 + wind) / 0.35, (46.0 - elev) / 34.0);
float2 b = float2(0.5 - (UV.x - 0.81 + wind) / 0.29, (36.0 - elev) / 30.0);
float2 fa = smoothstep(0.0, 0.16, min(a, 1.0 - a));
float2 fb = smoothstep(0.0, 0.16, min(b, 1.0 - b));
float sideA = Texture2DSample(Bank,BankSampler,saturate(a)).r * fa.x * fa.y;
float sideB = Texture2DSample(Bank,BankSampler,saturate(b)).r * fb.x * fb.y;
float density = saturate(sideA + 0.72 * sideB);
float3 vapour = lerp(float3(0.16,0.205,0.263),float3(0.84,0.795,0.705),
                     smoothstep(0.18,0.9,density));
float3 base = SkyRGB * float3(1.0,0.94,0.88);
float3 weather = lerp(base, vapour, saturate(Strength * density));
return lerp(weather, float3(0.49,0.57,0.64), 0.44*(1.0-smoothstep(-4.,15.,elev)));
