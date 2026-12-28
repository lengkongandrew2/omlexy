import * as T from 'three'
export function plan(c,W,H,S,k,ox,oy){
 const g=c.getContext('2d'),low=W<780;g.fillStyle='#f1f2ee';g.fillRect(0,0,W,H)
 const u=Math.max(25,Math.min((W-88)/4.9,(H-(low?330:250))/5.8)*k)
 g.save();g.translate(W/2+ox,H/2-(low?34:26)+oy);g.scale(u,u)
 const rect=(x,y,w,h,col)=>{g.fillStyle=col;g.fillRect(x,y,w,h)},dot=(x,y,r,col)=>{g.fillStyle=col;g.beginPath();g.arc(x,y,r,0,7);g.fill()}
 const txt=(s,x,y,col='#26302c',max=100)=>{g.fillStyle=col;g.font='500 '+Math.max(12/u,.13)+'px "Segoe UI",Arial,sans-serif';g.textAlign='center';g.textBaseline='middle';g.fillText(s,x,y,max)}
 function dim(x,y,n,t,r=0){g.save();g.translate(x,y);g.rotate(r);rect(-n/2,0,n,.01,'#555d59');for(let a of [-1,1])rect(n/2*a,-.06,.01,.12,'#555d59');txt(t,0,-.16);g.restore()}
 // Satu makam dalam ukuran setempat: x maju dari nisan, y menyamping.
 function grave(x,y,turn,name){g.save();g.translate(x,y);g.rotate(turn)
 if(S.i===3){rect(-.22,-.655,.915,1.31,'#878d8c');rect(-.13,-.56,.73,1.12,'#5a4636')
 for(let j=0;j<26;j++)dot(.15+.37*Math.abs(Math.sin(j*12.9898)*43758.5453%1),-.49+.98*j/25,.045,j%3?'#6a5a9e':'#fbfaf2');rect(-.07,-.5,.14,1,'#454c4d')}
 else{rect(-.18,-.5,2.4,1,['#7d8482','#2b3034','','#'][S.i]||'#dcd7cb');rect(-.08,-.4,2.2,.8,'#5f7f52')
 for(let j=0;j<12;j++)for(let a of [-1,1])dot(.19+j*.163,.31*a,.033,'#fffdf0');rect(-.08,-.42,.15,.84,'#3f4745')}
 g.restore();const q=turn?[x,y+1.12]:[x+1.12,y],col=S.i===3?'#26302c':'white';txt(name,q[0],q[1]-.11,col,turn?.92:1.85);txt(S.i===3?'Rumput':'2,40 × 1 m',q[0],q[1]+.115,col,.92)}
 rect(-2,-2.5,4,5,'#a5bd86')
 const mid=S.denah===1,door=mid?.45:1.74
 if(mid){
 if(S.i!==3)rect(-1.83,-2.33,3.66,2.95,'#8a8f90')
 for(let i=0;i<10;i++)rect(-.45,2.488-.4225*(i+1),.9,.41,'#d3d5d2')
 for(let a of [-1,1])for(let i=0;i<3;i++)for(let j=0;j<4;j++)rect(a*(.462+.4525*(i+.5))-.22,2.3-.4225*(j+1),.441,.41,'#d3d5d2')
 for(let a of [-1,1]){for(let j=0;j<4;j++)rect(a*1.14-.6,1.898+j*.083,1.2,.074,'#96643c');txt('Area doa',a*1.14,1.02);txt('1,35 × 1,68 m',a*1.14,1.28)}
 rect(-.44,-2.31,.88,.55,'#5a4636');for(let [x,y] of [[-.24,-2.02],[.2,-2.1],[.02,-1.9]])dot(x,y,.16,'#fbfaf2')
 for(let j=0;j<6;j++)for(let a of [-1,1])dot(a*(.63+j*.185),-2.14,.1,'#547946')
 grave(-1.14,-1.75,Math.PI/2,'Jusop Pojoh');grave(1.14,-1.75,Math.PI/2,'Carolin Warouw')
 }else{
 for(let i=0;i<11;i++)rect(.84,-2.32+i*.43,.9,.416,'#dcdacb')
 rect(-1.6,.855,2.44,1.15,'#dddccc');txt('Area doa',-.45,1.24);txt('2,30 × 1,15 m',-.45,1.57)
 for(let j=0;j<4;j++)rect(-1.15,1.95+j*.087,1.4,.073,'#96643c')
 grave(-1.41,-1.35,0,'Carolin Warouw');grave(-1.41,.08,0,'Jusop Pojoh')
 for(let j=0;j<21;j++)dot(-1.68+.166*j,-2.13,.112,'#547946')
 }
 const iron='#24292b';for(let a of [-1.94,1.88])rect(a,-2.44,.06,4.88,iron)
 rect(-1.94,-2.44,3.88,.06,iron);rect(-1.94,2.38,door+1.04,.06,iron);rect(door,2.38,1.94-door,.06,iron)
 g.strokeStyle='#5c6662';g.lineWidth=.014;g.setLineDash([.05,.045]);g.beginPath();g.arc(door,2.4,.9,Math.PI,1.5*Math.PI);g.stroke();g.setLineDash([])
 if(S.gate)rect(door-.01,1.5,.025,.9,iron);else rect(door-.9,2.4,.90,.022,iron)
 dim(0,-2.67,4,'4 m');dim(-2.18,0,5,'5 m',-Math.PI/2);dim(door-.45,.25,.90,'90 cm');txt('Pintu',door-.45,2.69);g.restore()
}
export function software(canvas,scene,cam,S){
 const ctx=canvas.getContext('2d'),V=T.Vector3,mat=new T.Matrix4(),mvp=new T.Matrix4(),p=new V(),a=new V(),b=new V(),sun=new V(),col=new T.Color(),buf=document.createElement('canvas'),bc=buf.getContext('2d')
 let width,height,depth,rgba,img,shade,layer,pass=0
 const rgb=(r,g,b)=>0xff000000|Math.min(255,b)<<16|Math.min(255,g)<<8|Math.min(255,r)
 function triangle(A,B,C,color){
 let ax=A.x,ay=A.y,bx=B.x,by=B.y,cx=C.x,cy=C.y
 let left=Math.max(0,Math.ceil(Math.min(ax,bx,cx))),right=Math.min(width-1,Math.floor(Math.max(ax,bx,cx))),top=Math.max(0,Math.ceil(Math.min(ay,by,cy))),bottom=Math.min(height-1,Math.floor(Math.max(ay,by,cy)))
 if(top>bottom||left>right)return
 let den=(by-cy)*(ax-cx)+(cx-bx)*(ay-cy);if(Math.abs(den)<.01)return
 let du=(by-cy)/den,dv=(cy-ay)/den,dz=A.z-C.z,ez=B.z-C.z
 for(let y=top;y<=bottom;y++){
 let u=du*(left-cx)+(cx-bx)*(y-cy)/den,v=dv*(left-cx)+(ax-cx)*(y-cy)/den
 for(let x=left,j=y*width+x;x<=right;x++,j++,u+=du,v+=dv)if(u>=-.0001&&v>=-.0001&&v+u<=1.0001){
 let z=C.z+u*dz+v*ez;if(pass){if(z<=depth[j]+.000012&&depth[j]-z<.00005)shade[j]=1}
 else if(z<=depth[j]){depth[j]=z;rgba[j]=color;layer[j]=color>>8&255}
 }}
 }
 let vp=new T.Matrix4(),vs=[],ws=[],pooled=[],tmp=new T.Matrix4()
 function renderObj(o,world,i){
 let g=o.geometry,attr=g.attributes.position,ix=g.index?.array,colors=g.attributes.color,id=o.userData.id
 let inst=o.isInstancedMesh
 if(inst){p.setFromMatrixPosition(world).applyMatrix4(vp);if(Math.abs(p.x)>1.3||Math.abs(p.y)>1.3||p.z>1)return}
 mvp.multiplyMatrices(vp,world)
 for(let j=0;j<attr.count;j++){
 let v=vs[j]??=new V(),w=ws[j]??=new V();w.fromBufferAttribute(attr,j);w.applyMatrix4(world);if(pass){w.x-=w.y*sun.x/sun.y;w.z-=w.y*sun.z/sun.y;w.y=(S.denah===1?Math.abs(w.x)<.45&&w.z>-1.75||w.z>.6&&w.z<2.3&&Math.abs(w.x)<1.82:w.x>.83&&w.x<1.74||w.z>.855&&w.z<2.005&&w.x> -1.6&&w.x<.84)?.045:.008}v.copy(w).applyMatrix4(vp);v.x=(v.x*.5+.5)*width;v.y=(.5-v.y*.5)*height
 }
 if(o.userData.name&&!pass){pooled.push([o,p.copy(ws[0]).clone(),ws[1].clone(),ws[2].clone()]);return}
 for(let j=0;j<(ix?.length||attr.count);j+=3){
 let l=ix?ix[j]:j,m=ix?ix[j+1]:j+1,n=ix?ix[j+2]:j+2
 if(vs[l].z>=1||vs[m].z>=1||vs[n].z>=1)continue
 if(pass){triangle(vs[l],vs[m],vs[n],0);continue}a.subVectors(ws[m],ws[l]);b.subVectors(ws[n],ws[l]);a.cross(b).normalize()
 let lum=.62+.17*a.y+.37*Math.max(0,a.dot(sun))
 col.fromBufferAttribute(colors,l).convertLinearToSRGB();if(inst)lum=.72+.39*Math.abs(a.dot(sun))
 if(o.material.emissiveIntensity>1)col.setRGB(1,.85,.5)
 let v=255*lum;triangle(vs[l],vs[m],vs[n],rgb(col.r*v,col.g*v*(S.evening?.92:1),col.b*v*(S.evening?.78:1)))
 }
 }
 return function(W,H){
 let k=Math.min(1.5,1550/W);width=Math.round(W*k);height=Math.round(H*k)
 if(buf.width!==width||buf.height!==height||!img){buf.width=width;buf.height=height;img=bc.createImageData(width,height);rgba=new Uint32Array(img.data.buffer);depth=new Float32Array(width*height);shade=new Uint8Array(depth.length);layer=new Uint8Array(depth.length)}
 rgba.fill(0);depth.fill(1);pooled=[];scene.updateMatrixWorld();vp.multiplyMatrices(cam.projectionMatrix,cam.matrixWorldInverse)
 sun.set(S.denah?3.5:4,S.evening?2.7:7,S.denah?2.8:-2).normalize()
 scene.traverseVisible(o=>{if(!o.isMesh)return
 if(o.isInstancedMesh){
 for(let i=0;i<o.count;i++){o.getMatrixAt(i,tmp);mat.multiplyMatrices(o.matrixWorld,tmp);renderObj(o,mat,i)}
 }else renderObj(o,o.matrixWorld,0)})
 shade.fill(0);pass=1;scene.traverseVisible(o=>{if(o.isMesh&&o.userData.shadow)renderObj(o,o.matrixWorld,0)});pass=0
 for(let j=0;j<depth.length;j++)if(depth[j]<1){let green=layer[j]>img.data[j*4]+6,delta=(((Math.imul(j^j>>>9,2654435761)^Math.imul(j,2017978137))/2147483648))*(green?24:10)
 if(green){let x=j%width,y=j/width;delta+=5*Math.sin(x*.03+y*.019)+4*Math.cos(y*.06+x*.023);let mist=Math.max(0,Math.min(.7,(depth[j]-.998)*500));for(let k=0;k<3;k++)img.data[j*4+k]+=(155+29*k-img.data[j*4+k])*mist}
 if(shade[j])delta-=layer[j]*.22
 for(let k=0;k<3;k++)img.data[j*4+k]+=delta}
 bc.putImageData(img,0,0)
 const grad=ctx.createLinearGradient(0,0,0,H);grad.addColorStop(0,S.env?'#b2d5ea':'#dae5de');grad.addColorStop(.4,S.env?'#d7e7e1':'#e7eee8');grad.addColorStop(1,S.env?'#8b9f71':'#d4dfd9');ctx.fillStyle=grad;ctx.fillRect(0,0,W,H)
 cam.getWorldDirection(p);let line=p.y<-.98?0:H*(.5+.5*p.y/Math.hypot(p.x,p.z)/Math.tan(cam.fov*Math.PI/360))
 let grass=ctx.createLinearGradient(0,0,0,H);grass.addColorStop(0,'#99b37b');grass.addColorStop(1,'#739841')
 ctx.fillStyle=grass;ctx.fillRect(0,line,W,H-line)
 ctx.drawImage(buf,0,0,W,H)
 for(let [o,A,B,C] of pooled){
 if(cam.position.x<A.x)continue
 let [u,v,w]=[A,B,C].map(q=>{let z=q.clone().applyMatrix4(vp);return [(z.x+1)*W/2,(1-z.y)*H/2]})
 ctx.save();ctx.transform((v[0]-u[0])/1024,(v[1]-u[1])/1024,(w[0]-u[0])/256,(w[1]-u[1])/256,...u);ctx.drawImage(o.material.map.image,0,0);ctx.restore()
 }
 }
}
