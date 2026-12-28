import * as T from 'three'
import {EffectComposer} from './postprocessing/EffectComposer.js'
import {ShaderPass} from './postprocessing/ShaderPass.js'
import {UnrealBloomPass} from './postprocessing/UnrealBloomPass.js'
import {FullScreenQuad} from './postprocessing/Pass.js'
import {model,unzip,retry,shown,arrange} from './model.js'
// Nilai di sini harus sama dengan Blender/shared.py supaya model dan panorama menyatu.
const SUN={day:[4,7,-2],evening:[4,1.75,-2]},POWER={day:4.0,evening:3.3},TINT={day:[1,.955,.87],evening:[1,.66,.36]}
const AMB=.82,TURN=72*Math.PI/180,LAT0=-5,LAT1=40,STRIP=1.8,GROUND=13
const TILE={Granite:.45,Basalt:.45,Ivory:.6,Concrete:1.1,Paver:.62,Soil:.55,Wood:.8,Lawn:1.15,Gravel:.4,Bark:.6}
const FILE={Granite:'granite',Basalt:'basalt',Ivory:'ivory',Concrete:'concrete',Paver:'paver',Soil:'soil',Wood:'wood',Lawn:'turf',Gravel:'gravel',Bark:'bark'}
const PLAIN={White:[.90,.89,.84,.5,0],Gold:[.95,.66,.27,.34,.55],Iron:[.016,.019,.019,.38,.35]}
const quad='varying vec2 v;void main(){v=uv;gl_Position=vec4(position.xy,0.,1.);}'
export async function garden(canvas,gl,scene,cam,S){
 const phone=/Android|iPhone|iPad|Mobile/i.test(navigator.userAgent)||/Macintosh/.test(navigator.userAgent)&&navigator.maxTouchPoints>1,low=phone||gl.getParameter(gl.MAX_TEXTURE_SIZE)<8192
 const FRAMES=low?40:64
 const R=new T.WebGLRenderer({canvas,context:gl,preserveDrawingBuffer:true});R.setPixelRatio(1);R.toneMapping=T.NoToneMapping;R.autoClear=true
 R.shadowMap.enabled=true;R.shadowMap.type=T.PCFShadowMap;R.shadowMap.autoUpdate=false
 const aniso=Math.min(low?4:8,R.capabilities.getMaxAnisotropy()),loader=new T.TextureLoader()
 const tex=(name,srgb,wrap=T.RepeatWrapping)=>retry(()=>loader.loadAsync('./tex/'+name+'.jpg')).then(t=>{if(low&&t.image.width>512){const c=document.createElement('canvas');c.width=c.height=512;const g=c.getContext('2d',{alpha:false});g.imageSmoothingQuality='high';g.drawImage(t.image,0,0,512,512);t.image=c;t.needsUpdate=true}t.wrapS=t.wrapT=wrap;t.anisotropy=aniso;if(srgb)t.colorSpace=T.SRGBColorSpace;return t})
 const U={ambient:{value:1},ground:{value:new T.Color()},strip:{value:null},skyEnv:{value:null},aoMap2:{value:null},spin:{value:new T.Vector2(1,0)}}
 // ------------------------------------------------------------ cahaya
 const sun=new T.DirectionalLight(),dome=new T.DirectionalLight()
 for(const [l,size,half] of [[sun,2048,6.2],[dome,1024,5.8]]){
 l.castShadow=true;l.shadow.mapSize.set(size,size);Object.assign(l.shadow.camera,{left:-half,right:half,top:half,bottom:-half,near:1,far:29});l.shadow.camera.updateProjectionMatrix();l.shadow.autoUpdate=false
 scene.add(l,l.target)}
 sun.shadow.bias=-.00045;sun.shadow.normalBias=.010;sun.shadow.radius=1.6;dome.shadow.bias=-.0006;dome.shadow.normalBias=.012;dome.shadow.radius=1
 const aim=(l,d)=>{l.position.copy(d).multiplyScalar(15);l.updateMatrixWorld()}
 // ------------------------------------------------------------ material
 const DIRECT=T.ShaderChunk.lights_fragment_begin.replace(/(getDirectionalLightInfo[\s\S]*?)RE_Direct\( ([^;]*);/,(m,a,b)=>a+`
 #if UNROLLED_LOOP_INDEX == 1
 { vec3 keep=reflectedLight.directSpecular; RE_Direct( ${b}; reflectedLight.directSpecular=keep; }
 #else
 RE_Direct( ${b};
 #endif
 #ifdef THIN
 reflectedLight.directDiffuse+=directLight.color*THIN*BRDF_Lambert(material.diffuseColor*THINCOLOR)*max(dot(-geometryNormal,directLight.direction),0.);
 #endif`)
 if(DIRECT===T.ShaderChunk.lights_fragment_begin)throw Error('Pola shader cahaya berubah')
 const PARS='uniform float ambient;uniform vec3 ground;uniform sampler2D aoMap2;varying vec3 vWP,vWN;varying vec4 vTint;float occ;\nvec3 shade(vec4 t){return t.rgb*t.rgb*1.21;}\n'
 // Oklusi: titik model + peta tanah. Saat diam, cahaya langit dihitung dari bayangan kubah.
 const AMBIENT=`#include <lights_fragment_maps>
 #ifdef USE_ENVMAP
 iblIrradiance*=ambient*occ;
 iblIrradiance+=(1.-ambient)*(.35+.65*occ)*ground*PI*(.5-.5*vWNN.y);
 radiance*=mix(1.,occ,.85);
 #endif`
 function patch(m,{head='',vertex='',color='',rough='',normal='',end='',defines={},flat=false}){
 Object.assign(m.defines??={},defines)
 m.onBeforeCompile=s=>{Object.assign(s.uniforms,U,m.userData.uniforms)
 s.vertexShader='attribute vec4 tint;varying vec3 vWP,vWN;varying vec4 vTint;\n'+(m.userData.vhead||'')+'\n'+s.vertexShader.replace('#include <project_vertex>',`#include <project_vertex>
 mat4 M=modelMatrix;
 #ifdef USE_INSTANCING
 M=modelMatrix*instanceMatrix;
 #endif
 vWP=(M*vec4(transformed,1.)).xyz;vWN=normalize(mat3(M)*objectNormal);vTint=tint;${vertex}`)
 let f=s.fragmentShader.replace('#include <lights_fragment_begin>',DIRECT).replace('#include <lights_fragment_maps>',AMBIENT).replace('#include <aomap_fragment>','')
 .replace('#include <map_fragment>',`occ=vTint.a;vec3 vWNN=normalize(vWN);${color}`).replace('#include <roughnessmap_fragment>',`float roughnessFactor=roughness;${rough}`)
 .replace('#include <normal_fragment_maps>',normal).replace('#include <opaque_fragment>',end+'\n#include <opaque_fragment>')
 if(flat)f=f.replace('#include <normal_fragment_begin>',T.ShaderChunk.normal_fragment_begin.replace('gl_FrontFacing ? 1.0 : - 1.0','1.0'))
 s.fragmentShader=PARS+head+'\n'+f}
 m.customProgramCacheKey=()=>[head,vertex,color,rough,normal,end,flat].join('|');return m}
 const SKYFN=`
 uniform vec2 spin;
 // Langit diputar terhadap taman pada denah 2.
 vec3 toSky(vec3 d){return vec3(spin.x*d.x+spin.y*d.z,d.y,spin.x*d.z-spin.y*d.x);}
 vec2 skyUV(vec3 d){return vec2(atan(d.x,-d.z)/6.2831853+.5,(degrees(asin(clamp(d.y,-1.,1.)))-(${LAT0.toFixed(1)}))/${(LAT1-LAT0).toFixed(1)});}\n`
 const mats={},jobs=[]
 function stone(name){
 if(mats[name])return mats[name]
 const m=mats[name]=new T.MeshStandardMaterial({roughness:1}),u=m.userData.uniforms={tC:{value:null},tN:{value:null},tile:{value:1/TILE[name]}}
 jobs.push(tex(FILE[name]+'_c',true).then(t=>u.tC.value=t),tex(FILE[name]+'_n').then(t=>u.tN.value=t))
 const lawn=name==='Lawn',floor=lawn||name==='Gravel',bump={Granite:.5,Basalt:.25,Ivory:.6,Concrete:.9,Paver:1.,Soil:1.5,Wood:.8,Lawn:1.,Gravel:1.2,Bark:1.3}[name]
 return patch(m,{head:`uniform sampler2D tC,tN${lawn?',strip,skyEnv':''};uniform float tile;${lawn?SKYFN:''}
 vec2 puv;vec3 pT,pB,pn;
 float hash(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453);}
 float vnoise(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(hash(i),hash(i+vec2(1,0)),f.x),mix(hash(i+vec2(0,1)),hash(i+1.),f.x),f.y);}`,
 // Proyeksi sumbu dominan dengan gradien eksplisit: skala tekstur nyata, tanpa regangan atau garis sambungan.
 color:`{vec3 a=abs(vWNN),q=vWP*tile,dx=dFdx(q),dy=dFdy(q);vec2 gx,gy;
 if(a.y>=a.x&&a.y>=a.z){puv=q.xz;gx=dx.xz;gy=dy.xz;pT=vec3(1,0,0);pB=vec3(0,0,1);}
 else if(a.x>a.z){puv=q.zy+.37;gx=dx.zy;gy=dy.zy;pT=vec3(0,0,1);pB=vec3(0,1,0);}
 else{puv=q.xy+.71;gx=dx.xy;gy=dy.xy;pT=vec3(1,0,0);pB=vec3(0,1,0);}
 vec3 c=textureGrad(tC,puv,gx,gy).rgb;pn=textureGrad(tN,puv,gx,gy).rgb;
 ${lawn?`vec2 r=mat2(.8,.6,-.6,.8)*puv*.31;c=c*.55+.45*c*textureGrad(tC,r,gx*.31,gy*.31).rgb*vec3(10.5,6.5,26.);
 float big=vnoise(vWP.xz*.42)*.6+vnoise(vWP.xz*1.7+9.)*.4;c*=mix(vec3(.80,.86,.78),vec3(1.24,1.15,1.05),big);`:''}
 ${floor?`vec2 g=vWP.xz/${GROUND.toFixed(1)}*vec2(1.,-1.)+.5;vec2 e=smoothstep(.0,.06,g)*smoothstep(.0,.06,1.-g);occ*=mix(1.,texture2D(aoMap2,g).r,e.x*e.y);`:''}
 ${name==='Concrete'||name==='Paver'?`float damp=vnoise(vWP.xz*7.+vWP.y*9.)*.6+vnoise(vWP.zx*23.)*.4;c*=mix(vec3(1.),vec3(.72,.76,.62),smoothstep(.55,.95,damp)*smoothstep(.16,.0,vWP.y)*.7);`:''}
 diffuseColor.rgb=c*shade(vTint);}`,
 rough:'roughnessFactor=pn.b;',normal:`{vec2 n=(pn.rg*2.-1.)*${bump.toFixed(2)};normal=normalize(normal+mat3(viewMatrix)*(pT*n.x+pB*n.y)*faceDirection);}`,
 // Padang jauh melebur ke panorama tepat pada arah pandang yang sama.
 end:lawn?`{vec3 d=toSky(normalize(vWP-cameraPosition));float e=degrees(asin(d.y));vec2 q=skyUV(d);vec3 far=textureLod(strip,vec2(q.x,max(q.y,.012)),0.).rgb*${STRIP.toFixed(2)};vec3 low=textureLod(skyEnv,vec2(atan(d.z,d.x)/6.2831853+.5,asin(d.y)/3.14159265+.5),0.).rgb;
 low*=.70+.34*vnoise(vWP.xz*.55)+.18*vnoise(vWP.xz*2.1+3.)+.10*vnoise(vWP.xz*6.3);
 float wob=1.1*(vnoise(vWP.xz*.35)-.5);far=mix(low,far,smoothstep(-4.75,-4.2,e+wob*.3));outgoingLight=mix(outgoingLight,far,smoothstep(-10.,-4.6,e+wob));}`:''})}
 function plain(name){if(mats[name])return mats[name];const [r,g,b,rough,metal]=PLAIN[name];return mats[name]=patch(new T.MeshStandardMaterial({color:new T.Color(r,g,b),roughness:rough,metalness:metal}),{color:'diffuseColor.rgb*=shade(vTint);'})}
 function leafy(name){
 if(mats[name])return mats[name]
 const leaf=name==='Leaf',blade=name==='Blade',m=mats[name]=new T.MeshStandardMaterial({side:T.DoubleSide,roughness:leaf?.52:blade?.75:.62,envMapIntensity:leaf?.55:.5}),u=m.userData.uniforms={tL:{value:null}}
 if(leaf)jobs.push(tex('leaf_c',true,T.ClampToEdgeWrapping).then(t=>u.tL.value=t))
 m.userData.vhead=leaf?'varying vec2 vL;varying float vR;':'varying float vR;'
 return patch(m,{flat:blade,defines:{THIN:leaf?'.55':blade?'.35':'.6',THINCOLOR:name==='Petal'?'vec3(1.,.97,.9)':'vec3(1.35,1.45,.65)'},head:leaf?'uniform sampler2D tL;varying vec2 vL;varying float vR;':'varying float vR;',
 vertex:'vR=fract(sin(dot(instanceMatrix[3].xz,vec2(12.9898,78.233)))*43758.5453);'+(leaf?'vL=uv;':''),
 color:`diffuseColor.rgb=shade(vTint);${leaf?'diffuseColor.rgb*=texture2D(tL,vL).rgb;':''}${name==='Petal'?'':'diffuseColor.rgb*=mix(vec3(.82,.87,.82),vec3(1.18,1.13,1.06),vR);'}
 ${blade?`vec2 g=vWP.xz/${GROUND.toFixed(1)}*vec2(1.,-1.)+.5;occ*=mix(1.,texture2D(aoMap2,clamp(g,.01,.99)).r,.8);`:''}`})}
 // ------------------------------------------------------------ model
 const plot=new T.Group(),gate=new T.Group(),graves={P:new T.Group(),M:new T.Group()};scene.add(plot);plot.add(gate,...Object.values(graves));gate.position.set(1.74,0,2.4)
 const head=await model(),{data,base}=head,obj=new T.Object3D(),parts=[],shapes={}
 for(const e of head.parts){
 // Beberapa bagian memakai data yang sama dengan skala atau susunan berbeda.
 const id=[e.p,e.k,...e.lo].join();let g=shapes[id]
 if(!g){g=shapes[id]=new T.BufferGeometry();const q=new Uint16Array(data,base+e.p,e.n*3),p=new Float32Array(e.n*3),k=e.k/65535
 for(let i=0;i<p.length;i++)p[i]=q[i]*k+e.lo[i%3]
 g.setAttribute('position',new T.BufferAttribute(p,3))
 const nn=new Int8Array(e.n*4),src=new Int8Array(data,base+e.nr,e.n*3);for(let i=0;i<e.n;i++)for(let j=0;j<3;j++)nn[i*4+j]=src[i*3+j]
 const ib=new T.InterleavedBuffer(nn,4);g.setAttribute('normal',new T.InterleavedBufferAttribute(ib,3,0,true))
 g.setAttribute('tint',new T.BufferAttribute(new Uint8Array(data,base+e.c,e.n*4),4,true))
 if(e.u!=null)g.setAttribute('uv',new T.BufferAttribute(new Uint8Array(data,base+e.u,e.n*2),2,true))
 g.setIndex(new T.BufferAttribute(e.n>65535?new Uint32Array(data,base+e.ix,e.i):new Uint16Array(data,base+e.ix,e.i),1))}
 const material=TILE[e.m]?stone(e.m):PLAIN[e.m]?plain(e.m):leafy(e.m);let o
 if(e.inst){
 let n=e.inst.n,a=new Int16Array(data,base+e.inst.o,n*5),lawn=e.g==='Rumput';if((lawn||e.g==='Kerikil')&&low)n=Math.round(n*.5)
 o=new T.InstancedMesh(g,material,n)
 for(let i=0;i<n;i++){obj.position.set(a[i*5]/1000,a[i*5+1]/1000,a[i*5+2]/1000);obj.rotation.y=a[i*5+3]/5000;let s=a[i*5+4]/10000;if(lawn)obj.scale.set(.062,s,.062);else obj.scale.setScalar(s);obj.updateMatrix();o.setMatrixAt(i,obj.matrix)}
 o.castShadow=!lawn&&e.g!=='Kerikil';o.frustumCulled=false;plot.add(o)
 }else{
 o=new T.Mesh(g,material);o.castShadow=!['Lawn','Gravel'].includes(e.m)&&e.g!=='Ukiran'
 if(e.g==='Gate'){o.position.set(-1.74,0,-2.4);gate.add(o)}else (graves[e.w]||plot).add(o)
 }
 o.receiveShadow=true;parts.push([e,o,e.i/3*(o.count||1)])
 }
 const floors={},floor=key=>floors[key]??=tex('ground_'+key,false,T.ClampToEdgeWrapping)
 // ------------------------------------------------------------ langit dan peta cahaya
 const sky=new T.Mesh(new T.IcosahedronGeometry(400,3),new T.ShaderMaterial({side:T.BackSide,depthWrite:false,uniforms:{strip:U.strip,env:U.skyEnv,spin:U.spin},
 vertexShader:'varying vec3 d;void main(){d=position;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
 fragmentShader:'uniform sampler2D strip,env;varying vec3 d;'+SKYFN+`void main(){vec3 n=toSky(normalize(d));vec2 q=skyUV(n);vec2 e=vec2(atan(n.z,n.x)/6.2831853+.5,asin(n.y)/3.14159265+.5);
 vec3 c=textureLod(strip,vec2(q.x,clamp(q.y,.004,.996)),0.).rgb*${STRIP.toFixed(2)};gl_FragColor=vec4(mix(c,textureLod(env,e,0.).rgb,smoothstep(.80,.97,q.y)),1.);}`}))
 sky.frustumCulled=false;sky.renderOrder=-1;sky.onBeforeRender=(r,s,c)=>{sky.position.setFromMatrixPosition(c.matrixWorld);sky.updateMatrixWorld();sky.modelViewMatrix.multiplyMatrices(c.matrixWorldInverse,sky.matrixWorld)};scene.add(sky)
 const lights={},strips={},pm=new T.PMREMGenerator(R)
 async function light(key){return lights[key]??=(async()=>{
 const b=new Uint8Array(await unzip('./tex/env_'+key+'.bin')),w=512,h=256,f=new Uint16Array(w*h*4),grid=new Float32Array(32*16*3);let bottom=[0,0,0]
 for(let y=0;y<h;y++)for(let x=0;x<w;x++){let i=(y*w+x)*4,m=2**(b[i+3]-136);for(let j=0;j<3;j++){let v=b[i+j]*m;f[i+j]=T.DataUtils.toHalfFloat(v);grid[((y>>4)*32+(x>>4))*3+j]+=v/256;if(y<64)bottom[j]+=v/(64*w)}f[i+3]=15360}
 const t=new T.DataTexture(f,w,h,T.RGBAFormat,T.HalfFloatType);t.mapping=T.EquirectangularReflectionMapping;t.magFilter=t.minFilter=T.LinearFilter;t.wrapS=T.RepeatWrapping;t.needsUpdate=true
 return {t,env:pm.fromEquirectangular(t).texture,grid,bottom}})()}
 const strip=key=>strips[key]??=retry(()=>loader.loadAsync('./tex/'+key+(low?'_s':'')+'.jpg')).then(t=>{t.colorSpace=T.SRGBColorSpace;t.wrapS=T.RepeatWrapping;t.generateMipmaps=false;t.minFilter=t.magFilter=T.LinearFilter;return t})
 // ------------------------------------------------------------ target gambar
 const float=!!gl.getExtension('EXT_color_buffer_float'),HF=T.HalfFloatType,target=(o={})=>new T.WebGLRenderTarget(4,4,{type:HF,depthBuffer:false,...o})
 const move=target({samples:4,depthBuffer:true}),still=target({depthBuffer:true}),acc=[0,1].map(()=>target({type:float?T.FloatType:HF,minFilter:T.NearestFilter,magFilter:T.NearestFilter}))
 const blend=new FullScreenQuad(new T.ShaderMaterial({depthTest:false,depthWrite:false,uniforms:{a:{value:null},b:{value:null},k:{value:1}},vertexShader:quad,fragmentShader:'uniform sampler2D a,b;uniform float k;varying vec2 v;void main(){gl_FragColor=mix(texture2D(a,v),min(texture2D(b,v),vec4(12.)),k);}'}))
 const fx=new EffectComposer(R),src=new ShaderPass({uniforms:{tDiffuse:{value:null},a:{value:null},b:{value:null},k:{value:0}},vertexShader:quad,fragmentShader:'uniform sampler2D a,b;uniform float k;varying vec2 v;void main(){gl_FragColor=vec4(max(vec3(0.),mix(texture2D(a,v).rgb,texture2D(b,v).rgb,k)),1.);}'}),bloom=new UnrealBloomPass(new T.Vector2(256,256),.10,.45,1.05)
 // AgX dengan kontras sedang-tinggi, setara pengaturan render Blender.
 const agx=T.ShaderChunk.tonemapping_pars_fragment.replace('color = agxDefaultContrastApprox( color );','color = agxDefaultContrastApprox( color );color=pow(color,vec3(1.32));color=max(vec3(0.),mix(vec3(dot(color,vec3(.2126,.7152,.0722))),color,1.2));')
 const out=new ShaderPass({uniforms:{tDiffuse:{value:null},toneMappingExposure:{value:1.62}},vertexShader:quad,fragmentShader:agx.replace('uniform float toneMappingExposure;','')
 .replace(/^/,'uniform float toneMappingExposure;uniform sampler2D tDiffuse;varying vec2 v;\n')+`
 void main(){vec3 c=AgXToneMapping(texture2D(tDiffuse,v).rgb);gl_FragColor=sRGBTransferOETF(vec4(c,1.));gl_FragColor.rgb+=(fract(sin(dot(gl_FragCoord.xy,vec2(12.9898,78.233)))*43758.5453)-.5)/255.;}`})
 out.material.toneMapped=false;fx.addPass(src);fx.addPass(bloom);fx.addPass(out)
 const stats={triangles:0,low,frames:0,ms:0,quality:1}
 let W2=4,H2=4,n=0,quality=1,last=0,slow=0,now=null,want='',settle=0
 const D=new T.Vector3(),J=new T.Vector3(),side=new T.Vector3(),up=new T.Vector3()
 const halton=(i,b)=>{let f=1,r=0;while(i>0){f/=b;r+=f*(i%b);i=Math.floor(i/b)}return r}
 const api={changed:false,stats,
 resize(W,H,d){W2=Math.round(W*d);H2=Math.round(H*d);R.setSize(W2,H2,false);move.setSize(Math.round(W2*quality),Math.round(H2*quality));still.setSize(W2,H2);acc.forEach(t=>t.setSize(W2,H2));fx.setPixelRatio(1);fx.setSize(W2,H2);n=0},
 update(){
 stats.triangles=0;for(const [e,o,n] of parts){o.visible=shown(e,S);if(o.visible)stats.triangles+=n}
 arrange(head,S,graves,gate);bloom.enabled=S.bloom;n=0
 const key=S.evening?'evening':'day',place=(S.env?'mountain_':'garden_')+key,ground=S.denah+1+(S.i===3?'d':''),id=place+ground;want=id
 if(now)R.shadowMap.needsUpdate=true
 return Promise.all([light(key),strip(place),floor(ground)]).then(([l,t,g])=>{if(want===id){apply({l,t,key,g,turn:S.denah?TURN:0});n=0;api.changed=true}})
 },
 render(W,H,moved){
 api.changed=false;const t=performance.now()
 if(moved||!n){
 if(moved&&t-last<200){slow=slow*.8+(t-last)*.2;stats.ms=slow;if(slow>42&&quality>.55){quality-=.15;slow=20;stats.quality=quality;move.setSize(Math.round(W2*quality),Math.round(H2*quality))}}
 last=t;n=0;settle=t;fast();n=1;show(0);return true}
 if(t-settle<140)return true
 sample();const k=T.MathUtils.smoothstep(n,10,30);if(n<30||n%6===0||n>FRAMES)show(k)
 stats.frames=n;return n<=FRAMES
 },
 finish(){if(!n){fast();n=1}while(n<=FRAMES)sample();show(1)}
 }
 function apply(v){now=v;const c=Math.cos(v.turn),q=Math.sin(v.turn),[x,y,z]=SUN[v.key];U.spin.value.set(c,q);U.aoMap2.value=v.g;scene.environmentRotation.y=-v.turn;D.set(c*x-q*z,y,c*z+q*x).normalize();sun.color.setRGB(...TINT[v.key]);sun.intensity=POWER[v.key];scene.environment=v.l.env;U.strip.value=v.t;U.skyEnv.value=v.l.t;scene.environmentIntensity=AMB;U.ground.value.setRGB(...v.l.bottom).multiplyScalar(AMB);sun.shadow.needsUpdate=true}
 function fast(){
 U.ambient.value=1;dome.intensity=0;aim(sun,D);sun.shadow.needsUpdate=true;R.shadowMap.needsUpdate=true;cam.clearViewOffset()
 R.setRenderTarget(move);R.render(scene,cam);R.setRenderTarget(null)}
 function sample(){
 const i=n-1;U.ambient.value=0
 // Matahari sebagai cakram kecil.
 const a=halton(i+1,2)*6.2832,r=Math.sqrt(halton(i+1,3))*.012;side.set(-D.z,0,D.x).normalize();up.crossVectors(D,side);aim(sun,J.copy(D).addScaledVector(side,Math.cos(a)*r).addScaledVector(up,Math.sin(a)*r).normalize())
 // Satu arah langit per frame, merata pada belahan atas.
 const j=(i*(low?11:31))%FRAMES,y=.05+.95*(j+.5)/FRAMES,b=j*2.3999632,q=Math.sqrt(1-y*y);J.set(Math.cos(b)*q,y,Math.sin(b)*q);aim(dome,J)
 const s=U.spin.value,gx=Math.floor((Math.atan2(s.x*J.z-s.y*J.x,s.x*J.x+s.y*J.z)/6.2831853+.5)*32)&31,gy=Math.min(15,Math.floor((Math.asin(y)/Math.PI+.5)*16)),g=(gy*32+gx)*3,E=now.l.grid
 dome.color.setRGB(E[g],E[g+1],E[g+2]);dome.intensity=6.2832*.95*AMB
 sun.shadow.needsUpdate=dome.shadow.needsUpdate=true;R.shadowMap.needsUpdate=true
 cam.setViewOffset(W2,H2,halton(i+1,2)-.5,halton(i+1,3)-.5,W2,H2)
 R.setRenderTarget(still);R.render(scene,cam);cam.clearViewOffset()
 const u=blend.material.uniforms;u.a.value=acc[0].texture;u.b.value=still.texture;u.k.value=1/n;R.setRenderTarget(acc[1]);blend.render(R);R.setRenderTarget(null);acc.reverse();n++}
 function show(k){src.uniforms.a.value=move.texture;src.uniforms.b.value=acc[0].texture;src.uniforms.k.value=n>1?k:0;fx.render()}
 await Promise.all([...jobs,api.update()]);api.changed=true
 return api
}
