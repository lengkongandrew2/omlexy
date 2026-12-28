using System;
using System.Collections;
using System.Collections.Generic;
using System.IO;
using System.IO.Compression;
using System.Text;
using UnityEngine;
using UnityEngine.Rendering;

// Renderer taman. Membaca berkas yang sama dengan situs (Taman.bin, tex/) dan menjalankan langkah yang
// sama dengan Web/garden.js. Semua koordinat memakai kaidah tangan kanan Three.js.
public sealed class Taman {
#pragma warning disable 649
    [Serializable] class Move {public float[] P,M;}
    [Serializable] class Head {public Part[] parts;public Move move;public float gate,turn;}
    [Serializable] class Copies {public int n,o;}
    [Serializable] class Part {public string g,m,d,w;public int n,i,p,nr,c,u,ix,l;public float k;public float[] lo;public Copies inst;}
#pragma warning restore 649
    sealed class Item {public Mesh mesh;public Material material;public int pass;public string group,only,grave;public int layout,count;public bool casts;public List<Matrix4x4[]> copies;}
    sealed class Sky {public Texture2D map;public Vector4[] sh;public Vector3[] grid;public Vector3 bottom;}
    const int Depth=0,Stone=1,Plain=2,Plant=3,Back=4;
    const float Amb=.82f;
    static readonly Vector3 pivot=new Vector3(1.74f,0,2.4f);
    readonly bool low;
    readonly int frames;
    readonly Func<string,Action<byte[]>,IEnumerator> fetch;
    readonly Dictionary<string,Texture2D> grounds=new Dictionary<string,Texture2D>();
    Head head;
    readonly List<Item> items=new List<Item>();
    readonly Dictionary<string,Material> materials=new Dictionary<string,Material>();
    readonly Dictionary<string,Sky> skies=new Dictionary<string,Sky>();
    readonly Dictionary<string,Texture2D> strips=new Dictionary<string,Texture2D>();
    readonly Material source,screen;
    readonly CommandBuffer cb=new CommandBuffer{name="Taman"};
    readonly Mesh cube;
    RenderTexture shadow,move,still,last,sum,merged;
    readonly RenderTexture[] glow=new RenderTexture[5],lift=new RenderTexture[5];
    Sky sky;Texture2D strip;Vector2 spin=new Vector2(1,0);Vector3 sunDir,sunColor;
    int width,height,n;
    float quality=1,slow,before,settle;
    public int layout;      // 0 pintu di samping, 1 pintu di tengah
    public bool above;      // tampilan dari atas menyembunyikan tajuk pohon
    public bool Ready=>sky!=null;
    public bool bloom=true,gate;
    public int design;
    public int Samples=>n;
    // Kamera
    public Vector3 eye,target;
    public float fov=40;

    public Taman(Func<string,Action<byte[]>,IEnumerator> fetch,bool low){
        this.fetch=fetch;this.low=low;frames=low?40:64;
        source=Resources.Load<Material>("Taman");screen=new Material(Resources.Load<Shader>("Layar"));
        cube=new Mesh{vertices=new[]{new Vector3(-1,-1,-1),new Vector3(1,-1,-1),new Vector3(1,1,-1),new Vector3(-1,1,-1),new Vector3(-1,-1,1),new Vector3(1,-1,1),new Vector3(1,1,1),new Vector3(-1,1,1)},
            triangles=new[]{0,1,2,0,2,3,4,6,5,4,7,6,0,4,5,0,5,1,3,2,6,3,6,7,1,5,6,1,6,2,0,3,7,0,7,4}};
        cube.normals=new Vector3[8].Select1(Vector3.up);cube.colors32=new Color32[8];cube.uv=new Vector2[8];
    }

    // ---------------------------------------------------------------- data
    static byte[] Unzip(byte[] b){
        // Sebagian server sudah membuka gzip lewat Content-Encoding.
        if(b.Length<2||b[0]!=31||b[1]!=139)return b;
        using(var z=new GZipStream(new MemoryStream(b),CompressionMode.Decompress))using(var o=new MemoryStream()){z.CopyTo(o);return o.ToArray();}
    }
    IEnumerator Picture(string name,bool srgb,bool repeat,bool mips,Action<Texture2D> done){
        byte[] raw=null;yield return fetch("tex/"+name+".jpg",b=>raw=b);
        var t=new Texture2D(2,2,TextureFormat.RGB24,mips,!srgb){name=name};
        if(!t.LoadImage(raw,!low||!mips))throw new InvalidDataException(name);
        if(low&&mips&&t.width>512){ // hemat memori di ponsel
            int skip=(int)Mathf.Log(t.width/512,2);var s=new Texture2D(512,512,t.format,true,!srgb){name=name};
            for(int m=0;m<s.mipmapCount;m++)s.SetPixelData(t.GetPixelData<byte>(m+skip),m);
            s.Apply(false,true);UnityEngine.Object.Destroy(t);t=s;}
        t.wrapModeU=repeat?TextureWrapMode.Repeat:TextureWrapMode.Clamp;t.wrapModeV=repeat&&mips?TextureWrapMode.Repeat:TextureWrapMode.Clamp;
        t.filterMode=mips?FilterMode.Trilinear:FilterMode.Bilinear;t.anisoLevel=mips?(low?4:8):1;done(t);
    }
    static readonly Dictionary<string,(string file,float tile,float bump)> stones=new Dictionary<string,(string,float,float)>{
        {"Granite",("granite",.45f,.5f)},{"Basalt",("basalt",.45f,.25f)},{"Ivory",("ivory",.6f,.6f)},{"Concrete",("concrete",1.1f,.9f)},
        {"Paver",("paver",.62f,1)},{"Soil",("soil",.55f,1.5f)},{"Wood",("wood",.8f,.8f)},{"Lawn",("turf",1.15f,1)},{"Gravel",("gravel",.4f,1.2f)},{"Bark",("bark",.6f,1.3f)}};
    static readonly Dictionary<string,(Vector3 color,float rough,float metal)> plains=new Dictionary<string,(Vector3,float,float)>{
        {"White",(new Vector3(.90f,.89f,.84f),.5f,0)},{"Gold",(new Vector3(.95f,.66f,.27f),.34f,.55f)},{"Iron",(new Vector3(.016f,.019f,.019f),.38f,.35f)}};
    // Semua berkas yang selalu dibutuhkan, untuk diunduh serentak.
    public static IEnumerable<string> Files{get{
        yield return "Taman.bin";yield return "tex/leaf_c.jpg";yield return "tex/ground_1.jpg";
        foreach(var s in stones.Values){yield return "tex/"+s.file+"_c.jpg";yield return "tex/"+s.file+"_n.jpg";}}}
    static int PassOf(string m)=>stones.ContainsKey(m)?Stone:plains.ContainsKey(m)?Plain:Plant;
    Material Make(string m,List<IEnumerator> jobs){
        if(materials.TryGetValue(m,out var r))return r;
        r=materials[m]=new Material(source){name=m,enableInstancing=true};
        if(stones.TryGetValue(m,out var s)){
            r.SetFloat("_Tile",1/s.tile);r.SetFloat("_Bump",s.bump);r.SetFloat("_Lawn",m=="Lawn"?1:0);r.SetFloat("_Floor",m=="Lawn"||m=="Gravel"?1:0);r.SetFloat("_Damp",m=="Concrete"||m=="Paver"?1:0);
            var x=r;jobs.Add(Picture(s.file+"_c",true,true,true,t=>x.SetTexture("_C",t)));jobs.Add(Picture(s.file+"_n",false,true,true,t=>x.SetTexture("_N",t)));
        }else if(plains.TryGetValue(m,out var p)){
            r.SetVector("_Base",p.color);r.SetFloat("_Rough",p.rough);r.SetFloat("_Metal",p.metal);
        }else{
            bool leaf=m=="Leaf",blade=m=="Blade";
            r.SetFloat("_Kind",leaf?0:blade?2:1);r.SetFloat("_Rough",leaf?.52f:blade?.75f:.62f);r.SetFloat("_Thin",leaf?.55f:blade?.35f:.6f);
            r.SetVector("_ThinColor",m=="Petal"?new Vector3(1,.97f,.9f):new Vector3(1.35f,1.45f,.65f));
            var x=r;if(leaf)jobs.Add(Picture("leaf_c",true,false,true,t=>x.SetTexture("_C",t)));
        }
        return r;
    }
    public IEnumerator Load(){
        byte[] b=null;yield return fetch("Taman.bin",x=>b=x);b=Unzip(b);
        if(Encoding.ASCII.GetString(b,0,4)!="TMN1")throw new InvalidDataException("Taman.bin");
        int len=BitConverter.ToInt32(b,4),at=8+len;head=JsonUtility.FromJson<Head>(Encoding.UTF8.GetString(b,8,len));
        var jobs=new List<IEnumerator>();
        var shapes=new Dictionary<string,Mesh>();
        foreach(var e in head.parts){
            // Beberapa bagian memakai data yang sama dengan skala atau susunan berbeda.
            string id=e.p+" "+e.k+" "+e.lo[0]+" "+e.lo[1]+" "+e.lo[2];
            if(!shapes.TryGetValue(id,out var mesh)){
            var pos=new Vector3[e.n];var nor=new Vector3[e.n];var tint=new Color32[e.n];var uv=new Vector2[e.n];float k=e.k/65535;
            for(int j=0;j<e.n;j++){
                int p=at+e.p+j*6,q=at+e.nr+j*3,c=at+e.c+j*4;
                pos[j]=new Vector3(BitConverter.ToUInt16(b,p)*k+e.lo[0],BitConverter.ToUInt16(b,p+2)*k+e.lo[1],BitConverter.ToUInt16(b,p+4)*k+e.lo[2]);
                nor[j]=new Vector3((sbyte)b[q],(sbyte)b[q+1],(sbyte)b[q+2])/127;tint[j]=new Color32(b[c],b[c+1],b[c+2],b[c+3]);
                if(e.u>0)uv[j]=new Vector2(b[at+e.u+j*2]/255f,b[at+e.u+j*2+1]/255f);
            }
            var ids=new int[e.i];bool wide=e.n>65535;
            // Unity menganggap urutan searah jarum jam sebagai sisi depan.
            for(int j=0;j<e.i;j++){int w=j%3==1?j+1:j%3==2?j-1:j;ids[w]=wide?(int)BitConverter.ToUInt32(b,at+e.ix+j*4):BitConverter.ToUInt16(b,at+e.ix+j*2);}
            mesh=shapes[id]=new Mesh{name=e.g+" "+e.m,indexFormat=wide?IndexFormat.UInt32:IndexFormat.UInt16};
            mesh.vertices=pos;mesh.normals=nor;mesh.colors32=tint;mesh.uv=uv;mesh.triangles=ids;mesh.UploadMeshData(true);}
            bool lawn=e.g=="Rumput",stones=e.g=="Kerikil";var item=new Item{mesh=mesh,material=Make(e.m,jobs),pass=PassOf(e.m),group=e.g,only=e.d,grave=e.w,layout=e.l,casts=!lawn&&!stones&&e.m!="Lawn"&&e.m!="Gravel"&&e.g!="Ukiran"};int count=1;
            if(e.inst!=null&&e.inst.n>0){
                count=e.inst.n;if((lawn||stones)&&low)count=Mathf.Max(1,count/2);item.copies=new List<Matrix4x4[]>();
                for(int from=0;from<count;from+=500){
                    var list=new Matrix4x4[Mathf.Min(500,count-from)];
                    for(int j=0;j<list.Length;j++){
                        int o=at+e.inst.o+(from+j)*10;float V(int f)=>BitConverter.ToInt16(b,o+f*2);
                        float s=V(4)/10000,w=lawn?.062f:s;
                        list[j]=Turn(new Vector3(V(0),V(1),V(2))/1000,V(3)/5000)*Matrix4x4.Scale(new Vector3(w,s,w));
                    }
                    item.copies.Add(list);
                }
            }
            item.count=e.i/3*count;items.Add(item);
        }
        foreach(var j in jobs)yield return j;
    }
    // Putaran sumbu Y kaidah tangan kanan, lalu geser.
    static Matrix4x4 Turn(Vector3 p,float a){
        float c=Mathf.Cos(a),s=Mathf.Sin(a);var m=Matrix4x4.identity;m.m00=c;m.m02=s;m.m20=-s;m.m22=c;m.m03=p.x;m.m13=p.y;m.m23=p.z;return m;}

    static Sky Decode(byte[] b){
        const int w=512,h=256;var s=new Sky{sh=new Vector4[9],grid=new Vector3[32*16]};
        var half=new ushort[w*h*4];var one=Mathf.FloatToHalf(1);
        for(int y=0;y<h;y++){
            float lat=((y+.5f)/h-.5f)*Mathf.PI,cl=Mathf.Cos(lat),dy=Mathf.Sin(lat),area=cl*Mathf.PI/h*2*Mathf.PI/w;
            for(int x=0;x<w;x++){
                int i=(y*w+x)*4;float m=Mathf.Pow(2,b[i+3]-136);var v=new Vector3(b[i]*m,b[i+1]*m,b[i+2]*m);
                half[i]=Mathf.FloatToHalf(v.x);half[i+1]=Mathf.FloatToHalf(v.y);half[i+2]=Mathf.FloatToHalf(v.z);half[i+3]=one;
                s.grid[(y>>4)*32+(x>>4)]+=v/256;if(y<64)s.bottom+=v/(64*w);
                float lon=((x+.5f)/w-.5f)*2*Mathf.PI,dx=Mathf.Cos(lon)*cl,dz=Mathf.Sin(lon)*cl;
                Vector4 a=v*area;
                s.sh[0]+=a*.0795775f;s.sh[1]+=a*(.1591549f*dy);s.sh[2]+=a*(.1591549f*dz);s.sh[3]+=a*(.1591549f*dx);
                s.sh[4]+=a*(.2984155f*dx*dy);s.sh[5]+=a*(.2984155f*dy*dz);s.sh[6]+=a*(.0248680f*(3*dz*dz-1));s.sh[7]+=a*(.2984155f*dx*dz);s.sh[8]+=a*(.0746039f*(dx*dx-dy*dy));
            }
        }
        s.map=new Texture2D(w,h,TextureFormat.RGBAHalf,true,true){wrapModeU=TextureWrapMode.Repeat,wrapModeV=TextureWrapMode.Clamp,filterMode=FilterMode.Trilinear};
        s.map.SetPixelData(half,0);s.map.Apply(true,true);return s;
    }
    // Memuat langit dan panorama untuk satu suasana, lalu memakainya.
    string want="";
    public IEnumerator Mood(bool mountain,bool evening){
        string key=evening?"evening":"day",place=(mountain?"mountain_":"garden_")+key,floor=(layout+1)+(design==3?"d":""),id=place+floor;
        n=0;if(id==want)yield break;want=id;
        if(!skies.ContainsKey(key)){byte[] b=null;yield return fetch("tex/env_"+key+".bin",x=>b=x);skies[key]=Decode(Unzip(b));}
        if(!strips.ContainsKey(place)){Texture2D s=null;yield return Picture(place+(low?"_s":""),true,true,false,t=>s=t);strips[place]=s;}
        if(!grounds.ContainsKey(floor)){Texture2D s=null;yield return Picture("ground_"+floor,false,false,true,t=>s=t);grounds[floor]=s;}
        if(id!=want)yield break;
        Shader.SetGlobalTexture("_Ao",grounds[floor]);float a=layout==1?head.turn:0,c=Mathf.Cos(a),q=Mathf.Sin(a);spin=new Vector2(c,q);
        sky=skies[key];strip=strips[place];
        sunDir=new Vector3(4*c+2*q,evening?1.75f:7,4*q-2*c).normalized;sunColor=evening?new Vector3(1,.66f,.36f)*3.3f:new Vector3(1,.955f,.87f)*4;n=0;
    }

    // ---------------------------------------------------------------- gambar
    static RenderTexture Target(int w,int h,RenderTextureFormat f,int depth=0,int aa=1){
        var t=new RenderTexture(Mathf.Max(1,w),Mathf.Max(1,h),depth,f,RenderTextureReadWrite.Linear){antiAliasing=aa,filterMode=FilterMode.Bilinear,wrapMode=TextureWrapMode.Clamp,useMipMap=false};t.Create();return t;}
    static void Free(ref RenderTexture t){if(t){t.Release();UnityEngine.Object.DestroyImmediate(t);}t=null;}
    void Resize(int w,int h){
        if(w==width&&h==height)return;width=w;height=h;n=0;
        Free(ref move);Free(ref still);Free(ref last);Free(ref sum);Free(ref merged);
        const RenderTextureFormat F=RenderTextureFormat.ARGBHalf;
        var wide=SystemInfo.SupportsRenderTextureFormat(RenderTextureFormat.ARGBFloat)?RenderTextureFormat.ARGBFloat:F;
        move=Target((int)(w*quality),(int)(h*quality),F,24,4);still=Target(w,h,F,24);last=Target(w,h,wide);sum=Target(w,h,wide);merged=Target(w,h,F);
        last.filterMode=sum.filterMode=FilterMode.Point;
        for(int i=0;i<5;i++){Free(ref glow[i]);Free(ref lift[i]);w=(w+1)/2;h=(h+1)/2;glow[i]=Target(w,h,F);lift[i]=Target(w,h,F);}
        if(!shadow){int s=low?1536:2048;shadow=new RenderTexture(s,s,24,RenderTextureFormat.Shadowmap){filterMode=FilterMode.Bilinear,wrapMode=TextureWrapMode.Clamp};shadow.Create();}
    }
    public static Matrix4x4 Look(Vector3 e,Vector3 t){
        Vector3 z=(e-t).normalized,x=Vector3.Cross(Vector3.up,z).normalized,y=Vector3.Cross(z,x);var m=Matrix4x4.identity;
        m.SetRow(0,new Vector4(x.x,x.y,x.z,-Vector3.Dot(x,e)));m.SetRow(1,new Vector4(y.x,y.y,y.z,-Vector3.Dot(y,e)));m.SetRow(2,new Vector4(z.x,z.y,z.z,-Vector3.Dot(z,e)));return m;}
    public Matrix4x4 Projection(float aspect)=>Matrix4x4.Perspective(fov,aspect,.05f,460);
    bool Shown(Item e)=>(e.layout==0||e.layout==layout+1)&&(string.IsNullOrEmpty(e.only)||e.only.IndexOf("ABCD"[design])>=0)&&!(above&&(e.group=="Pohon"||e.group=="Ranting"||e.group=="Daun"));
    // Denah 2 memindahkan tiap makam secara utuh dan menggeser pintu ke tengah, sama dengan arrange() di Web/model.js.
    Matrix4x4 Place(Item e){
        if(e.group=="Gate")return Matrix4x4.Translate(new Vector3(layout==1?-head.gate:0,0,0))*(gate?Turn(pivot,-Mathf.PI/2)*Matrix4x4.Translate(-pivot):Matrix4x4.identity);
        if(layout==0||string.IsNullOrEmpty(e.grave))return Matrix4x4.identity;
        var m=e.grave=="P"?head.move.P:head.move.M;return Turn(new Vector3(m[0]-m[3],0,m[1]+m[2]),-Mathf.PI/2);
    }
    public int Count(){int t=0;foreach(var e in items)if(Shown(e))t+=e.count;return t;}
    void Draw(bool depth){
        foreach(var e in items){
            if(depth&&!e.casts||!Shown(e))continue;
            int pass=depth?Depth:e.pass;
            if(e.copies!=null)foreach(var c in e.copies)cb.DrawMeshInstanced(e.mesh,0,e.material,pass,c,c.Length);
            else cb.DrawMesh(e.mesh,Place(e),e.material,0,pass);
        }
    }
    // Satu gambar dengan satu sumber cahaya berbayang.
    void Pass(RenderTexture to,Vector3 dir,Vector3 color,float ambient,bool dome,Vector2 jitter){
        const float half=6.2f;
        var sv=Look(dir*15,Vector3.zero);var sp=Matrix4x4.Ortho(-half,half,-half,half,1,29);
        cb.Clear();cb.SetRenderTarget(shadow);cb.ClearRenderTarget(true,false,Color.clear);cb.SetViewProjectionMatrices(sv,sp);Draw(true);
        var p=sp;if(SystemInfo.usesReversedZBuffer)p.SetRow(2,-p.GetRow(2));
        cb.SetGlobalMatrix("_ToShadow",Matrix4x4.Translate(Vector3.one*.5f)*Matrix4x4.Scale(Vector3.one*.5f)*p*sv);
        cb.SetGlobalTexture("_Shadow",shadow);cb.SetGlobalVector("_ShadowSize",new Vector4(1f/shadow.width,.012f,.0126f,dome?.6f:1.2f));
        cb.SetGlobalVector("_Eye",eye);cb.SetGlobalVector("_Spin",spin);cb.SetGlobalVector("_LightDir",dir);cb.SetGlobalVector("_LightColor",color);cb.SetGlobalVector("_Ground",sky.bottom*Amb);
        cb.SetGlobalFloat("_Ambient",ambient);cb.SetGlobalFloat("_Amb",Amb);cb.SetGlobalFloat("_Dome",dome?1:0);
        cb.SetGlobalVectorArray("_SH",sky.sh);cb.SetGlobalTexture("_SkyEnv",sky.map);cb.SetGlobalTexture("_Strip",strip);
        var proj=Projection((float)width/height);proj.m02+=2*jitter.x/width;proj.m12+=2*jitter.y/height;
        cb.SetRenderTarget(to);cb.ClearRenderTarget(true,true,Color.black);cb.SetViewProjectionMatrices(Look(eye,target),proj);
        cb.DrawMesh(cube,Matrix4x4.Translate(eye)*Matrix4x4.Scale(Vector3.one*200),source,0,Back);Draw(false);
        Graphics.ExecuteCommandBuffer(cb);
    }
    static float Halton(int i,int b){float f=1,r=0;while(i>0){f/=b;r+=f*(i%b);i/=b;}return r;}
    // Satu sampel: matahari sebagai cakram kecil, lalu satu arah kubah langit. Rata-rata keduanya dikali dua
    // sama dengan menjumlahkan dua lampu di versi web, tetapi cukup satu peta bayangan.
    void Sample(){
        int i=n-1;float a=Halton(i+1,2)*6.2832f,r=Mathf.Sqrt(Halton(i+1,3))*.012f;
        Vector3 side=new Vector3(-sunDir.z,0,sunDir.x).normalized,up=Vector3.Cross(sunDir,side);
        var jitter=new Vector2(Halton(i+1,2)-.5f,Halton(i+1,3)-.5f);
        Pass(still,(sunDir+side*(Mathf.Cos(a)*r)+up*(Mathf.Sin(a)*r)).normalized,sunColor*2,0,false,jitter);Blend(2*i+1);
        int j=(i*(low?11:31))%frames;float y=.05f+.95f*(j+.5f)/frames,b=j*2.3999632f,q=Mathf.Sqrt(1-y*y);var d=new Vector3(Mathf.Cos(b)*q,y,Mathf.Sin(b)*q);
        int gx=Mathf.FloorToInt((Mathf.Atan2(spin.x*d.z-spin.y*d.x,spin.x*d.x+spin.y*d.z)/6.2831853f+.5f)*32)&31,gy=Mathf.Min(15,Mathf.FloorToInt((Mathf.Asin(y)/Mathf.PI+.5f)*16));
        Pass(still,d,sky.grid[gy*32+gx]*(6.2832f*.95f*Amb*2),0,true,jitter);Blend(2*i+2);n++;
    }
    void Blend(int m){
        screen.SetTexture("_B",last);screen.SetFloat("_K",1f/m);Graphics.Blit(still,sum,screen,0);var t=last;last=sum;sum=t;}
    void Fast(){Pass(move,sunDir,sunColor,1,false,Vector2.zero);n=1;}
    void Compose(float k){
        screen.SetTexture("_B",last);screen.SetFloat("_K",n>1?k:0);Graphics.Blit(move,merged,screen,1);
        if(!bloom)return;
        Graphics.Blit(merged,glow[0],screen,2);for(int i=1;i<5;i++)Graphics.Blit(glow[i-1],glow[i],screen,3);
        var up=glow[4];for(int i=3;i>=0;i--){screen.SetTexture("_B",glow[i]);Graphics.Blit(up,lift[i],screen,4);up=lift[i];}
    }
    // Mengembalikan true bila gambar berubah.
    public bool Render(int w,int h,bool moved){
        Resize(w,h);float t=Time.realtimeSinceStartup*1000;
        if(moved||n==0){
            if(moved&&t-before<200){slow=slow*.8f+(t-before)*.2f;if(slow>42&&quality>.55f){quality-=.15f;slow=20;Free(ref move);move=Target((int)(w*quality),(int)(h*quality),RenderTextureFormat.ARGBHalf,24,4);}}
            before=settle=t;Fast();Compose(0);return true;
        }
        if(t-settle<140||n>frames)return false;
        Sample();if(n<30||n%6==0||n>frames)Compose(Mathf.SmoothStep(0,1,Mathf.InverseLerp(10,30,n)));return true;
    }
    public void Finish(int w,int h){Resize(w,h);if(n==0)Fast();while(n<=frames)Sample();Compose(1);}
    public void Show(RenderTexture to){
        if(!merged){Graphics.Blit(Texture2D.blackTexture,to);return;}
        screen.SetTexture("_B",lift[0]);screen.SetFloat("_K",bloom?.06f:0);Graphics.Blit(merged,to,screen,5);}
    public void Restart()=>n=0;
}
static class Fill {public static T[] Select1<T>(this T[] a,T v){for(int i=0;i<a.Length;i++)a[i]=v;return a;}}
