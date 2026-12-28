import {plan} from './light.js'
export async function unity(el,S){
 const c=document.createElement('canvas'),p=document.createElement('canvas'),base=window.unityGarden
 el.replaceChildren(c,p);p.hidden=true
 const js=document.createElement('script');js.src=base+'.loader.js'
 await new Promise((ok,no)=>{js.onload=ok;js.onerror=no;document.head.appendChild(js)})
 const game=await window.createUnityInstance(c,{dataUrl:base+'.data',frameworkUrl:base+'.framework.js',codeUrl:base+'.wasm',streamingAssetsUrl:'Player/StreamingAssets',companyName:'Omlexy',productName:'Taman Kenangan',productVersion:'1.0',webglContextAttributes:{preserveDrawingBuffer:true}})
 let z=1
 function update(){if(!el.clientWidth)return;p.hidden=S.mode!==2;c.hidden=!p.hidden
 if(!p.hidden){p.width=el.clientWidth;p.height=el.clientHeight;plan(p,p.width,p.height,S,z,0,0)}
 game.SendMessage('Memorial','Configure',JSON.stringify(S))}
 new ResizeObserver(update).observe(el)
 return {gpu:true,unity:true,update,camera(){game.SendMessage('Memorial','Preset',S.view);z=1;update()},scale(f){if(S.mode===2){z=Math.max(.6,Math.min(3,z*f));update()}else game.SendMessage('Memorial','Zoom',f)},snapshot(){return (S.mode===2?p:c).toDataURL()}}
}
