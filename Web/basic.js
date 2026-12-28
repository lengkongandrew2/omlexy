import * as T from 'three'
import {software} from './light.js'
// Cadangan tanpa WebGL 2: rasterisasi CPU dengan Garden.bytes (format OML1, sama dengan Unity).
export async function basic(canvas,scene,cam,S){
 const buffer=await (await fetch('./Garden.bytes')).arrayBuffer()
 const plot=new T.Group(),env=new T.Group(),gate=new T.Group(),layers={};scene.add(plot,env);plot.add(gate);gate.position.set(1.74,0,2.4)
 const raw=new DataView(buffer),decoder=new TextDecoder(),C=T.Color
 let pos=4
 const str=()=>{let t=decoder.decode(new Uint8Array(buffer,pos,16)).split('\0')[0];pos+=16;return t}
 const val=()=>{pos+=4;return raw.getFloat32(pos-4,true)}
 const count=()=>{pos+=4;return raw.getUint32(pos-4,true)}
 while(pos<buffer.byteLength){
 const key=str(),id=str(),color=new C(val(),val(),val());val();val();const nv=count(),ni=count()
 const xyz=new Float32Array(buffer,pos,nv*3);pos+=nv*12;const faces=new Uint32Array(buffer,pos,ni);pos+=ni*4
 let g=new T.BufferGeometry()
 if(id==='Lawn'&&key==='Meadow'){g=new T.PlaneGeometry(105,105,80,80);g.rotateX(-Math.PI/2);g.translate(0,-.015,0);color.set(0x759546)}
 else{g.setAttribute('position',new T.BufferAttribute(xyz,3));g.setIndex(new T.BufferAttribute(faces,1))}
 let o=new T.Mesh(g,new T.MeshStandardMaterial({color,side:T.DoubleSide}));(key==='Gate'?gate:key==='Ridges'?env:plot).add(o)
 o.userData.group=key;o.userData.foliage=['Plants','Border'].includes(key)||id==='Fern'||id==='Leaf'
 if(key==='Gate')o.position.copy(gate.position).negate()
 ;(layers[key]??=[]).push(o)
 }
 const draw=software(canvas,scene,cam,S)
 return {
 update(){for(const k of 'ABC')for(let o of layers[k])o.visible=k==='ABC'[S.i];env.visible=S.env;gate.rotation.y=S.gate?-Math.PI/2:0},
 resize(W,H,d){canvas.width=W*d;canvas.height=H*d;canvas.getContext('2d').setTransform(d,0,0,d,0,0)},
 render(W,H){draw(W,H);return false},finish(W,H){draw(W,H)}
 }
}
