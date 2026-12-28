import * as T from 'three'
import {OrbitControls} from './controls/OrbitControls.js'
import {RoundedBoxGeometry} from './geometries/RoundedBoxGeometry.js'
import {SimplexNoise} from './math/SimplexNoise.js'

import {EffectComposer} from './postprocessing/EffectComposer.js'
import {RenderPass} from './postprocessing/RenderPass.js'
import {ShaderPass} from './postprocessing/ShaderPass.js'
import {OutputPass} from './postprocessing/OutputPass.js'
import {UnrealBloomPass} from './postprocessing/UnrealBloomPass.js'
import {plan,software} from './light.js'
const V=T.Vector3,PI=Math.PI,C=T.Color
let seed=2731
const rand=()=>((seed=Math.imul(seed,1664525)+1013904223>>>0)/4294967296)
const noise=new SimplexNoise({random:rand}),N=(x,y)=>noise.noise(x,y)
function maps(type,rpt=1){
 const size=256,h=new Float32Array(size*size),data=[0,1,2].map(()=>new Uint8Array(size*size*4))
 for(let i=0;i<h.length;i++){
 let x=(i%size)/size,y=(i>>8)/size
 h[i]=type==='wood'?.53+.23*Math.sin(135*y+5*N(x*2,y*2))+.15*N(x*4,y*80)+rand()*.10:.44+.13*N(x*5,y*5)+.12*N(x*21,y*21)+.13*N(75*x,75*y)+.18*(rand()-.4)
 }
 for(let i=0;i<h.length;i++){
 let z=h[i],d=type==='grass'?2.5:type==='rock'?1.8:.78,normal=new V((h[(i-1)&65535]-h[(i+1)&65535])*d,(h[(i-256)&65535]-h[(i+256)&65535])*d,1).normalize(),v=145+105*z
 data[0].set([v,v,v,255],i*4);data[1].set([normal.x*126+128,normal.y*126+128,normal.z*126+128,255],i*4);data[2].set([172+78*z,128+123*z,255,255],i*4)
 }
 let [map,normalMap,roughnessMap]=data.map(a=>{let t=new T.DataTexture(a,size,size);t.wrapS=t.wrapT=T.RepeatWrapping;t.repeat.setScalar(rpt);t.generateMipmaps=true;t.minFilter=T.LinearMipMapLinearFilter;t.magFilter=T.LinearFilter;t.needsUpdate=true;return t})
 return {map,normalMap,roughnessMap,aoMap:roughnessMap}
}
export async function start(el,S,D,notify){
 const buffer=await (await fetch('./Garden.bytes')).arrayBuffer()
 const canvas=document.createElement('canvas'),flat=document.createElement('canvas'),paper=document.createElement('canvas')
 el.replaceChildren(canvas,flat,paper)
 const gl=canvas.getContext('webgl2',{antialias:true,preserveDrawingBuffer:true}),gpu=!!gl
 const scene=new T.Scene(),cam=new T.PerspectiveCamera(36,1,.05,180),ctl=new OrbitControls(cam,gpu?canvas:flat)
 ctl.maxPolarAngle=PI*.488;ctl.minDistance=1.45;ctl.maxDistance=38;ctl.enablePan=true;ctl.screenSpacePanning=false
 const plot=new T.Group(),env=new T.Group(),beds=new T.Group(),gate=new T.Group();scene.add(plot,env);plot.add(beds,gate)
 let R,fx,bloom,sky,dirty=true,view=0,last=-1,W,H,ratio,planz=1,ox=0,oy=0
 const hemi=new T.HemisphereLight(0xeaf6ff,0xb5ae8f,1.65),sun=new T.DirectionalLight(0xfff5df,2.32)
 scene.add(hemi,sun);sun.position.set(4,7,-2)
 const sunDir={value:sun.position.clone().normalize()}
 if(gpu){
 R=new T.WebGLRenderer({canvas,context:gl,antialias:true,preserveDrawingBuffer:true});R.toneMapping=T.ACESFilmicToneMapping;R.toneMappingExposure=1.04
 R.shadowMap.enabled=true;R.shadowMap.type=T.PCFSoftShadowMap;R.shadowMap.autoUpdate=false;sun.castShadow=true;sun.shadow.mapSize.set(2048,2048)
 Object.assign(sun.shadow.camera,{left:-4.6,right:4.6,top:4.6,bottom:-4.6,near:1,far:20});sun.shadow.camera.updateProjectionMatrix();sun.shadow.bias=-.00018;sun.shadow.normalBias=.009
 fx=new EffectComposer(R);fx.addPass(new RenderPass(scene,cam));bloom=new UnrealBloomPass(new T.Vector2(512,512),.14,.32,1.12);fx.addPass(bloom)
 fx.addPass(new ShaderPass({uniforms:{tDiffuse:{value:null}},vertexShader:'varying vec2 v;void main(){v=uv;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',fragmentShader:'uniform sampler2D tDiffuse;varying vec2 v;void main(){vec3 c=texture2D(tDiffuse,v).rgb;gl_FragColor=vec4(max(vec3(0.),mix(vec3(dot(c,vec3(.2126,.7152,.0722))),c,1.055)),1.);}' }));fx.addPass(new OutputPass())
 const c=document.createElement('canvas');c.width=512;c.height=256;let g=c.getContext('2d'),grad=g.createLinearGradient(0,0,0,256)
 ;['#579cda','#99c9ed','#edf6ff','#778f55','#526541'].forEach((a,i)=>grad.addColorStop([0,.32,.5,.54,1][i],a));g.fillStyle=grad;g.fillRect(0,0,512,256)
 sky=new T.CanvasTexture(c);sky.colorSpace=T.SRGBColorSpace;sky.mapping=T.EquirectangularReflectionMapping;scene.environment=sky;scene.environmentIntensity=.45
 }
 const cached={},M=(color,roughness=.8,metalness=0,type='stone',rpt=1)=>new T.MeshStandardMaterial({color,roughness,metalness,...(gpu?(cached[type+rpt]??=maps(type,rpt)):{})})
 function mesh(g,m,p=plot,x=0,y=0,z=0){let o=new T.Mesh(g,m);o.position.set(x,y,z);o.castShadow=o.receiveShadow=true;p.add(o);return o}
 const groups={},layers={},raw=new DataView(buffer),decoder=new TextDecoder()
 let pos=4
 const str=()=>{let t=decoder.decode(new Uint8Array(buffer,pos,16)).split('\0')[0];pos+=16;return t}
 const val=()=>{pos+=4;return raw.getFloat32(pos-4,true)}
 const count=()=>{pos+=4;return raw.getUint32(pos-4,true)}
 gate.position.set(1.74,0,2.4)
 while(pos<buffer.byteLength){
 const key=str(),id=str(),color=new C(val(),val(),val()),rough=val(),metal=val(),nv=count(),ni=count()
 const xyz=new Float32Array(buffer,pos,nv*3);pos+=nv*12;const faces=new Uint32Array(buffer,pos,ni);pos+=ni*4
 if(!gpu&&id==="Lawn"&&key==="Meadow"){let turf=new T.PlaneGeometry(105,105,80,80);turf.rotateX(-PI/2);mesh(turf,M(0x759546),plot,0,-.015,0);continue}
 let g=new T.BufferGeometry();g.setAttribute('position',new T.BufferAttribute(xyz,3));g.setIndex(new T.BufferAttribute(faces,1))
 const leaf=['Plants','Border'].includes(key)||id==='Fern'||id==='Leaf'
 let mat=M(color,rough,metal,id==='Lawn'?'grass':id==='Wood'?'wood':id==='Soil'||key==='Ridges'?'rock':'stone',id==='Lawn'?1:2)
 mat.side=T.DoubleSide
 if(gpu){
 if(!leaf&&key!=='Ridges')g=g.toNonIndexed()
 g.computeVertexNormals()
 let uv=new Float32Array(g.attributes.position.count*2)
 for(let j=0;j<uv.length/2;j++){
 let a=g.attributes.position,n=g.attributes.normal
 uv[j*2]=Math.abs(n.getX(j))>.6?a.getZ(j):a.getX(j);uv[j*2+1]=Math.abs(n.getY(j))>.6?a.getZ(j):a.getY(j)
 }
 g.setAttribute('uv',new T.BufferAttribute(uv,2))
 if(leaf)mat.onBeforeCompile=shader=>{shader.uniforms.sunDir=sunDir;shader.fragmentShader='uniform vec3 sunDir;\n'+shader.fragmentShader.replace('#include <opaque_fragment>',`
 vec3 L=normalize(mat3(viewMatrix)*sunDir);
 float rim=pow(1.-abs(dot(normal,normalize(vViewPosition))),3.);
 outgoingLight+=diffuseColor.rgb*(.25*rim+.38*max(dot(-normal,L),0.));
 #include <opaque_fragment>`)}
 if(key==='Ridges')mat.onBeforeCompile=mist
 }
 let parent=key==='Gate'?gate:key==='Ridges'?env:plot
 let o=mesh(g,mat,parent);o.userData.group=key;o.userData.foliage=leaf
 if(key==='Gate')o.position.copy(gate.position).negate()
 if(key==='Meadow'||key==='Ridges')o.castShadow=false
 ;(layers[key]??=[]).push(o)
 }
 function rebuild(){for(const k of 'ABC')for(let o of layers[k])o.visible=k==='ABC'[S.i]}
 function add(id,x,y,z,h,p=plot){(groups.p??={id,p,list:[]}).list.push([x,y,z,h,rand()*6.28])}
 if(gpu){
 for(let i=0;i<38000;i++){let x=rand()*12-6,z=rand()*12-6,inside=Math.abs(x)<2&&Math.abs(z)<2.5
 if(inside&&(x>.8||x>-1.62&&(Math.abs(z+1.35)<.51||Math.abs(z-.08)<.51||z>.82)))continue
 add(8,x,inside?0:-.015,z,.022+rand()*.042,plot)}
 }
 for(let {id,p,list} of Object.values(groups)){
 let g=new T.BufferGeometry(),m=new T.MeshStandardMaterial({side:T.DoubleSide,roughness:.81,vertexColors:true}),v=[],ix=[],colors=[]
 
 if(id===7){for(let j=0;j<6;j++){let a=j*PI/3;for(let [u,w,h] of [[0,0,0],[.075,-.05,.015],[.132,-.026,.053],[.132,.026,.053],[.075,.05,.015]])v.push(u*Math.cos(a)-w*Math.sin(a),1+h,u*Math.sin(a)+w*Math.cos(a));let n=5*j;ix.push(n,n+1,n+2,n,n+2,n+3,n,n+3,n+4)}
 v.push(-.008,0,0,.008,0,0,0,1,0);ix.push(30,31,32)}
 if(id===8){v=[-.06,0,0,.06,0,0,0,1,.22];ix=[0,1,2]}
 for(let j=0;j<v.length;j+=3){let h=v[j+1],flower=id===7?j<90:id===4?h>.72:id===6&&h>.67
 let c=new C(flower?0xfffdf3:id===8?0x98b85d:[0x578535,0x749642,0x719b40,0x467336,0x568835,0x739645,0x56762f,0x638138][id]).multiplyScalar(flower?1.3:.4+.74*h)
 colors.push(...c.toArray())}
 g.setAttribute('position',new T.Float32BufferAttribute(v,3));g.setIndex(ix);g.setAttribute('color',new T.Float32BufferAttribute(colors,3));g.computeVertexNormals()
 m.onBeforeCompile=shader=>{shader.uniforms.sunDir=sunDir;shader.fragmentShader='uniform vec3 sunDir;\n'+shader.fragmentShader.replace('#include <opaque_fragment>',`
 vec3 L=normalize(mat3(viewMatrix)*sunDir);
 float rim=pow(1.-abs(dot(normal,normalize(vViewPosition))),3.);
 outgoingLight+=diffuseColor.rgb*(.25*rim+.38*max(dot(-normal,L),0.));
 #include <opaque_fragment>`)}
 let o=new T.InstancedMesh(g,m,list.length),a=new T.Object3D()
 list.forEach(([x,y,z,h,r],j)=>{a.position.set(x,y,z);a.rotation.y=r;a.scale.set(h*(id<4?1.3:1),h,h*(id<4?1.3:1));a.updateMatrix();o.setMatrixAt(j,a.matrix);o.setColorAt(j,new C().setScalar(.8+rand()*.29))})
 o.castShadow=id!==8;o.receiveShadow=true;o.userData.id=id;p.add(o)
 }
 function mist(s){
 s.fragmentShader=s.fragmentShader.replace('#include <opaque_fragment>',`
 float rayLength=length(vViewPosition);
 vec3 ray=normalize(-vViewPosition)*mat3(viewMatrix);
 float mist=0.;
 for(int j=0;j<8;j++){
 vec3 p=cameraPosition+ray*(float(j)+.5)*rayLength/8.;
 mist+=exp(-max(p.y,0.)*.19)*(.77+.23*sin(p.x*.37)*sin(p.z*.25));}
 outgoingLight=mix(outgoingLight,vec3(.69,.82,.92),1.-exp(-mist*rayLength*.002));
 #include <opaque_fragment>`)}
 if(gpu){
 let c=document.createElement('canvas');c.width=c.height=128;let g=c.getContext('2d'),grad=g.createRadialGradient(64,64,0,64,64,64);grad.addColorStop(0,'#0009');grad.addColorStop(.68,'#0005');grad.addColorStop(1,'#0000');g.fillStyle=grad;g.fillRect(0,0,128,128)
 let shadow=new T.MeshBasicMaterial({map:new T.CanvasTexture(c),transparent:true,depthWrite:false})
 for(let z of [-1.35,.08]){let o=mesh(new T.PlaneGeometry(3.4,1.56),shadow,plot,-.39,.002,z);o.rotation.x=-PI/2;o.castShadow=false}
 }
 const drawCPU=gpu?null:software(flat,scene,cam,S)
 let marks=document.querySelector('#labels')
 function annotate(){
 marks.replaceChildren();if(!S.measure||S.mode!==1)return
 let a=view>=3?[[ -1.39,D[S.i][1]/100+.36,view===3?.08:-1.35,D[S.i].slice(0,3).join(' × ')+' cm']]:[[0,.15,2.56,'4 m'],[2.1,.16,0,'5 m'],[-.39,.36,-1.35,'2,40 × 1 m'],[1.29,.25,1.42,'90 cm'],[-1.92,.8,.8,'72 cm']]
 let taken=[]
 for(let [x,y,z,t] of a){let p=new V(x,y,z).project(cam),u=(p.x+1)*W/2,v=(1-p.y)*H/2;if(u<35||u>W-35||v<55||v>H-45||p.z>1||taken.some(([i,j])=>Math.abs(i-u)<90&&Math.abs(j-v)<32))continue
 let b=document.createElement('span');b.style.left=u+'px';b.style.top=v+'px';b.textContent=t;marks.append(b);taken.push([u,v])}
 }
 function camera(){
 view=S.view;planz=1;ox=oy=0;let f=Math.max(1,(view>=3?.95:1.29)/ratio),[x,y,z,u,v,w]=[[7.35,3.20,5.42,0,.27,0],[0,10.6,.001,0,0,0],[0,2.55,9,0,.23,0],[.37,.77,.11,-1.41,.58,.08],[.37,.77,-1.32,-1.41,.58,-1.35]][view]
 ctl.target.set(u,v,w);cam.position.set(x,y,z).sub(ctl.target).multiplyScalar(f).add(ctl.target);ctl.update();dirty=true
 }
 function resize(){if(!el.clientWidth)return
 W=el.clientWidth;H=el.clientHeight;ratio=W/H;cam.aspect=ratio;cam.updateProjectionMatrix()
 let d=Math.min(1.65,devicePixelRatio);if(gpu){R.setPixelRatio(d);R.setSize(W,H,false);fx.setPixelRatio(d);fx.setSize(W,H)}
 for(let c of [flat,paper]){c.width=W*d;c.height=H*d;c.getContext('2d').setTransform(d,0,0,d,0,0)}
 dirty=true
 }
 function update(){
 if(!W||el.clientWidth!==W||el.clientHeight!==H)resize();if(S.view!==view)camera()
 if(last!==S.i){last=S.i;rebuild()}
 canvas.hidden=!gpu||S.mode!==1;flat.hidden=gpu||S.mode!==1;paper.hidden=S.mode!==2;env.visible=S.env
 scene.background=gpu?sky:new C(0xdfebe5);scene.fog=new T.Fog(0xc5ded8,9,75)
 gate.rotation.y=S.gate?-PI/2:0;sun.position.set(4,S.evening?2.7:7,-2);sunDir.value.copy(sun.position).normalize();sun.color.set(S.evening?0xffcf98:0xfff6e7);hemi.intensity=S.evening?.94:1.65
 if(gpu){R.shadowMap.needsUpdate=true;bloom.enabled=S.bloom;scene.environmentIntensity=S.evening?.26:.45}
 dirty=true
 }
 function draw(t){
 if(!S.mode)return
 if(S.mode===2){plan(paper,W,H,S,planz,ox,oy);return}
 cam.updateMatrixWorld()
 if(gpu){fx.render()}else drawCPU(W,H)
 annotate()
 }
 let ms=0
 function loop(t){if(!el.hidden&&!document.hidden&&(dirty)){draw(t);ms=t;dirty=false}requestAnimationFrame(loop)}
 ctl.addEventListener('change',()=>dirty=true)
 function scale(f){if(S.mode===2){planz=Math.max(.6,Math.min(4,planz*f));dirty=true}else{cam.position.sub(ctl.target).multiplyScalar(1/f).add(ctl.target);ctl.update();dirty=true}}
 paper.onwheel=e=>{e.preventDefault();scale(Math.exp(-e.deltaY*.001))}
 paper.onpointerdown=e=>paper.setPointerCapture(e.pointerId)
 paper.onpointermove=e=>{if(paper.hasPointerCapture(e.pointerId)){ox+=e.movementX;oy+=e.movementY;dirty=true}}
 new ResizeObserver(resize).observe(el);resize();camera();update();loop(performance.now())
 return {camera,update,scale,gpu,snapshot(){draw(performance.now());return (S.mode===2?paper:gpu?canvas:flat).toDataURL()}}
}
