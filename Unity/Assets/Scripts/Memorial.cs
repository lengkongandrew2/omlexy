using System;
using System.IO;
using System.Text;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Rendering;

public sealed class Memorial : MonoBehaviour {
    [Serializable] public class Settings {
        public int i,view;
        public bool env,gate,evening,measure,bloom;
    }
    Settings settings=new Settings();
    Dictionary<string,Transform> groups=new Dictionary<string,Transform>();
    Camera eye;
    Light sun;
    Vector3 focus,previous;
    float yaw,pitch,radius,lastPinch;
    static readonly Vector3 pivot=new Vector3(1.74f,0,-2.4f);
    static string NameOf(BinaryReader br){return Encoding.ASCII.GetString(br.ReadBytes(16)).TrimEnd('\0');}
    static Vector3 ReadPoint(BinaryReader r){return new Vector3(r.ReadSingle(),r.ReadSingle(),-r.ReadSingle());}
    void Awake(){
        gameObject.name="Memorial";
        eye=gameObject.AddComponent<Camera>();
        eye.fieldOfView=34;eye.nearClipPlane=.04f;eye.farClipPlane=170;
        eye.clearFlags=CameraClearFlags.SolidColor;
        eye.backgroundColor=new Color(.72f,.84f,.94f);
        QualitySettings.antiAliasing=4;
        QualitySettings.shadows=ShadowQuality.All;QualitySettings.shadowResolution=ShadowResolution.High;QualitySettings.shadowDistance=26;
        RenderSettings.ambientMode=AmbientMode.Trilight;
        RenderSettings.ambientSkyColor=new Color(.78f,.86f,.96f);
        RenderSettings.ambientEquatorColor=new Color(.57f,.65f,.59f);
        RenderSettings.ambientGroundColor=new Color(.38f,.37f,.3f);
        RenderSettings.fog=true;RenderSettings.fogMode=FogMode.ExponentialSquared;
        RenderSettings.fogColor=eye.backgroundColor;RenderSettings.fogDensity=.022f;
        sun=new GameObject("Daylight").AddComponent<Light>();
        sun.type=LightType.Directional;sun.shadows=LightShadows.Soft;sun.shadowBias=.024f;sun.shadowNormalBias=.18f;
        var shader=Resources.Load<Shader>("Stone");
        using(var br=new BinaryReader(new MemoryStream(Resources.Load<TextAsset>("Garden").bytes))){
            if(Encoding.ASCII.GetString(br.ReadBytes(4))!="OML1")throw new InvalidDataException("Garden");
            while(br.BaseStream.Position<br.BaseStream.Length){
                string group=NameOf(br),id=NameOf(br);
                Transform root;
                if(!groups.TryGetValue(group,out root)){
                    root=new GameObject(group).transform;groups.Add(group,root);
                    if(group=="Gate")root.position=pivot;
                }
                var material=new Material(shader){name=id};
                var col=new Color(br.ReadSingle(),br.ReadSingle(),br.ReadSingle());
                material.SetColor("_Color",col.gamma);
                material.SetFloat("_Roughness",br.ReadSingle());material.SetFloat("_Metallic",br.ReadSingle());
                bool leafy=group=="Plants"||group=="Border"||id=="Fern"||id=="Leaf";
                material.SetFloat("_Leaf",leafy?1:0);
                material.SetFloat("_Scale",id=="Lawn"?12:id=="Hills"||id=="Far"?1:95);
                int n=br.ReadInt32(),len=br.ReadInt32();
                var positions=new Vector3[n];var ids=new int[len];
                for(int j=0;j<n;j++)positions[j]=ReadPoint(br)-root.position;
                for(int j=0;j<len;j+=3){ids[j]=br.ReadInt32();ids[j+2]=br.ReadInt32();ids[j+1]=br.ReadInt32();}
                var mesh=new Mesh{name=id,indexFormat=n>65535?IndexFormat.UInt32:IndexFormat.UInt16};
                mesh.vertices=positions;mesh.triangles=ids;mesh.RecalculateNormals();mesh.RecalculateBounds();
                var obj=new GameObject(group+" "+id);obj.transform.SetParent(root,false);
                obj.AddComponent<MeshFilter>().sharedMesh=mesh;
                var renderer=obj.AddComponent<MeshRenderer>();renderer.sharedMaterial=material;
                renderer.shadowCastingMode=leafy?ShadowCastingMode.TwoSided:ShadowCastingMode.On;
                renderer.receiveShadows=true;
            }
        }
        Configure("{}");Preset(0);
    }
    public void Configure(string json){
        var next=JsonUtility.FromJson<Settings>(json);
        if(next.view!=settings.view)Preset(next.view);
        settings=next;
        for(int i=0;i<3;i++)groups["ABC"[i].ToString()].gameObject.SetActive(i==settings.i);
        groups["Ridges"].gameObject.SetActive(settings.env);
        groups["Gate"].localRotation=Quaternion.Euler(0,settings.gate?90:0,0);
        sun.transform.rotation=Quaternion.LookRotation(new Vector3(-.66f,settings.evening ? -.45f : -1f,.58f));
        sun.color=settings.evening?new Color(1,.76f,.52f):new Color(1,.97f,.9f);sun.intensity=settings.evening?1.1f:1.35f;
        Shader.SetGlobalFloat("_Highlight",settings.bloom ? .045f : 0f);
    }
    public void Zoom(float factor){radius=Mathf.Clamp(radius/factor,1,36);Pose();}
    public void Preset(int v){
        Vector3[] eyes={new Vector3(7.35f,3.2f,-5.42f),new Vector3(0,9,-.001f),new Vector3(0,2.55f,-9),new Vector3(.55f,.86f,-.11f),new Vector3(.55f,.86f,1.32f)};
        focus=v==3?new Vector3(-1.41f,.58f,-.08f):v==4?new Vector3(-1.41f,.58f,1.35f):new Vector3(0,.27f,0);
        Vector3 d=eyes[v]-focus;radius=d.magnitude*Mathf.Max(1,1.6f/eye.aspect);
        pitch=Mathf.Asin(d.normalized.y);yaw=Mathf.Atan2(d.x,-d.z);Pose();
    }
    void Pose(){
        pitch=Mathf.Clamp(pitch,.045f,1.5706f);
        transform.position=focus+radius*new Vector3(Mathf.Sin(yaw)*Mathf.Cos(pitch),Mathf.Sin(pitch),-Mathf.Cos(yaw)*Mathf.Cos(pitch));
        transform.LookAt(focus);
    }
    void Update(){
        if(Input.touchCount==2){
            float distance=Vector2.Distance(Input.GetTouch(0).position,Input.GetTouch(1).position);
            if(lastPinch>1)Zoom(distance/lastPinch);lastPinch=distance;previous=Input.mousePosition;return;
        }
        lastPinch=0;
        if(Input.GetMouseButtonDown(0))previous=Input.mousePosition;
        if(Input.GetMouseButton(0)){
            var delta=Input.mousePosition-previous;previous=Input.mousePosition;
            yaw-=delta.x*.006f;pitch-=delta.y*.006f;Pose();
        }
        if(Input.mouseScrollDelta.y!=0)Zoom(Mathf.Exp(Input.mouseScrollDelta.y*.1f));
    }
    void OnGUI(){
        if(!settings.measure)return;
        Mark(new Vector3(0,.15f,-2.52f),"4 m");Mark(new Vector3(2.1f,.15f,0),"5 m");Mark(new Vector3(-.4f,.28f,1.35f),"2.40 × 1 m");Mark(new Vector3(1.29f,.25f,-1.37f),"90 cm");
    }
    void Mark(Vector3 point,string label){var p=eye.WorldToScreenPoint(point);if(p.z>0)GUI.Box(new Rect(p.x-46,Screen.height-p.y-12,92,24),label);}
}
