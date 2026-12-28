import * as T from 'three'
export function plan(c,W,H,S,k,ox,oy){
 let g=c.getContext('2d');g.fillStyle='#f3f6ef';g.fillRect(0,0,W,H)
 let u=Math.min((W-88)/4.9,(H-(W<780?265:195))/5.8)*k;u=Math.max(25,u)
 g.save();g.translate(W/2+ox,H/2-(W<780?44:10)+oy);g.scale(u,u)
 const rect=(x,y,w,h,col)=>{g.fillStyle=col;g.fillRect(x,y,w,h)},txt=(s,x,y,col='#183c30')=>{g.fillStyle=col;g.font='500 '+Math.max(12/u,.13)+'px Arial';g.textAlign='center';g.textBaseline='middle';g.fillText(s,x,y,col==="white"?1.85:100)}
 function dim(x,y,n,t,r=0){g.save();g.translate(x,y);g.rotate(r);rect(-n/2,0,n,.01,'#416656');for(let a of [-1,1])rect(n/2*a,-.06,.01,.12,'#416656');txt(t,0,-.16);g.restore()}
 rect(-2,-2.5,4,5,'#a8bf89')
 for(let i=0;i<11;i++)rect(.84,-2.32+i*.43,.9,.416,'#dcdacb')
 rect(-1.6,.855,2.44,1.15,'#dddccc');txt('Area doa',-.45,1.24);txt('2,30 × 1,15 m',-.45,1.57)
 for(let j=0;j<4;j++)rect(-1.15,1.95+j*.087,1.4,.073,'#90613b')
 for(let [z,s] of [[-1.35,'Carolin Warouw'],[.08,'Jusop Pojoh']]){
 rect(-1.59,z-.5,2.4,1,['#717b78','#293236','#eeeae2'][S.i]);rect(-1.49,z-.4,2.2,.8,'#618153');rect(-1.5,z-.392,.16,.784,'#3c4843')
 for(let j=0;j<12;j++)for(let a of [-1,1]){g.fillStyle='#fffdf0';g.beginPath();g.arc(-1.22+j*.163,z+.318*a,.033,0,7);g.fill()}
 txt(s,-.34,z-.109,'white');txt('2,40 × 1 m',-.34,z+.115,'white')}
 for(let j=0;j<21;j++){g.beginPath();g.fillStyle='#547946';g.arc(-1.68+.166*j,-2.13,.112,0,7);g.fill();txt('•',-1.68+.166*j,-2.13,'white')}
 for(let a of [-1.94,1.88])rect(a,-2.44,.06,4.88,'#263f39')
 rect(-1.94,-2.44,3.88,.06,'#263f39');rect(-1.94,2.38,2.78,.06,'#263f39');rect(1.74,2.38,.2,.06,'#263f39')
 g.strokeStyle='#506655';g.lineWidth=.014;g.setLineDash([.05,.045]);g.beginPath();g.arc(1.74,2.4,.9,Math.PI,1.5*Math.PI);g.stroke();g.setLineDash([])
 if(S.gate)rect(1.73,1.5,.025,.9,'#263f39');else rect(.84,2.4,.90,.022,'#263f39')
 dim(0,-2.67,4,'4 m');dim(-2.18,0,5,'5 m',-Math.PI/2);dim(1.29,.25,.90,'90 cm');txt('Pintu',1.29,2.69);g.restore()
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
 let v=vs[j]??=new V(),w=ws[j]??=new V();w.fromBufferAttribute(attr,j);w.applyMatrix4(world);if(pass){w.x-=w.y*sun.x/sun.y;w.z-=w.y*sun.z/sun.y;w.y=(w.x>.83&&w.x<1.74||w.z>.855&&w.z<2.005&&w.x> -1.6&&w.x<.84)?.045:.001}v.copy(w).applyMatrix4(vp);v.x=(v.x*.5+.5)*width;v.y=(.5-v.y*.5)*height
 }
 if(o.userData.name&&!pass){pooled.push([o,p.copy(ws[0]).clone(),ws[1].clone(),ws[2].clone()]);return}
 let base=o.material.color.clone().convertLinearToSRGB()
 for(let j=0;j<(ix?.length||attr.count);j+=3){
 let l=ix?ix[j]:j,m=ix?ix[j+1]:j+1,n=ix?ix[j+2]:j+2
 if(vs[l].z>=1||vs[m].z>=1||vs[n].z>=1)continue
 if(pass){triangle(vs[l],vs[m],vs[n],0);continue}a.subVectors(ws[m],ws[l]);b.subVectors(ws[n],ws[l]);a.cross(b).normalize()
 let lum=.62+.17*a.y+.37*Math.max(0,a.dot(sun))
 if(inst){col.fromBufferAttribute(colors,l).convertLinearToSRGB();lum=.72+.39*Math.abs(a.dot(sun))}
 else{col.copy(base);if(o.userData.foliage)lum=.68+.48*Math.abs(a.dot(sun))}
 if(o.material.emissiveIntensity>1)col.setRGB(1,.85,.5)
 let v=255*lum;triangle(vs[l],vs[m],vs[n],rgb(col.r*v,col.g*v*(S.evening?.92:1),col.b*v*(S.evening?.78:1)))
 }
 }
 return function(W,H){
 let k=Math.min(1.5,1550/W);width=Math.round(W*k);height=Math.round(H*k)
 if(buf.width!==width||buf.height!==height||!img){buf.width=width;buf.height=height;img=bc.createImageData(width,height);rgba=new Uint32Array(img.data.buffer);depth=new Float32Array(width*height);shade=new Uint8Array(depth.length);layer=new Uint8Array(depth.length)}
 rgba.fill(0);depth.fill(1);pooled=[];scene.updateMatrixWorld();vp.multiplyMatrices(cam.projectionMatrix,cam.matrixWorldInverse)
 sun.set(4,S.evening?2.7:7,-2).normalize()
 scene.traverseVisible(o=>{if(!o.isMesh)return
 if(o.isInstancedMesh){
 for(let i=0;i<o.count;i++){o.getMatrixAt(i,tmp);mat.multiplyMatrices(o.matrixWorld,tmp);renderObj(o,mat,i)}
 }else renderObj(o,o.matrixWorld,0)})
 shade.fill(0);pass=1;scene.traverseVisible(o=>{if(o.isMesh&&!o.isInstancedMesh&&!o.userData.name&&['A','B','C','Common','Gate'].includes(o.userData.group))renderObj(o,o.matrixWorld,0)});pass=0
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
