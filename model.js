// Pembaca Taman.bin (TMN1) dan pilihan tampilan, dipakai versi GPU dan cadangan CPU.
// Koneksi yang terputus sesaat dicoba lagi sebelum dianggap gagal.
export async function retry(job,n=3){for(let i=1;;i++)try{return await job()}catch(e){if(i>=n)throw e;await new Promise(r=>setTimeout(r,500*i))}}
export async function unzip(url){
 const b=await retry(async()=>{const r=await fetch(url);if(!r.ok)throw Error(url+' '+r.status);return r.arrayBuffer()});const h=new Uint8Array(b,0,2)
 // Sebagian server sudah membuka gzip lewat Content-Encoding.
 return h[0]===31&&h[1]===139?new Response(new Blob([b]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer():b
}
export async function model(){
 const data=await unzip('./Taman.bin')
 if(new TextDecoder().decode(new Uint8Array(data,0,4))!=='TMN1')throw Error('Taman.bin')
 const len=new DataView(data).getUint32(4,true),head=JSON.parse(new TextDecoder().decode(new Uint8Array(data,8,len)));head.data=data;head.base=8+len
 return head
}
// Bagian tanpa tanda l tampil di kedua denah; tanpa tanda d tampil untuk semua nisan. Dari atas, tajuk pohon disembunyikan.
export const shown=(e,S)=>(!e.l||e.l===S.denah+1)&&(!e.d||e.d.includes('ABCD'[S.i]))&&!(S.view===1&&['Pohon','Ranting','Daun'].includes(e.g))
// Denah 2 memindahkan tiap makam secara utuh dan menggeser pintu ke tengah.
export function arrange(head,S,graves,gate){
 for(const w in graves){const g=graves[w],[x,z,a,b]=head.move[w],q=S.denah===1
 // Putar seperempat lingkaran di sekitar sumbu nisan, lalu letakkan.
 g.rotation.y=q?-Math.PI/2:0;g.position.set(q?x-b:0,0,q?z+a:0)}
 gate.position.x=1.74-(S.denah===1?head.gate:0);gate.rotation.y=S.gate?-Math.PI/2:0
}
