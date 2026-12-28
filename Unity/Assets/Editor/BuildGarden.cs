using System;
using System.Collections;
using System.IO;
using System.Linq;
using UnityEditor;
using UnityEditor.Build;
using UnityEditor.Build.Reporting;
using UnityEditor.SceneManagement;
using UnityEngine;
public static class BuildGarden {
    const string Scene="Assets/Garden.unity",Base="Assets/Resources/Taman.mat";
    [MenuItem("Garden/Create and open scene")]
    public static void Prepare(){
        if(!Application.isBatchMode&&!EditorSceneManager.SaveCurrentModifiedScenesIfUserWantsTo())return;
        PlayerSettings.colorSpace=ColorSpace.Linear;PlayerSettings.productName="Taman Kenangan";PlayerSettings.companyName="Omlexy";
        // Bahan dasar menyimpan varian instancing supaya tidak dibuang saat build.
        if(!AssetDatabase.LoadAssetAtPath<Material>(Base))AssetDatabase.CreateAsset(new Material(Shader.Find("Memorial/Taman")){enableInstancing=true},Base);
        var scene=EditorSceneManager.NewScene(NewSceneSetup.EmptyScene,NewSceneMode.Single);
        new GameObject("Memorial").AddComponent<Memorial>();
        EditorSceneManager.SaveScene(scene,Scene);
        EditorBuildSettings.scenes=new[]{new EditorBuildSettingsScene(Scene,true)};AssetDatabase.SaveAssets();
    }
    // Hasil build tidak mengubah versi publik. Buka situs dengan ?unity untuk mencobanya.
    [MenuItem("Garden/Build WebGL")]
    public static void Build(){
        if(EditorUserBuildSettings.activeBuildTarget!=BuildTarget.WebGL)throw new Exception("Pilih WebGL di Build Profiles dahulu.");
        Prepare();
        PlayerSettings.WebGL.compressionFormat=WebGLCompressionFormat.Gzip;PlayerSettings.WebGL.decompressionFallback=true;
        PlayerSettings.WebGL.nameFilesAsHashes=false;PlayerSettings.WebGL.dataCaching=true;PlayerSettings.WebGL.exceptionSupport=WebGLExceptionSupport.ExplicitlyThrownExceptionsOnly;
        PlayerSettings.SetManagedStrippingLevel(NamedBuildTarget.WebGL,ManagedStrippingLevel.High);PlayerSettings.stripEngineCode=true;PlayerSettings.runInBackground=false;
        var path=Path.GetFullPath(Path.Combine(Application.dataPath,"../../Web/Player"));
        var report=BuildPipeline.BuildPlayer(new BuildPlayerOptions{scenes=new[]{Scene},target=BuildTarget.WebGL,locationPathName=path,options=BuildOptions.None});
        if(report.summary.result!=BuildResult.Succeeded)throw new Exception("Build WebGL gagal");
        Debug.Log("GARDEN build "+string.Join(", ",Directory.GetFiles(Path.Combine(path,"Build")).Select(f=>Path.GetFileName(f)+" "+new FileInfo(f).Length)));
    }
    // Gambar uji tanpa Play: -executeMethod BuildGarden.Capture -out <folder>
    public static void Capture(){
        Prepare();var args=Environment.GetCommandLineArgs();var folder=args[Array.IndexOf(args,"-out")+1];
        var g=new Taman(Memorial.Fetch,false);Run(g.Load());Debug.Log("GARDEN segitiga "+g.triangles);
        void Shot(string name,int w,int h,int design,bool mountain,bool evening,bool gate,params float[] v){
            g.design=design;g.gate=gate;Run(g.Mood(mountain,evening));g.eye=new Vector3(v[0],v[1],v[2]);g.target=new Vector3(v[3],v[4],v[5]);g.fov=v[6];
            foreach(bool full in new[]{false,true}){
                g.Restart();if(full)g.Finish(w,h);else g.Render(w,h,true);
                var rt=new RenderTexture(w,h,0,RenderTextureFormat.ARGB32,RenderTextureReadWrite.sRGB);g.Show(rt);RenderTexture.active=rt;
                var t=new Texture2D(w,h,TextureFormat.RGB24,false);t.ReadPixels(new Rect(0,0,w,h),0,0);RenderTexture.active=null;
                File.WriteAllBytes(Path.Combine(folder,name+(full?"":"_cepat")+".jpg"),t.EncodeToJPG(92));
            }
        }
        Shot("A",1440,820,0,true,false,false,6.55f,2.5f,4.85f,0,1.2f,0,40);
        Shot("B_sore",1440,820,1,true,true,true,6.55f,2.5f,4.85f,0,1.2f,0,40);
        Shot("C_taman",1440,820,2,false,false,false,0,2.3f,8.7f,0,1.1f,0,40);
        Shot("A_papa",1200,820,0,true,false,false,.37f,.77f,.11f,-1.41f,.58f,.08f,36);
        Shot("B_mama",1200,820,1,true,false,false,.37f,.77f,-1.32f,-1.41f,.58f,-1.35f,36);
        Debug.Log("GARDEN selesai");
    }
    static void Run(IEnumerator e){while(e.MoveNext())if(e.Current is IEnumerator inner)Run(inner);}
}
