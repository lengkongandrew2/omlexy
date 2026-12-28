using System;
using System.Collections;
using System.Globalization;
using System.IO;
using System.Runtime.InteropServices;
using System.Text;
using UnityEngine;
using UnityEngine.Networking;

// Menghubungkan halaman web dengan renderer: pengaturan, kamera, sentuhan dan label ukuran.
// Nama objek harus tetap Memorial karena halaman memanggilnya lewat SendMessage.
public sealed class Memorial : MonoBehaviour {
    [Serializable] public class Settings {
        public int i,view,denah,mode=1;
        public bool env=true,gate,evening,measure,spin,bloom=true;
    }
#if UNITY_WEBGL && !UNITY_EDITOR
    [DllImport("__Internal")] static extern void GardenReady();
    [DllImport("__Internal")] static extern void GardenFailed(string message);
    [DllImport("__Internal")] static extern void GardenLabels(string json);
#else
    static void GardenReady(){} static void GardenFailed(string m)=>Debug.LogError(m); static void GardenLabels(string j){}
#endif
    // Sama dengan VIEWS dan TALL di Web/world.js: mata, titik pandang, sudut.
    static readonly float[][] views={new[]{6.6f,2.1f,4.9f,0,1.32f,0,40},new[]{0,10.6f,.001f,0,0,0,36},new[]{0,2.3f,8.7f,0,1.1f,0,40},new[]{.37f,.77f,.11f,-1.41f,.58f,.08f,36},new[]{.37f,.77f,-1.32f,-1.41f,.58f,-1.35f,36}};
    static readonly float[][] centre={new[]{0,2.05f,7.4f,0,.98f,0,40},views[1],views[2],new[]{-1.14f,.77f,.03f,-1.14f,.58f,-1.75f,36},new[]{1.14f,.77f,.03f,1.14f,.58f,-1.75f,36}};
    static readonly float[][] tall={new[]{6.1f,2.05f,5.3f,0,1.2f,.1f,40},new[]{0,1.95f,6.3f,0,1.15f,0,40}};
    static readonly int[] heights={72,85,61,60};
    static readonly string[] sizes={"78 × 72 × 14 cm","83 × 85 × 16 cm","82 × 61 × 16 cm","100 × 80 × 14 cm"};
    Settings settings=new Settings();
    Taman garden;
    bool dirty=true,ready,shown;
    int view=-1,plan,wide,high;
    float azimuth,polar,radius,spinX,spinY,pinch;
    Vector3 focus;
    Vector2 previous;

    // Permintaan dikirim serentak di awal, lalu hasilnya diambil satu per satu oleh Taman.
    static readonly System.Collections.Generic.Dictionary<string,UnityWebRequest> waiting=new System.Collections.Generic.Dictionary<string,UnityWebRequest>();
    static void Ask(string name){
        if(waiting.ContainsKey(name))return;
        var r=UnityWebRequest.Get(new Uri(new Uri(Application.absoluteURL),name).ToString());r.SendWebRequest();waiting[name]=r;
    }
    public static IEnumerator Fetch(string name,Action<byte[]> done){
#if UNITY_EDITOR
        done(File.ReadAllBytes(Path.Combine(Application.dataPath,"../../Web",name)));yield break;
#else
        Ask(name);var r=waiting[name];waiting.Remove(name);
        while(!r.isDone)yield return null;
        using(r){if(r.result!=UnityWebRequest.Result.Success)throw new IOException(name+" "+r.error);done(r.downloadHandler.data);}
#endif
    }
    void Awake(){
        gameObject.name="Memorial";
        var c=gameObject.AddComponent<Camera>();c.cullingMask=0;c.clearFlags=CameraClearFlags.SolidColor;c.backgroundColor=new Color(.8f,.86f,.8f);c.allowHDR=c.allowMSAA=false;
#if UNITY_WEBGL && !UNITY_EDITOR
        WebGLInput.captureAllKeyboardInput=false;
#endif
        garden=new Taman(Fetch,Application.isMobilePlatform||SystemInfo.maxTextureSize<8192);
#if !UNITY_EDITOR
        foreach(var name in Taman.Files)Ask(name);
#endif
        StartCoroutine(Guard(Open()));
    }
    IEnumerator Open(){yield return garden.Load();yield return garden.Mood(settings.env,settings.evening);ready=true;dirty=true;}
    // Meneruskan kegagalan memuat ke halaman supaya versi Three.js bisa menggantikan.
    IEnumerator Guard(IEnumerator job){
        var stack=new System.Collections.Generic.Stack<IEnumerator>();stack.Push(job);
        while(stack.Count>0){
            object step;try{if(!stack.Peek().MoveNext()){stack.Pop();continue;}step=stack.Peek().Current;}catch(Exception e){GardenFailed(e.Message);yield break;}
            if(step is IEnumerator inner&&!(step is CustomYieldInstruction))stack.Push(inner);else yield return step;
        }
    }
    public void Configure(string json){
        settings=JsonUtility.FromJson<Settings>(json);
        garden.design=Mathf.Clamp(settings.i,0,3);garden.layout=Mathf.Clamp(settings.denah,0,1);garden.above=settings.view==1;garden.gate=settings.gate;garden.bloom=settings.bloom;
        if(settings.view!=view||settings.denah!=plan)Preset(settings.view);
        if(ready)StartCoroutine(Guard(Change()));dirty=true;
    }
    IEnumerator Change(){yield return garden.Mood(settings.env,settings.evening);dirty=true;}
    public void Zoom(float factor){radius/=factor;dirty=true;}
    public void Preset(int v){
        view=Mathf.Clamp(v,0,4);plan=garden.layout;float ratio=(float)Screen.width/Screen.height;bool up=ratio<.8f&&view==0;var a=up?tall[plan]:(plan==1?centre:views)[view];
        focus=new Vector3(a[3],a[4],a[5]);var d=new Vector3(a[0],a[1],a[2])-focus;
        radius=d.magnitude*Mathf.Max(1,(view>=3?.95f:up?1.06f:1.29f)/ratio);polar=Mathf.Acos(d.normalized.y);azimuth=Mathf.Atan2(d.x,d.z);garden.fov=a[6];
        spinX=spinY=0;dirty=true;
    }
    // Menyelesaikan penghalusan lalu menggambar langsung ke kanvas untuk Simpan gambar.
    public void Finish(){if(!ready)return;Pose();garden.Finish(Screen.width,Screen.height);garden.Show(null);}
    void Pose(){
        polar=Mathf.Clamp(polar,1e-4f,Mathf.PI*.488f);radius=Mathf.Clamp(radius,1.45f,38);
        garden.target=focus;garden.eye=focus+radius*new Vector3(Mathf.Sin(polar)*Mathf.Sin(azimuth),Mathf.Cos(polar),Mathf.Sin(polar)*Mathf.Cos(azimuth));
    }
    void Pan(Vector2 d){
        float s=2*radius*Mathf.Tan(garden.fov*Mathf.Deg2Rad/2)/Screen.height;
        Vector3 right=new Vector3(Mathf.Cos(azimuth),0,-Mathf.Sin(azimuth)),ahead=new Vector3(-Mathf.Sin(azimuth),0,-Mathf.Cos(azimuth));focus-=(right*d.x+ahead*d.y)*s;dirty=true;
    }
    void Controls(){
        if(Input.touchCount>=2){
            Vector2 a=Input.GetTouch(0).position,b=Input.GetTouch(1).position,mid=(a+b)/2;float distance=Vector2.Distance(a,b);
            if(pinch>1){Zoom(distance/pinch);Pan(mid-previous);}pinch=distance;previous=mid;return;
        }
        if(pinch>0){pinch=0;previous=Input.mousePosition;return;}
        Vector2 at=Input.mousePosition;
        if(Input.GetMouseButtonDown(0)||Input.GetMouseButtonDown(1))previous=at;
        if(Input.GetMouseButton(0)){var d=(at-previous)*(2*Mathf.PI/Screen.height);spinX-=d.x*.12f;spinY+=d.y*.12f;}
        else if(Input.GetMouseButton(1))Pan(at-previous);
        previous=at;
        float wheel=Input.mouseScrollDelta.y;if(wheel!=0)Zoom(Mathf.Exp(Mathf.Clamp(wheel,-3,3)*.08f));
        if(Mathf.Abs(spinX)+Mathf.Abs(spinY)>1e-5f){azimuth+=spinX;polar+=spinY;spinX*=.88f;spinY*=.88f;dirty=true;}else spinX=spinY=0;
    }
    void Update(){
        if(!ready||settings.mode!=1)return;
        if(wide!=Screen.width||high!=Screen.height){bool first=wide==0;wide=Screen.width;high=Screen.height;if(first)Preset(settings.view);dirty=true;}
        Controls();if(settings.spin){azimuth-=Time.deltaTime*.115f;dirty=true;}Pose();bool moved=dirty;dirty=false;garden.Render(wide,high,moved);if(moved)Labels();
        if(!shown){shown=true;GardenReady();}
    }
    void OnRenderImage(RenderTexture from,RenderTexture to)=>garden.Show(to);
    void Labels(){
        var s=new StringBuilder("[");
        if(settings.measure){
            var m=garden.Projection((float)wide/high)*Taman.Look(garden.eye,garden.target);
            void Mark(float x,float y,float z,string t){
                var p=m*new Vector4(x,y,z,1);if(p.w<=0)return;if(s.Length>1)s.Append(',');
                s.AppendFormat(CultureInfo.InvariantCulture,"[{0:0.####},{1:0.####},\"{2}\"]",(p.x/p.w+1)/2,(1-p.y/p.w)/2,t);}
            string bed=garden.design==3?"Nisan 100 × 80 cm":"2,40 × 1 m";
            if(view>=3)Mark(plan==1?(view==3?-1.14f:1.14f):-1.39f,heights[garden.design]/100f+.36f,plan==1?-1.73f:view==3?.08f:-1.35f,sizes[garden.design]);
            else if(plan==1){Mark(0,.15f,2.56f,"4 m");Mark(2.1f,.16f,0,"5 m");Mark(1.14f,.36f,-.6f,bed);Mark(0,.25f,1.42f,"90 cm");Mark(-1.92f,.8f,.8f,"72 cm");}
            else{Mark(0,.15f,2.56f,"4 m");Mark(2.1f,.16f,0,"5 m");Mark(-.39f,.36f,-1.35f,bed);Mark(1.29f,.25f,1.42f,"90 cm");Mark(-1.92f,.8f,.8f,"72 cm");}
        }
        GardenLabels(s.Append(']').ToString());
    }
}
