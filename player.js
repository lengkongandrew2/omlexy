import {plan} from './light.js'
// Versi Unity. Kamera, cahaya dan tanaman dihitung di Unity/Assets/Scripts dari Taman.bin dan tex yang sama.
export async function unity(el,S){
 const c=document.createElement('canvas'),p=document.createElement('canvas'),base=window.unityGarden,marks=document.querySelector('#labels')
 c.id='unity';c.tabIndex=-1;c.style.visibility='hidden';el.replaceChildren(c,p);p.hidden=true;c.oncontextmenu=e=>e.preventDefault()
 let game,z=1,ox=0,oy=0,points=[]
 function annotate(){
 marks.replaceChildren();if(!S.measure||S.mode!==1)return
 const W=el.clientWidth,H=el.clientHeight,taken=[]
 for(const [x,y,t] of points){const u=x*W,v=y*H;if(u<35||u>W-35||v<55||v>H-45||taken.some(([i,j])=>Math.abs(i-u)<90&&Math.abs(j-v)<32))continue
 const b=document.createElement('span');b.style.left=u+'px';b.style.top=v+'px';b.textContent=t;marks.append(b);taken.push([u,v])}
 }
 window.gardenLabels=t=>{points=JSON.parse(t);annotate()}
 try{
 const js=document.createElement('script');js.src=base+'.loader.js'
 await new Promise((ok,no)=>{js.onload=ok;js.onerror=()=>no(Error('Build Unity tidak ditemukan'));document.head.appendChild(js)})
 // Aset dimuat setelah mesin menyala, jadi tunggu tanda siap atau gagal dari Memorial.cs.
 const ready=new Promise((ok,no)=>{window.gardenReady=ok;window.gardenFailed=m=>no(Error(m))});ready.catch(()=>0)
 game=await window.createUnityInstance(c,{dataUrl:base+'.data.unityweb',frameworkUrl:base+'.framework.js.unityweb',codeUrl:base+'.wasm.unityweb',streamingAssetsUrl:'Player/StreamingAssets',companyName:'Omlexy',productName:'Taman Kenangan',productVersion:'1.0',devicePixelRatio:Math.min(1.65,devicePixelRatio),webglContextAttributes:{preserveDrawingBuffer:true,antialias:false,powerPreference:'high-performance'}})
 // Mode 1 supaya gambar pertama tetap dibuat walau pengunjung sudah pindah tampilan.
 game.SendMessage('Memorial','Configure',JSON.stringify({...S,mode:1}));await ready;c.style.visibility=''
 }catch(e){console.warn('Unity tidak dapat dibuka, memakai Three.js.',e);window.gardenLabels=null;await game?.Quit?.().catch(()=>0);throw e}
 function send(){game.SendMessage('Memorial','Configure',JSON.stringify(S))}
 function draw(){if(S.mode!==2||!el.clientWidth)return;const d=Math.min(1.65,devicePixelRatio);p.width=el.clientWidth*d;p.height=el.clientHeight*d;p.getContext('2d').setTransform(d,0,0,d,0,0);plan(p,el.clientWidth,el.clientHeight,S,z,ox,oy)}
 function update(){if(!el.clientWidth)return;p.hidden=S.mode!==2;c.hidden=!p.hidden;draw();send();annotate()}
 function scale(f){if(S.mode===2){z=Math.max(.6,Math.min(4,z*f));draw()}else game.SendMessage('Memorial','Zoom',f)}
 p.onwheel=e=>{e.preventDefault();scale(Math.exp(-e.deltaY*.001))}
 p.onpointerdown=e=>p.setPointerCapture(e.pointerId)
 p.onpointermove=e=>{if(p.hasPointerCapture(e.pointerId)){ox+=e.movementX;oy+=e.movementY;draw()}}
 new ResizeObserver(draw).observe(el)
 return el.view3d={gpu:true,unity:true,game,update,scale,camera(){z=1;ox=oy=0;game.SendMessage('Memorial','Preset',S.view);update()},
 snapshot(){if(S.mode===2){draw();return p.toDataURL()}game.SendMessage('Memorial','Finish');return c.toDataURL()}}
}
