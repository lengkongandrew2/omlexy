// Penggabungan sampel, bloom dan warna AgX, setara dengan tahap akhir Web/garden.js.
Shader "Memorial/Layar" {
Properties {_MainTex("",2D)="black"{}}
SubShader { Cull Off ZWrite Off ZTest Always
CGINCLUDE
#pragma target 3.5
#pragma vertex vert_img
#include "UnityCG.cginc"
sampler2D _MainTex,_B;float4 _MainTex_TexelSize;float _K;
float3 tent(sampler2D t,float2 u,float2 e){float3 c=0.;for(int x=-1;x<2;x++)for(int y=-1;y<2;y++)c+=tex2Dlod(t,float4(u+float2(x,y)*e,0,0)).rgb*(2-abs(x))*(2-abs(y));return c/16.;}
ENDCG
 Pass { // 0: rata-rata berjalan. _MainTex = sampel, _B = hasil sebelumnya
 CGPROGRAM
 #pragma fragment frag
 float4 frag(v2f_img i):SV_Target{return lerp(tex2D(_B,i.uv),min(tex2D(_MainTex,i.uv),24.),_K);}
 ENDCG }
 Pass { // 1: frame cepat ke hasil halus
 CGPROGRAM
 #pragma fragment frag
 float4 frag(v2f_img i):SV_Target{return float4(max(0.,lerp(tex2D(_MainTex,i.uv).rgb,tex2D(_B,i.uv).rgb,_K)),1);}
 ENDCG }
 Pass { // 2: bagian terang
 CGPROGRAM
 #pragma fragment frag
 float4 frag(v2f_img i):SV_Target{float3 c=tent(_MainTex,i.uv,_MainTex_TexelSize.xy);return float4(c*smoothstep(1.05,1.06,dot(c,float3(.2126,.7152,.0722))),1);}
 ENDCG }
 Pass { // 3: turun
 CGPROGRAM
 #pragma fragment frag
 float4 frag(v2f_img i):SV_Target{return float4(tent(_MainTex,i.uv,_MainTex_TexelSize.xy*1.5),1);}
 ENDCG }
 Pass { // 4: naik, menambah tingkat yang lebih besar
 CGPROGRAM
 #pragma fragment frag
 float4 frag(v2f_img i):SV_Target{return float4(tex2D(_B,i.uv).rgb+tent(_MainTex,i.uv,_MainTex_TexelSize.xy),1);}
 ENDCG }
 Pass { // 5: bloom dan AgX
 CGPROGRAM
 #pragma fragment frag
 float3 agx(float3 c){
 c=mul(c*1.62,float3x3(.6274,.0691,.0164,.3293,.9195,.0880,.0433,.0113,.8956));
 c=mul(c,float3x3(.856627153,.137318973,.111898213,.095121241,.761241991,.076799419,.048251606,.101439036,.811302368));
 c=saturate((log2(max(c,1e-10))+12.47393)/16.499999);float3 x=c*c,y=x*x;
 c=15.5*y*x-40.14*y*c+31.96*y-6.868*x*c+.4298*x+.1191*c-.00232;
 c=pow(max(c,0.),1.32);c=max(0.,lerp(dot(c,float3(.2126,.7152,.0722)).xxx,c,1.2));
 c=mul(c,float3x3(1.127100582,-.141329763,-.141329763,-.110606643,1.157823702,-.110606643,-.016493939,-.016493939,1.251936407));
 c=pow(max(c,0.),2.2);
 return saturate(mul(c,float3x3(1.6605,-.1246,-.0182,-.5876,1.1329,-.1006,-.0728,-.0083,1.1187)));}
 float4 frag(v2f_img i):SV_Target{
 float3 c=agx(tex2D(_MainTex,i.uv).rgb+tex2D(_B,i.uv).rgb*_K);
 c=LinearToGammaSpace(c)+(frac(sin(dot(i.pos.xy,float2(12.9898,78.233)))*43758.5453)-.5)/255.;
 return float4(GammaToLinearSpace(max(c,0.)),1);}
 ENDCG }
}
}
