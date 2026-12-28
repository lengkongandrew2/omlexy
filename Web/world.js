import * as T from 'three'
import {OrbitControls} from './controls/OrbitControls.js'
import {plan} from './light.js'
const V=T.Vector3
// Mata dan titik pandang tiap tampilan: Perspektif, Atas, Depan, Papa, Mama.
const VIEWS=[[6.6,2.1,4.9,0,1.32,0,40],[0,10.6,.001,0,0,0,36],[0,2.3,8.7,0,1.1,0,40],[.37,.77,.11,-1.41,.58,.08,36],[.37,.77,-1.32,-1.41,.58,-1.35,36]]
// Denah 2: makam berjajar di belakang, pintu di tengah depan.
const CENTRE=[[0,2.05,7.4,0,.98,0,40],VIEWS[1],[0,2.3,8.7,0,1.1,0,40],[-1.14,.77,.03,-1.14,.58,-1.75,36],[1.14,.77,.03,1.14,.58,-1.75,36]]
// Perspektif untuk layar tegak: lebih tinggi dan lebih dekat.
const TALL=[[6.1,2.05,5.3,0,1.2,.1,40],[0,1.95,6.3,0,1.15,0,40]]
export async function start(el,S,D,notify){
 const canvas=document.createElement('canvas'),flat=document.createElement('canvas'),paper=document.createElement('canvas')
 el.replaceChildren(canvas,flat,paper);flat.hidden=paper.hidden=true
 const gl=canvas.getContext('webgl2',{antialias:false,preserveDrawingBuffer:true,powerPreference:'high-performance'}),gpu=!!gl
 const scene=new T.Scene(),cam=new T.PerspectiveCamera(36,1,.05,460),ctl=new OrbitControls(cam,gpu?canvas:flat)
 ctl.maxPolarAngle=Math.PI*.488;ctl.minDistance=1.45;ctl.maxDistance=38;ctl.enablePan=true;ctl.screenSpacePanning=false;ctl.enableDamping=gpu;ctl.dampingFactor=.12;ctl.autoRotateSpeed=1.1
 const art=gpu?await (await import('./garden.js')).garden(canvas,gl,scene,cam,S):await (await import('./basic.js')).basic(flat,scene,cam,S)
 let dirty=true,busy=false,view=-1,layout=S.denah,W,H,ratio,planz=1,ox=0,oy=0
 const marks=document.querySelector('#labels')
 function annotate(){
 marks.replaceChildren();if(!S.measure||S.mode!==1)return
 let a=view>=3?[[...(S.denah?[view===3?-1.14:1.14,D[S.i][1]/100+.36-(S.i===3?.2:0),-1.73]:[-1.39,D[S.i][1]/100+.36-(S.i===3?.2:0),view===3?.08:-1.35]),D[S.i].slice(0,3).join(' × ')+' cm']]:S.denah?[[0,.15,2.56,'4 m'],[2.1,.16,0,'5 m'],[1.14,.36,-.6,S.i===3?'Nisan 100 × 80 cm':'2,40 × 1 m'],[0,.25,1.42,'90 cm'],[-1.92,.8,.8,'72 cm']]:[[0,.15,2.56,'4 m'],[2.1,.16,0,'5 m'],[-.39,.36,-1.35,S.i===3?'Nisan 100 × 80 cm':'2,40 × 1 m'],[1.29,.25,1.42,'90 cm'],[-1.92,.8,.8,'72 cm']]
 let taken=[]
 for(let [x,y,z,t] of a){let p=new V(x,y,z).project(cam),u=(p.x+1)*W/2,v=(1-p.y)*H/2;if(u<35||u>W-35||v<55||v>H-45||p.z>1||taken.some(([i,j])=>Math.abs(i-u)<90&&Math.abs(j-v)<32))continue
 let b=document.createElement('span');b.style.left=u+'px';b.style.top=v+'px';b.textContent=t;marks.append(b);taken.push([u,v])}
 }
 function camera(){
 view=S.view;layout=S.denah;planz=1;ox=oy=0;let tall=ratio<.8&&!view,f=Math.max(1,(view>=3?.95:tall?1.06:1.29)/ratio),[x,y,z,u,v,w,fov]=tall?TALL[layout]:(layout?CENTRE:VIEWS)[view]
 cam.fov=fov;cam.updateProjectionMatrix()
 ctl.target.set(u,v,w);cam.position.set(x,y,z).sub(ctl.target).multiplyScalar(f).add(ctl.target)
 let damp=ctl.enableDamping;ctl.enableDamping=false;ctl.update();ctl.enableDamping=damp;dirty=true
 }
 function resize(){if(!el.clientWidth)return
 W=el.clientWidth;H=el.clientHeight;ratio=W/H;cam.aspect=ratio;cam.updateProjectionMatrix()
 let d=Math.min(1.65,devicePixelRatio);art.resize(W,H,d);paper.width=W*d;paper.height=H*d;paper.getContext('2d').setTransform(d,0,0,d,0,0);dirty=true
 }
 function update(){
 if(!W||el.clientWidth!==W||el.clientHeight!==H)resize();if(S.view!==view||S.denah!==layout)camera();ctl.autoRotate=S.spin
 canvas.hidden=!gpu||S.mode!==1;flat.hidden=gpu||S.mode!==1;paper.hidden=S.mode!==2;art.update();dirty=true
 }
 function loop(){
 requestAnimationFrame(loop)
 if(el.hidden||document.hidden||!S.mode||!W)return
 if(S.mode===2){if(dirty)plan(paper,W,H,S,planz,ox,oy);dirty=false;return}
 if(gpu||S.spin)ctl.update()
 // Selama bergerak: satu frame cepat. Setelah diam: gambar dihaluskan bertahap lalu berhenti.
 if(dirty||busy||art.changed){let moved=dirty;dirty=false;cam.updateMatrixWorld();busy=art.render(W,H,moved);if(moved)annotate()}
 }
 ctl.addEventListener('change',()=>dirty=true)
 function scale(f){if(S.mode===2){planz=Math.max(.6,Math.min(4,planz*f));dirty=true}else{cam.position.sub(ctl.target).multiplyScalar(1/f).add(ctl.target);ctl.update();dirty=true}}
 paper.onwheel=e=>{e.preventDefault();scale(Math.exp(-e.deltaY*.001))}
 paper.onpointerdown=e=>paper.setPointerCapture(e.pointerId)
 paper.onpointermove=e=>{if(paper.hasPointerCapture(e.pointerId)){ox+=e.movementX;oy+=e.movementY;dirty=true}}
 new ResizeObserver(resize).observe(el);resize();camera();update();loop()
 return el.view3d={camera,update,scale,gpu,cam,ctl,get stats(){return art.stats},snapshot(){
 if(S.mode===2){plan(paper,W,H,S,planz,ox,oy);return paper.toDataURL()}
 cam.updateMatrixWorld();art.finish(W,H);return (gpu?canvas:flat).toDataURL()}}
}
