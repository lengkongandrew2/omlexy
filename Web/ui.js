import {unity} from './player.js'
import {start} from './world.js'
const $=s=>document.querySelector(s),all=s=>[...document.querySelectorAll(s)],on=(s,f)=>$(s).onclick=f
const names=['Garden Granite','Black Heritage','Quiet Modern'],desc=['Granit abu-abu · Lengkung lembut','Granit hitam poles · Profil klasik','Batu abu muda · Sudut pangkas'],dims=[[78,72,14,13],[83,85,16,15],[82,61,16,10]],images=['A1.jpg','B1.jpg','C1.jpg']
const state={i:0,mode:1,gate:false,env:true,evening:false,measure:false,view:0,bloom:true}
const inscriptions={
 3:['Jusop Pojoh','9 February 1925','29 March 1996','P'],
 4:['Carolin Warouw','17 September 1928','10 December 2026','M']
}
let app,zoom=1,x=0,y=0,timer,drag,panel='',busy
const art=$('#art'),stage=$('main'),world=$('#world')
function notify(msg){clearTimeout(timer);$('#notice').hidden=false;$('#notice').textContent=msg;timer=setTimeout(()=>$('#notice').hidden=true,4200)}
function transform(){let w=art.clientWidth,h=art.clientHeight;x=Math.max(-w*(zoom-1)/2,Math.min(x,w*(zoom-1)/2));y=Math.max(-h*(zoom-1)/2,Math.min(y,h*(zoom-1)/2));art.style.transform='translate('+x+'px,'+y+'px) scale('+zoom+')'}
function sync(){
 let {i,mode}=state;
 all('[data-land]').forEach(b=>{b.classList.toggle('active',+b.dataset.land===+state.env);b.setAttribute('aria-pressed',b.classList.contains('active'))})
 images.forEach((v,j)=>{images[j]='ABC'[j]+Number(state.env)+'.jpg';let t=all('#options img')[j],m=images[j].replace('.','_t.');if(t.getAttribute('src')!==m)t.src=m})
 const person=mode===2?null:inscriptions[state.view]
 stage.classList.toggle('detail',mode===0&&!!person)
 $('#land').hidden=mode===2||!!(mode===0&&person)
 const src=person&&mode===0?'ABC'[i]+person[3]+'.jpg':images[i]
 art.alt=person?'Nisan '+person[0]+'. Born '+person[1]+'. Passed away '+person[2]:'Render Blender taman keluarga dengan dua nisan dan bunga putih'
 all('[data-v]').forEach(b=>b.hidden=mode===0&&[1,2].includes(+b.dataset.v))

 if(mode===0&&art.getAttribute('src')!==src){art.src=src;stage.style.setProperty('--art','url('+src+')')}$('h1').textContent=names[i];$('#descr').textContent=mode===2?'Denah konsep · 4 × 5 m':mode===0?'Blender Cycles · Kamera utama':desc[i]
 if(person){
   $('h1').textContent=person[0]
   $('#descr').textContent=person[1]+' – '+person[2]
 }
 all('#options button,#modes button,#views button').forEach(b=>{let v=b.dataset.mode!=null?mode==b.dataset.mode:b.dataset.i!=null?i==b.dataset.i:state.view==b.dataset.v;b.classList.toggle('active',v);b.setAttribute('aria-pressed',v)})
 document.body.classList.toggle('plan',mode===2);world.hidden=!mode;art.hidden=!!mode;$('#views').hidden=mode===2;$('#labels').hidden=mode!==1
 if(mode&&app)app.update()
}
async function mode(m){
 if(!m&&state.view<3)state.view=0;state.mode=m;sync()
 if(m&&!app){const keep=setInterval(()=>state.mode&&notify('Menyiapkan model…'),4000);try{notify('Menyiapkan model…');busy??=window.unityGarden?unity(world,state).catch(()=>start(world,state,dims,notify)):start(world,state,dims,notify);app=await busy;if(panel)show(panel);$('#notice').hidden=true;sync()}catch(e){console.error(e);state.mode=0;sync();busy=null;notify('Model gagal dimuat. Coba lagi setelah memuat ulang halaman.')}finally{clearInterval(keep)}}
}
$('#options').innerHTML=names.map((n,i)=>'<button title="'+n+'" aria-label="'+n+'" data-i="'+i+'"><img alt="" src="'+images[i].replace('.','_t.')+'"></button>').join('')
$('#views').innerHTML=['Perspektif','Atas','Depan','Papa','Mama'].map((n,i)=>'<button data-v="'+i+'">'+n+'</button>').join('')
all('[data-v]').forEach(b=>b.onclick=()=>{state.view=+b.dataset.v;zoom=1;x=y=0;transform();app?.camera();sync()})
all('[data-land]').forEach(b=>b.onclick=()=>{state.env=!!+b.dataset.land;sync()})
all('[data-i]').forEach(b=>b.onclick=()=>{state.i=+b.dataset.i;sync();if(panel)show(panel)})
all('[data-mode]').forEach(b=>b.onclick=()=>{hide();mode(+b.dataset.mode)})
function magnify(f){if(state.mode)app?.scale(f);else{zoom=Math.max(1,Math.min(5,zoom*f));transform()}}
on('#plus',()=>magnify(1.23));on('#minus',()=>magnify(.81))
art.onwheel=e=>{e.preventDefault();magnify(Math.exp(-e.deltaY*.0015))}
art.onpointerdown=e=>{art.setPointerCapture(e.pointerId);drag=[e.clientX-x,e.clientY-y]}
art.onpointermove=e=>{if(drag){x=e.clientX-drag[0];y=e.clientY-drag[1];transform()}}
art.onpointerup=art.onpointercancel=()=>drag=null
on('#reset',()=>{zoom=1;x=y=0;transform();state.view=0;app?.camera();sync()})
on('#full',async()=>{try{if(document.fullscreenElement)await document.exitFullscreen();else if(!document.body.classList.contains('focus'))await document.documentElement.requestFullscreen();else document.body.classList.remove('focus')}catch{document.body.classList.toggle('focus')}})
document.onfullscreenchange=()=>document.body.classList.toggle('focus',!!document.fullscreenElement)
on('#save',()=>{if(state.mode&&!app)return notify('Tunggu sampai model selesai dimuat.');let a=document.createElement('a');a.download=names[state.i]+' - '+['Render.jpg','Model.png','Denah.png'][state.mode];a.href=state.mode?app?.snapshot()||'':art.src;if(a.getAttribute('href'))a.click()})
function hide(){panel='';$('aside').hidden=true}
on('#close',hide);document.onkeydown=e=>{if(e.key==='Escape'){hide();document.body.classList.remove('focus')}}
on('#size',()=>show('Ukuran konsep'));on('#config',()=>show('Pengaturan'))
function show(name){
 panel=name;$('aside').hidden=false;$('h2').textContent=name;let i=state.i,d=dims[i]
 const toggle=(k,n,disabled=false)=>'<label>'+n+'<input type=checkbox data-k="'+k+'" '+(state[k]?'checked ':'')+(disabled?'disabled':'')+'></label>'
 const link='<button class=green id=go>Buka model 3D</button>'
 $('#content').innerHTML=name==='Ukuran konsep'?'<h3>'+names[i]+'</h3>'+[['Lahan','4 × 5 m'],['Dua bedengan','240 × 100 cm per makam'],['Nisan (L × T × tebal)',d.slice(0,3).join(' × ')+' cm'],['Tinggi kerb',d[3]+' cm'],['Jarak antarmakam','43 cm'],['Jalur dan pintu','90 cm'],['Tinggi pagar','72 cm'],['Area doa','230 × 115 cm'],['Bangku','140 × 34 cm']].map(v=>'<article>'+v[0]+'<b>'+v[1]+'</b></article>').join('')+toggle('measure','Label ukuran di model 3D')+'<p>Ukuran nisan tidak termasuk dudukan. Posisi kedua makam dan batas kavling menunggu pengukuran lokasi serta persetujuan keluarga. Gunakan denah untuk memeriksa tata letak.</p><button id=plan class=green>Lihat denah</button>':
 '<h3>Model 3D</h3>'+(state.mode!==1?'<p>Pengaturan berlaku untuk tampilan interaktif. Render memakai kamera tetap, pintu tertutup dan cahaya siang.</p>'+link:'')+toggle('gate','Buka pintu')+toggle('evening','Cahaya sore')+toggle('measure','Ukuran')+(app?.gpu?toggle('bloom','Bloom'):'')+
 '<h3>Audit visual</h3><p>'+(app?.unity?'Unity WebGL · Tanaman, tekstur, panorama dan perhitungan cahaya sama dengan versi Three.js, termasuk penghalusan bertahap saat kamera diam.':app?.gpu?'Three.js WebGL 2 · Tekstur batu, kayu, tanah dan rumput dengan peta normal serta kekasaran, oklusi ambien dari Blender dan warna AgX. Saat kamera diam, puluhan arah cahaya digabung sehingga bayangan makin lembut dan tepi makin halus. Panorama pegunungan dan taman dirender di Blender Cycles.':'Three.js ringan · Rasterisasi CPU, warna material, tekstur bintik dan proyeksi bayangan sederhana. WebGL 2 dibutuhkan untuk efek GPU.')+'</p><h3>Render Blender</h3><p>Enam tampilan taman dan enam detail nisan dari Cycles menggunakan geometri model yang sama. Pencahayaan tidak langsung, tekstur batu, cahaya tembus daun dan rumput detail dihitung di Blender. Perubahan sudut pandang dan waktu di model interaktif tidak mengubah gambar ini.</p><h3>Tanaman</h3><p>Rumpun bunga putih, semak, pakis dan rumput dibentuk secara prosedural di Blender. Jenis tanaman sebenarnya mengikuti pilihan keluarga dan kondisi lokasi.</p>'
 if($('#go'))on('#go',()=>{hide();mode(1)})
 if($('#plan'))on('#plan',()=>{hide();mode(2)})
 all('[data-k]').forEach(b=>b.onchange=async()=>{state[b.dataset.k]=b.checked;await mode(1);if(panel)show(panel)})
}
lucide.createIcons();all('button[title]').forEach(b=>b.setAttribute('aria-label',b.title));mode(1)
