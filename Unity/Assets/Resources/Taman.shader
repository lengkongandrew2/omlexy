// Terjemahan material Web/garden.js. Koordinat dunia memakai kaidah tangan kanan Three.js,
// sehingga arah matahari, panorama dan peta tanah sama persis dengan versi web.
Shader "Memorial/Taman" {
SubShader {
CGINCLUDE
#pragma target 3.5
#pragma multi_compile_instancing
#pragma instancing_options assumeuniformscaling nolodfade nolightprobe nolightmap
#include "UnityCG.cginc"
#define PIf 3.14159265
#define GROUND 13.
#define STRIP 1.8
#define LAT0 -5.
#define LAT1 40.
UNITY_DECLARE_SHADOWMAP(_Shadow);
sampler2D _Strip,_SkyEnv,_Ao;
float4x4 _ToShadow;
float4 _SH[9];
float4 _ShadowSize; // teks, bias normal, bias kedalaman (meter), radius
float3 _Eye,_LightDir,_LightColor,_Ground;
float _Ambient,_Amb,_Dome;float2 _Spin;
// Langit diputar terhadap taman pada denah 2.
float3 toSky(float3 d){return float3(_Spin.x*d.x+_Spin.y*d.z,d.y,_Spin.x*d.z-_Spin.y*d.x);}
struct A {float4 vertex:POSITION;float3 normal:NORMAL;float4 tint:COLOR;float2 uv:TEXCOORD0;UNITY_VERTEX_INPUT_INSTANCE_ID};
struct V {float4 pos:SV_POSITION;float3 w:TEXCOORD0;float3 n:TEXCOORD1;float4 tint:TEXCOORD2;float3 uv:TEXCOORD3;};
V vert(A v){
 UNITY_SETUP_INSTANCE_ID(v);V o;float4x4 M=unity_ObjectToWorld;
 o.w=mul(M,float4(v.vertex.xyz,1)).xyz;o.pos=mul(UNITY_MATRIX_VP,float4(o.w,1));
 float3 s=float3(dot(M._m00_m10_m20,M._m00_m10_m20),dot(M._m01_m11_m21,M._m01_m11_m21),dot(M._m02_m12_m22,M._m02_m12_m22));
 o.n=normalize(mul((float3x3)M,v.normal/s));o.tint=v.tint;
 o.uv=float3(v.uv,frac(sin(dot(M._m03_m23,float2(12.9898,78.233)))*43758.5453));return o;}
float3 shade(float4 t){return t.rgb*t.rgb*1.21;}
float hash(float2 p){return frac(sin(dot(p,float2(127.1,311.7)))*43758.5453);}
float vnoise(float2 p){float2 i=floor(p),f=frac(p);f=f*f*(3.-2.*f);return lerp(lerp(hash(i),hash(i+float2(1,0)),f.x),lerp(hash(i+float2(0,1)),hash(i+1.),f.x),f.y);}
float2 equirect(float3 d){return float2(atan2(d.z,d.x)/6.2831853+.5,asin(clamp(d.y,-1.,1.))/PIf+.5);}
float2 skyUV(float3 d){return float2(atan2(d.x,-d.z)/6.2831853+.5,(degrees(asin(clamp(d.y,-1.,1.)))-LAT0)/(LAT1-LAT0));}
float3 env(float3 d,float lod){return tex2Dlod(_SkyEnv,float4(equirect(d),0,lod)).rgb;}
float3 irradiance(float3 n){ // rata-rata cahaya langit (iradiansi / pi)
 n=toSky(n);
 float3 r=_SH[0].rgb+_SH[1].rgb*n.y+_SH[2].rgb*n.z+_SH[3].rgb*n.x+_SH[4].rgb*n.x*n.y+_SH[5].rgb*n.y*n.z+_SH[6].rgb*(3.*n.z*n.z-1.)+_SH[7].rgb*n.x*n.z+_SH[8].rgb*(n.x*n.x-n.y*n.y);return max(r,0.);}
float tap(float3 p){return UNITY_SAMPLE_SHADOW(_Shadow,p);}
float shadow(float3 w,float3 n){
 float3 p=mul(_ToShadow,float4(w+n*_ShadowSize.y+_LightDir*_ShadowSize.z,1)).xyz;
 if(any(p<0.)||any(p>1.))return 1.;
 float e=_ShadowSize.x*_ShadowSize.w,s=0.;
 for(int x=-1;x<2;x++)for(int y=-1;y<2;y++)s+=tap(float3(p.xy+float2(x,y)*e,p.z));
 return s/9.;}
float2 dfg(float r,float nv){float4 q=r*float4(-1,-.0275,-.572,.022)+float4(1,.0425,1.04,-.04);float a=min(q.x*q.x,exp2(-9.28*nv))*q.x+q.y;return float2(-1.04,1.04)*a+q.zw;}
// Satu persamaan cahaya untuk semua bahan: matahari atau satu arah kubah langit, ditambah peta lingkungan.
float3 light(float3 w,float3 face,float3 n,float3 up,float3 albedo,float rough,float metal,float occ,float thin,float3 thinColor){
 float3 v=normalize(_Eye-w),g=max(abs(ddx(face)),abs(ddy(face)));
 rough=min(max(rough,.0525)+max(max(g.x,g.y),g.z),1.);
 float3 dif=albedo*(1.-metal),F0=lerp(.04,albedo,metal),h=normalize(v+_LightDir);
 float nl=saturate(dot(n,_LightDir)),nv=saturate(dot(n,v)),nh=saturate(dot(n,h)),vh=saturate(dot(v,h)),a=rough*rough,a2=a*a;
 float3 li=_LightColor*shadow(w,face),c=li*nl*dif/PIf;
 float d=nh*nh*(a2-1.)+1.,D=a2/(PIf*d*d),G=.5/max(nl*sqrt(a2+(1.-a2)*nv*nv)+nv*sqrt(a2+(1.-a2)*nl*nl),1e-6);
 c+=li*nl*(F0+(1.-F0)*exp2((-5.55473*vh-6.98316)*vh))*D*G*(1.-_Dome);
 c+=li*thin*dif*thinColor/PIf*max(dot(-n,_LightDir),0.);
 float3 E=irradiance(n)*_Amb*_Ambient*occ+(1.-_Ambient)*(.35+.65*occ)*_Ground*(.5-.5*up.y);
 float3 rd=normalize(lerp(reflect(-v,n),n,a)),L=env(toSky(rd),clamp(7.+1.6*log2(rough),0.,6.))*_Amb*lerp(1.,occ,.85);
 float2 f=dfg(rough,nv);float3 fss=F0*f.x+f.y,avg=F0+(1.-F0)*.047619;float ems=1.-f.x-f.y;float3 ms=fss*avg/(1.-ems*avg)*ems,tot=fss+ms;
 return c+L*fss+ms*E+dif*(1.-max(max(tot.r,tot.g),tot.b))*E;}
ENDCG
 Pass { Name "Depth" Cull Off ColorMask 0
 CGPROGRAM
 #pragma vertex vert
 #pragma fragment frag
 float4 frag(V i):SV_Target{return 0;}
 ENDCG }
 Pass { Name "Stone" Cull Back
 CGPROGRAM
 #pragma vertex vert
 #pragma fragment frag
 sampler2D _C,_N;float _Tile,_Bump,_Lawn,_Floor,_Damp;
 float4 frag(V i):SV_Target{
 float3 u=normalize(i.n),a=abs(u),q=i.w*_Tile,dx=ddx(q),dy=ddy(q),T,B;float2 p,gx,gy;
 if(a.y>=a.x&&a.y>=a.z){p=q.xz;gx=dx.xz;gy=dy.xz;T=float3(1,0,0);B=float3(0,0,1);}
 else if(a.x>a.z){p=q.zy+.37;gx=dx.zy;gy=dy.zy;T=float3(0,0,1);B=float3(0,1,0);}
 else{p=q.xy+.71;gx=dx.xy;gy=dy.xy;T=float3(1,0,0);B=float3(0,1,0);}
 float3 c=tex2Dgrad(_C,p,gx,gy).rgb,pn=tex2Dgrad(_N,p,gx,gy).rgb;float occ=i.tint.a;
 if(_Lawn>.5){
 float2 r=float2(.8*p.x-.6*p.y,.6*p.x+.8*p.y)*.31;c=c*.55+.45*c*tex2Dgrad(_C,r,gx*.31,gy*.31).rgb*float3(10.5,6.5,26.);
 float big=vnoise(i.w.xz*.42)*.6+vnoise(i.w.xz*1.7+9.)*.4;c*=lerp(float3(.80,.86,.78),float3(1.24,1.15,1.05),big);}
 if(_Floor>.5){float2 g=i.w.xz/GROUND*float2(1,-1)+.5,e=smoothstep(0.,.06,g)*smoothstep(0.,.06,1.-g);occ*=lerp(1.,tex2Dlod(_Ao,float4(g,0,0)).r,e.x*e.y);}
 if(_Damp>.5){float damp=vnoise(i.w.xz*7.+i.w.y*9.)*.6+vnoise(i.w.zx*23.)*.4;c*=lerp(1.,float3(.72,.76,.62),smoothstep(.55,.95,damp)*smoothstep(.16,0.,i.w.y)*.7);}
 float2 t=(pn.rg*2.-1.)*_Bump;float3 n=normalize(u+T*t.x+B*t.y);
 float3 o=light(i.w,u,n,u,c*shade(i.tint),pn.b,0.,occ,0.,1.);
 if(_Lawn>.5){
 float3 d=toSky(normalize(i.w-_Eye));float e=degrees(asin(d.y));float2 k=skyUV(d);
 float3 far=tex2Dlod(_Strip,float4(k.x,max(k.y,.012),0,0)).rgb*STRIP,low=env(d,0.);
 low*=.70+.34*vnoise(i.w.xz*.55)+.18*vnoise(i.w.xz*2.1+3.)+.10*vnoise(i.w.xz*6.3);
 float wob=1.1*(vnoise(i.w.xz*.35)-.5);far=lerp(low,far,smoothstep(-4.75,-4.2,e+wob*.3));o=lerp(o,far,smoothstep(-10.,-4.6,e+wob));}
 return float4(o,1);}
 ENDCG }
 Pass { Name "Plain" Cull Back
 CGPROGRAM
 #pragma vertex vert
 #pragma fragment frag
 float3 _Base;float _Rough,_Metal;
 float4 frag(V i):SV_Target{float3 n=normalize(i.n);return float4(light(i.w,n,n,n,_Base*shade(i.tint),_Rough,_Metal,i.tint.a,0.,1.),1);}
 ENDCG }
 Pass { Name "Plant" Cull Off
 CGPROGRAM
 #pragma vertex vert
 #pragma fragment frag
 sampler2D _C;float _Kind,_Rough,_Thin;float3 _ThinColor; // 0 daun, 1 kelopak, 2 rumput
 float4 frag(V i,bool front:SV_IsFrontFace):SV_Target{
 float3 u=normalize(i.n),n=_Kind>1.5||front?u:-u,c=shade(i.tint);float occ=i.tint.a;
 if(_Kind<.5)c*=tex2D(_C,i.uv.xy).rgb;
 if(_Kind<.5||_Kind>1.5)c*=lerp(float3(.82,.87,.82),float3(1.18,1.13,1.06),i.uv.z);
 if(_Kind>1.5)occ*=lerp(1.,tex2Dlod(_Ao,float4(clamp(i.w.xz/GROUND*float2(1,-1)+.5,.01,.99),0,0)).r,.8);
 return float4(light(i.w,n,n,u,c,_Rough,0.,occ,_Thin,_ThinColor),1);}
 ENDCG }
 Pass { Name "Sky" Cull Off ZWrite Off
 CGPROGRAM
 #pragma vertex vert
 #pragma fragment frag
 float4 frag(V i):SV_Target{float3 n=toSky(normalize(i.w-_Eye));float2 q=skyUV(n);
 float3 c=tex2Dlod(_Strip,float4(q.x,clamp(q.y,.004,.996),0,0)).rgb*STRIP;return float4(lerp(c,env(n,0.),smoothstep(.80,.97,q.y)),1);}
 ENDCG }
}
}
