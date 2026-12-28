Shader "Memorial/Garden" {
Properties { _Color("Color",Color)=(1,1,1,1) _Roughness("Roughness",Range(0,1))=.65 _Metallic("Metal",Range(0,1))=0 _Scale("Scale",Float)=80 _Leaf("Leaf",Float)=0 }
SubShader {
 Tags {"RenderType"="Opaque"}
 Cull Off
 CGPROGRAM
 #pragma surface surf Standard fullforwardshadows addshadow
 #pragma target 3.0
 fixed4 _Color;
 float _Roughness,_Metallic,_Scale,_Leaf,_Highlight;
 struct Input {float3 worldPos;float3 viewDir;float facing:VFACE;};
 float hash(float3 p){p=frac(p*.1031);p+=dot(p,p.yzx+33.33);return frac((p.x+p.y)*p.z);}
 float noise3(float3 p){
 float3 i=floor(p),f=frac(p);f=f*f*(3.-2.*f);
 return lerp(lerp(lerp(hash(i),hash(i+float3(1,0,0)),f.x),lerp(hash(i+float3(0,1,0)),hash(i+float3(1,1,0)),f.x),f.y),lerp(lerp(hash(i+float3(0,0,1)),hash(i+float3(1,0,1)),f.x),lerp(hash(i+float3(0,1,1)),hash(i+1.),f.x),f.y),f.z);}
 void surf(Input IN,inout SurfaceOutputStandard o){
 float3 p=IN.worldPos*_Scale;
 float h=noise3(p)*.62+noise3(p*3.7)*.38;
 o.Albedo=_Color.rgb*(.69+.62*h);
 o.Metallic=_Metallic;o.Smoothness=saturate(1.-_Roughness+.16*(h-.5));
 o.Occlusion=.79+.21*h;
 o.Emission=o.Albedo*(_Leaf*(IN.facing < 0 ? .12 : .025)+_Highlight*smoothstep(.7,1.,h));
 }
 ENDCG
}
FallBack "Diffuse"
}
