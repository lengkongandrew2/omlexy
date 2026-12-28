import * as T from 'three'
import {software} from './light.js'
import {model,shown,arrange} from './model.js'
// Cadangan tanpa WebGL 2: rasterisasi CPU dari Taman.bin yang sama, tanpa helai rumput dan kerikil.
const BASE={Granite:[.14,.158,.155],Basalt:[.0235,.026,.029],Ivory:[.64,.61,.53],Concrete:[.40,.395,.365],Paver:[.50,.475,.42],Soil:[.075,.048,.03],Wood:[.265,.128,.052],Lawn:[.115,.215,.05],Gravel:[.118,.12,.122],Bark:[.128,.103,.08],White:[.90,.89,.84],Gold:[.95,.66,.27],Iron:[.016,.019,.019]}
export async function basic(canvas,scene,cam,S){
 const head=await model(),{data,base}=head,plot=new T.Group(),gate=new T.Group(),graves={P:new T.Group(),M:new T.Group()},parts=[],obj=new T.Object3D()
 scene.add(plot);plot.add(gate,...Object.values(graves));gate.position.set(1.74,0,2.4)
 for(const e of head.parts){
 if(['Rumput','Kerikil','Ilalang','Penutup','Pakis'].includes(e.g))continue
 let g=new T.BufferGeometry()
 if(e.g==='Meadow'){g=new T.PlaneGeometry(105,105,80,80);g.rotateX(-Math.PI/2);g.translate(0,-.015,0)}
 else{
 const q=new Uint16Array(data,base+e.p,e.n*3),p=new Float32Array(e.n*3);for(let i=0;i<p.length;i++)p[i]=q[i]*e.k/65535+e.lo[i%3]
 g.setAttribute('position',new T.BufferAttribute(p,3));g.setIndex(new T.BufferAttribute(e.n>65535?new Uint32Array(data,base+e.ix,e.i):new Uint16Array(data,base+e.ix,e.i),1))
 }
 const n=g.attributes.position.count,c=new Float32Array(n*3).fill(1),t=e.g==='Meadow'?null:new Uint8Array(data,base+e.c,e.n*4),b=BASE[e.m]||[1.5,1.5,1.5]
 for(let i=0;i<n;i++)for(let j=0;j<3;j++)c[i*3+j]=Math.min(1,b[j]*(t?(t[i*4+j]/255)**2*1.21*(.45+.55*t[i*4+3]/255):1))
 g.setAttribute('color',new T.BufferAttribute(c,3))
 let o;const m=new T.MeshStandardMaterial({side:T.DoubleSide})
 if(e.inst){const a=new Int16Array(data,base+e.inst.o,e.inst.n*5);o=new T.InstancedMesh(g,m,e.inst.n)
 for(let i=0;i<e.inst.n;i++){obj.position.set(a[i*5]/1000,a[i*5+1]/1000,a[i*5+2]/1000);obj.rotation.y=a[i*5+3]/5000;obj.scale.setScalar(a[i*5+4]/10000);obj.updateMatrix();o.setMatrixAt(i,obj.matrix)}}
 else o=new T.Mesh(g,m)
 o.userData.foliage=!!e.inst;o.userData.shadow=!e.inst&&!['Meadow','Ukiran','Gravel2'].includes(e.g)&&e.m!=='Lawn'
 if(e.g==='Gate'){o.position.set(-1.74,0,-2.4);gate.add(o)}else (graves[e.w]||plot).add(o)
 parts.push([e,o])
 }
 const draw=software(canvas,scene,cam,S);let settle=0
 // Selama kamera bergerak tanaman luar disembunyikan supaya geseran tetap lancar.
 const light=(W,H)=>{const off=parts.filter(([e,o])=>e.inst&&o.visible&&!['Rumpun','Lavender'].includes(e.g));for(const q of off)q[1].visible=false;draw(W,H);for(const q of off)q[1].visible=true}
 return {
 update(){for(const [e,o] of parts)o.visible=shown(e,S);arrange(head,S,graves,gate)},
 resize(W,H,d){canvas.width=W*d;canvas.height=H*d;canvas.getContext('2d').setTransform(d,0,0,d,0,0)},
 render(W,H,moved){if(moved){settle=performance.now();light(W,H);return true}if(performance.now()-settle<220)return true;draw(W,H);return false},finish(W,H){draw(W,H)}
 }
}
