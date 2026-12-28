using UnityEngine;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEditor.Build.Reporting;
using System.IO;
using System.Linq;
public static class BuildGarden {
    [MenuItem("Garden/Create and open scene")]
    public static void Prepare(){
        if(!Application.isBatchMode&&!EditorSceneManager.SaveCurrentModifiedScenesIfUserWantsTo())return;
        var scene=EditorSceneManager.NewScene(NewSceneSetup.EmptyScene,NewSceneMode.Single);
        var garden=new GameObject("Memorial");
        garden.AddComponent<Memorial>();
        EditorSceneManager.SaveScene(scene,"Assets/Garden.unity");
        EditorBuildSettings.scenes=new[]{new EditorBuildSettingsScene("Assets/Garden.unity",true)};
    }
    [MenuItem("Garden/Build WebGL")]
    public static void Build(){
        if(EditorUserBuildSettings.activeBuildTarget!=BuildTarget.WebGL)throw new System.Exception("Select WebGL in Build Settings first.");
        if(!Application.isBatchMode&&!EditorSceneManager.SaveCurrentModifiedScenesIfUserWantsTo())return;
        Prepare();
        PlayerSettings.colorSpace=ColorSpace.Linear;
        PlayerSettings.WebGL.compressionFormat=WebGLCompressionFormat.Disabled;
        PlayerSettings.WebGL.nameFilesAsHashes=false;
        PlayerSettings.productName="Taman Kenangan";
        var path=Path.GetFullPath(Path.Combine(Application.dataPath,"../../Web/Player"));
        var report=BuildPipeline.BuildPlayer(new BuildPlayerOptions{scenes=new[]{"Assets/Garden.unity"},target=BuildTarget.WebGL,locationPathName=path,options=BuildOptions.None});
        if(report.summary.result!=BuildResult.Succeeded)throw new System.Exception("Failed to build WebGL");
        string file=Directory.GetFiles(Path.Combine(path,"Build"),"*.loader.js").Single();
        string prefix=Path.GetFileName(file).Replace(".loader.js","");
        File.WriteAllText(Path.Combine(path,"../engine.js"),"window.unityGarden='Player/Build/"+prefix+"';");
    }
}
