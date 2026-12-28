import {unity} from './player.js'
import {start} from './world.js'
const $=s=>document.querySelector(s),all=s=>[...document.querySelectorAll(s)],on=(s,f)=>$(s).onclick=f
const designs=[
 ['Garden Granite','Granit abu-abu, lengkung lembut',[78,72,14,13]],
 ['Black Heritage','Granit hitam poles, profil klasik',[83,85,16,15]],
 ['Quiet Modern','Batu abu muda, sudut pangkas',[82,61,16,10]],
 ['Garden Lawn','Granit gelap, makam rumput',[100,80,14,0]]
],dims=designs.map(d=>d[2])
const layouts=['Denah 1','Denah 2'],place=['pintu di samping','pintu di tengah']
const inscriptions={
 3:['Jusop Pojoh','9 Februari 1925','29 Maret 1996','P'],
 4:['Carolin Warouw','17 September 1928','10 Desember 2026','M']
}
const state={i:0,denah:0,mode:1,gate:false,env:true,evening:false,measure:false,view:0,bloom:true,spin:false}
let app,zoom=1,x=0,y=0,timer,drag,panel='',busy
const art=$('#art'),stage=$('main'),world=$('#world')
// Siluet keempat nisan dan kedua denah untuk tombol pilihan.
const icon=(box,d)=>'<svg viewBox="0 0 '+box+'" fill="none" stroke="currentColor" stroke-linejoin="round" stroke-linecap="round" aria-hidden="true">'+d+'</svg>'
const stones=['<path d="M8 29V9.500Q21 1.500 34 9.500V29"/><path d="M5 29H37V32.500H5Z"/>','<path d="M7 29V11C12 11 14 3 21 3S30 11 35 11V29"/><path d="M4 29H38V32.500H4Z"/>','<path d="M7 29V11L10 8H32L35 11V29"/><path d="M4 29H38V32.500H4Z"/>','<path d="M4 28V9.500L21 6.500L38 9.500V28"/><path d="M1.500 32.500Q4 26 7 32Q10 25 13 32Q17 26.500 21 32Q25 26.500 29 32Q32 25 35 32Q38 26 40.500 32.500Z"/>']
const maps=['<path d="M34 31.500H37.500V2.500H4.500V31.500H27"/><path d="M8.500 6.500H26V13.500H8.500ZM8.500 17H26V24H8.500ZM30 6.500V31.500"/>','<path d="M25 31.500H37.500V2.500H4.500V31.500H17"/><path d="M8.500 6.500H15V21.500H8.500ZM27 6.500H33.500V21.500H27ZM18.500 6.500V31.500M23.500 6.500V31.500"/>']
$('#designs').innerHTML=designs.map((d,i)=>'<button data-i='+i+' title="'+d[0]+' · '+d[1]+'">'+icon('42 34',stones[i])+'ABCD'[i]+'</button>').join('')
$('#layouts').innerHTML=layouts.map((n,i)=>'<button data-denah='+i+' title="'+n+', '+place[i]+'">'+icon('42 34',maps[i])+n+'</button>').join('')
function notify(msg){clearTimeout(timer);$('#notice').hidden=false;$('#notice').textContent=msg;timer=setTimeout(()=>$('#notice').hidden=true,4200)}
function transform(){let w=art.clientWidth,h=art.clientHeight;x=Math.max(-w*(zoom-1)/2,Math.min(x,w*(zoom-1)/2));y=Math.max(-h*(zoom-1)/2,Math.min(y,h*(zoom-1)/2));art.style.transform='translate('+x+'px,'+y+'px) scale('+zoom+')'}
function home(){zoom=1;x=y=0;transform()}
const press=(b,v)=>{b.classList.toggle('active',!!v);b.setAttribute('aria-pressed',!!v)}
function sync(){
 const {i,mode,denah,view}=state,person=mode===2?null:inscriptions[view],letter='ABCD'[i]
 all('[data-land]').forEach(b=>press(b,+b.dataset.land===+state.env));all('[data-i]').forEach(b=>press(b,+b.dataset.i===i));all('[data-denah]').forEach(b=>press(b,+b.dataset.denah===denah));all('[data-v]').forEach(b=>press(b,+b.dataset.v===view))
 press($('#render'),mode===0);press($('#spin'),state.spin&&mode===1);press($('#top'),view===1&&mode===1);press($('#close-up'),person);press($('#measure'),state.measure&&mode===1)
 stage.classList.toggle('detail',mode===0&&!!person);$('#near').hidden=!person;$('#land').hidden=mode===2;$('#layouts').hidden=mode===0&&!!person
 const src=letter+(person?person[3]:denah+1+''+ +state.env)+'.jpg'
 art.alt=person?'Nisan '+person[0]+'. Lahir '+person[1]+'. Meninggal '+person[2]:'Render Blender taman keluarga, '+designs[i][0]+', '+layouts[denah]
 if(mode===0&&art.getAttribute('src')!==src){art.src=src;stage.style.setProperty('--art','url('+src+')')}
 $('#descr').textContent=person?person[0]+' · '+person[1]+' – '+person[2]:designs[i][0]+' · '+layouts[denah]+', '+place[denah]
 document.body.classList.toggle('plan',mode===2);world.hidden=!mode;art.hidden=!!mode;$('#labels').hidden=mode!==1
 if(mode&&app)app.update()
}
async function mode(m){
 if(m!==1)state.spin=false;if(!m&&state.view<3)state.view=0;state.mode=m;sync()
 if(m&&!app){const keep=setInterval(()=>state.mode&&notify('Menyiapkan model…'),4000);try{notify('Menyiapkan model…');busy??=window.unityGarden?unity(world,state).catch(()=>start(world,state,dims,notify)):start(world,state,dims,notify);app=await busy;if(panel)show(panel);$('#notice').hidden=true;sync()}catch(e){console.error(e);state.mode=0;sync();busy=null;notify('Model gagal dimuat. Coba lagi setelah memuat ulang halaman.')}finally{clearInterval(keep)}}
}
function look(v){state.view=v;if(v)state.spin=false;home();if(v===1||v===2)state.mode=1;if(state.mode===1&&!app)mode(1);else{sync();app?.camera()}}
all('[data-v]').forEach(b=>b.onclick=()=>look(+b.dataset.v))
all('[data-land]').forEach(b=>b.onclick=()=>{state.env=!!+b.dataset.land;sync()})
all('[data-i]').forEach(b=>b.onclick=()=>{state.i=+b.dataset.i;sync();if(panel)show(panel)})
all('[data-denah]').forEach(b=>b.onclick=()=>{state.denah=+b.dataset.denah;sync();if(panel)show(panel)})
on('#render',()=>{hide();home();mode(state.mode===0?1:0)})
on('#spin',()=>{const go=!state.spin;if(go&&state.view){state.view=0;app?.camera()}state.spin=go;mode(1)})
on('#top',()=>look(state.view===1&&state.mode===1?0:1))
on('#close-up',()=>look(state.view>=3?0:3))
on('#measure',()=>{state.measure=state.mode!==1||!state.measure;mode(1);if(panel)show(panel)})
function magnify(f){if(state.mode)app?.scale(f);else{zoom=Math.max(1,Math.min(5,zoom*f));transform()}}
on('#plus',()=>magnify(1.23));on('#minus',()=>magnify(.81))
art.onwheel=e=>{e.preventDefault();magnify(Math.exp(-e.deltaY*.0015))}
art.onpointerdown=e=>{art.setPointerCapture(e.pointerId);drag=[e.clientX-x,e.clientY-y]}
art.onpointermove=e=>{if(drag){x=e.clientX-drag[0];y=e.clientY-drag[1];transform()}}
art.onpointerup=art.onpointercancel=()=>drag=null
on('#reset',()=>{state.spin=false;look(0)})
on('#full',async()=>{try{if(document.fullscreenElement)await document.exitFullscreen();else await document.documentElement.requestFullscreen()}catch{notify('Peramban ini tidak mendukung layar penuh.')}})
function save(){if(state.mode&&!app)return notify('Tunggu sampai model selesai dimuat.');let a=document.createElement('a');a.download=designs[state.i][0]+' - '+layouts[state.denah]+' - '+['Render.jpg','Model.png','Ukuran.png'][state.mode];a.href=state.mode?app?.snapshot()||'':art.src;if(a.getAttribute('href'))a.click()}
function hide(){panel='';$('aside').hidden=true;$('#menu').classList.remove('active')}
on('#close',hide);document.onkeydown=e=>{if(e.key==='Escape')hide()}
on('#menu',()=>panel?hide():show('Menu'))
function show(name){
 panel=name;$('aside').hidden=false;$('#menu').classList.add('active');$('h2').textContent=name
 const {i,denah}=state,d=dims[i],lawn=i===3,row=v=>'<article>'+v[0]+'<b>'+v[1]+'</b></article>'
 const toggle=(k,n)=>'<label>'+n+'<input type=checkbox data-k="'+k+'" '+(state[k]?'checked ':'')+'></label>',button=(id,n)=>'<div class=panel><button id='+id+'>'+n+'</button></div>'
 $('#content').innerHTML=(state.mode===2?button('go','Kembali ke model 3D'):button('plan','Buka denah berukuran')+button('front','Lihat dari depan'))+button('save','Simpan gambar')+
 '<h3>Model 3D</h3>'+toggle('gate','Buka pintu')+toggle('evening','Cahaya sore')+toggle('measure','Label ukuran')+(app?.gpu?toggle('bloom','Pendar cahaya'):'')+
 '<h3>Ukuran '+designs[i][0]+', '+layouts[denah]+'</h3>'+[['Lahan','4 × 5 m'],['Nisan (L × T × tebal)',d.slice(0,3).join(' × ')+' cm'],lawn?['Bedeng bunga di kaki nisan','112 × 73 cm']:['Bedengan per makam','240 × 100 cm'],lawn?['Badan makam','Rumput, rata tanah']:['Tinggi kerb',d[3]+' cm'],['Jarak antarmakam',(denah?'128 cm':'43 cm')+(lawn?' antar nisan':'')],['Jalur dan pintu','90 cm'],['Tinggi pagar','72 cm'],['Area doa',denah?'2 × (135 × 168 cm)':'230 × 115 cm'],['Bangku',denah?'2 × (120 × 32 cm)':'140 × 34 cm']].map(row).join('')+
 '<p>Ukuran nisan tidak termasuk dudukan. Posisi makam dan batas kavling menunggu pengukuran lokasi serta persetujuan keluarga.</p><h3>Tentang gambar</h3><p>'+(app?.unity?'Unity WebGL, memakai berkas model, tekstur, dan cahaya yang sama dengan versi Three.js.':app&&!app.gpu?'Tampilan ringan untuk perangkat tanpa WebGL 2.':'Three.js WebGL 2. Saat kamera diam, puluhan arah cahaya digabung sehingga bayangan dan tepi makin halus.')+' Tombol Render menampilkan gambar Blender Cycles dari model yang sama, dengan kamera tetap, pintu tertutup, dan cahaya siang.</p><p>Jenis tanaman sebenarnya mengikuti pilihan keluarga dan kondisi lokasi.</p>'
 $('#go')&&on('#go',()=>{hide();mode(1)});$('#plan')&&on('#plan',()=>{hide();mode(2)});$('#front')&&on('#front',()=>{hide();mode(1);look(2)});on('#save',save)
 all('[data-k]').forEach(b=>b.onchange=async()=>{state[b.dataset.k]=b.checked;await mode(1);if(panel)show(panel)})
}
lucide.createIcons();all('button[title]').forEach(b=>b.setAttribute('aria-label',b.title));mode(1)
