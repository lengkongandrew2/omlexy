import bpy as B,math,random,os,json,struct,sys
from mathutils import Vector,Euler,noise
from pathlib import Path
from math import sin,cos,pi
root=Path(__file__).resolve().parents[1]; web=root/'Web'; res=root/'Unity/Assets/Resources'
B.ops.wm.read_factory_settings(use_empty=True);s=B.context.scene;random.seed(23);r=random.random
s.render.engine='CYCLES';s.cycles.samples=24;s.cycles.use_denoising=False;s.cycles.max_bounces=3;s.cycles.sample_clamp_indirect=2.0;s.cycles.transparent_max_bounces=5
s.render.resolution_x=1600;s.render.resolution_y=1000;s.render.resolution_percentage=100;s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=95
s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast'
world=B.data.worlds.new('Daylight');s.world=world;world.use_nodes=True
nt=world.node_tree;sky=nt.nodes.new('ShaderNodeTexSky');sky.sky_type='NISHITA';sky.sun_elevation=.72;sky.sun_rotation=2.3;sky.sun_disc=False;sky.air_density=1.25;sky.dust_density=.45
nt.links.new(sky.outputs[0],nt.nodes['Background'].inputs[0]);nt.nodes['Background'].inputs[1].default_value=.113
B.ops.object.light_add(type='SUN',location=(3,-4,7));sun=B.context.object;sun.data.energy=4.15;sun.data.angle=.095;sun.rotation_euler=(.61,.46,.22)
B.ops.object.camera_add(location=(7.35,-5.42,3.20));cam=B.context.object;s.camera=cam;cam.data.lens=40;cam.rotation_euler=(Vector((0,0,.27))-cam.location).to_track_quat('-Z','Y').to_euler()
mats={}
def mat(name,c,rough=.72,freq=0,bump=.004,metal=0):
 m=B.data.materials.new(name);m.use_nodes=True;m.diffuse_color=(*c,1);m.roughness=rough;m.metallic=metal;mats[name]=m
 t=m.node_tree;p=t.nodes.get('Principled BSDF');p.inputs['Roughness'].default_value=rough;p.inputs['Base Color'].default_value=(*c,1);p.inputs['Metallic'].default_value=metal
 if freq:
  def node(n):return t.nodes.new('ShaderNode'+n)
  q=node('TexNoise');q.inputs['Scale'].default_value=freq;q.inputs['Detail'].default_value=5;q.inputs['Roughness'].default_value=.68;t.links.new(node('TexCoord').outputs['Object'],q.inputs[0])
  u=node('ValToRGB');a,b=u.color_ramp.elements;a.position=.28;b.position=.73;a.color=(*(v*.35 for v in c),1);b.color=(*(min(1,v*1.75) for v in c),1);t.links.new(q.outputs[0],u.inputs[0]);t.links.new(u.outputs[0],p.inputs[0])
  n=node('Bump');n.inputs['Distance'].default_value=bump;n.inputs['Strength'].default_value=.38;t.links.new(q.outputs[0],n.inputs['Height']);t.links.new(n.outputs[0],p.inputs['Normal'])
  f=node('Math');f.operation='MULTIPLY_ADD';f.inputs[1].default_value=.32;f.inputs[2].default_value=rough-.16;t.links.new(q.outputs[0],f.inputs[0]);t.links.new(f.outputs[0],p.inputs['Roughness'])
 if name in ['Leaf','Lime','White']:p.inputs['Subsurface Weight'].default_value=.07;p.inputs['Subsurface Scale'].default_value=.005
mat('Granite',(.112,.133,.13),.39,175,.0012);mat('Basalt',(.024,.027,.03),.21,144,.0005);mat('Ivory',(.67,.63,.53),.58,96,.001)
mat('White',(.96,.95,.89),.55);mat('Gold',(.92,.66,.27),.3,0,.001,.48);mat('Iron',(.017,.023,.022),.39,80,.0004,.52);mat('Concrete',(.41,.415,.38),.8,65);mat('Paver',(.56,.54,.48),.85,37);mat('Soil',(.065,.038,.021),.95,60,.018)
mat('Wood',(.29,.12,.04),.57,12,.003);mat('Lawn',(.115,.237,.046),.93,6,.032);mat('Leaf',(.038,.158,.033),.65);mat('Lime',(.178,.345,.044));mat('Fern',(.051,.24,.067));mat('Grass',(.18,.36,.041));mat('Hills',(.084,.218,.115),.92,.87,.12);mat('Far',(.18,.34,.32),.85,.72,.15)
group='Common';cols={}
def assign(o,m):
 if group not in cols:
  col=B.data.collections.new(group);s.collection.children.link(col);cols[group]=col
 for c in list(o.users_collection):c.objects.unlink(o)
 cols[group].objects.link(o);o.data.materials.append(mats[m]);return o
def geo(v,f,m,name):
 d=B.data.meshes.new(name);d.from_pydata(v,[],f);d.update();return assign(B.data.objects.new(name,d),m)
def bevel(o,w):
 if w:
  mod=o.modifiers.new('Edge','BEVEL');mod.width=w;mod.segments=3;mod.harden_normals=True
 return o
def box(x,y,z,w,d,h,m,b=.004):
 v=[(i*w/2,j*d/2,k*h/2) for k in [-1,1] for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]]
 o=geo(v,[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],m,m);o.location=x,y,z;return bevel(o,b)
box(0,0,-.045,4,5,.09,'Lawn')
for i in range(11):box(1.29,-2.213+i*.43,.018,.9,.418,.05,'Paver',.006)
for i in range(5):
 for j in range(3):box(-1.37+i*.46,-1.047-j*.383,.018,.451,.374,.05,'Paver',.005)
box(.77,-1.43,.018,.15,1.14,.05,'Paver')
for x in [-.98,.08]:
 box(x,-2.12,.205,.117,.275,.41,'Concrete',.009);box(x,-2.245,.607,.043,.038,.514,'Iron')
for j in range(4):box(-.45,-1.99-j*.087,.429,1.4,.078,.046,'Wood',.008)
for j in range(3):box(-.45,-2.218,.573+j*.113,1.4,.04,.097,'Wood',.007)
def rails(x,y,L,side=False,gate=False):
 def bar(t,z,w,h,d,m):box(x+(0 if side else t),y+(t if side else 0),z,d if side else w,w if side else d,h,m,.002 if w>.025 else 0)
 if not gate:bar(0,.08,L,.16,.17,'Concrete');bar(0,.174,L,.028,.194,'Paver')
 low=.094 if gate else .245
 for z in [low,.665]:bar(0,z,L,.024,.028,'Iron')
 n=math.ceil(L/.125)
 for i in range(1,n):bar(L*(i/n-.5),(low+.665)/2,.016,.665-low,.016,'Iron')
rails(0,2.4,3.8);rails(-.54625,-2.4,2.7075);rails(1.83625,-2.4,.1275)
for x in [-1.9,1.9]:rails(x,0,4.8,True)
for x,y in [(-.55,-2.4),(.8075,-2.4),(1.7725,-2.4),(.6,2.4),(-.6,2.4)]+[(x,y) for x in [-1.9,1.9] for y in [-2.4,-.8,.8,2.4]]:
 box(x,y,.345,.065,.065,.69,'Iron');box(x,y,.705,.079,.079,.03,'Iron')
group='Gate';rails(1.29,-2.4,.88,gate=True)
for x in [.86,1.72]:box(x,-2.4,.382,.026,.03,.59,'Iron')
box(.947,-2.428,.441,.115,.05,.019,'Iron')
fontpath='/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf'
font=B.data.fonts.load(fontpath) if os.path.isfile(fontpath) else B.data.fonts[0]
for i,(w,h,d,k,m,ink) in enumerate([(.78,.72,.14,.13,'Granite','White'),(.83,.85,.16,.15,'Basalt','Gold'),(.82,.61,.16,.10,'Ivory','Iron')]):
 group='ABC'[i]
 for y,name,born,passed in [(1.35,'Carolin Warouw','17 September 1928','10 December 2026'),(-.08,'Jusop Pojoh','9 February 1925','29 March 1996')]:
  box(-.39,y,.042,2.2,.8,.084,'Soil')
  for a in [-1,1]:box(-.39,y+a*.45,k/2,2.4,.10,k,m,.007);box(-.39+a*1.15,y,k/2,.1,.8,k,m,.007)
  box(-1.41,y,k+.042,.36,.97,.084,m,.009);box(-1.41,y,k+.1,.23,w+.05,.032,m)
  base=k+.116
  prof=[(-w/2,0),(w/2,0)]+([(w/2,h-.039),(w/2-.039,h),(-w/2+.039,h),(-w/2,h-.039)] if i==2 else [(t*w/2,h-(.09*t*t if not i else .15*sin(t*pi/2)**2)) for t in [1-j/20 for j in range(41)]])
  n=len(prof);v=[(a*d/2,b,c) for a in [-1,1] for b,c in prof];f=[tuple(reversed(range(n))),tuple(range(n,2*n))]+[(j,(j+1)%n,n+(j+1)%n,j+n) for j in range(n)]
  o=bevel(geo(v,f,m,'Nisan '+name),.009);o.location=(-1.41,y,base)
  for line,ht,sz in [(name,.665,.106),('Born  '+born,.425,.053),('Passed away  '+passed,.308,.053)]:
   cu=B.data.curves.new(line,'FONT');cu.body=line;cu.font=font;cu.align_x='CENTER';cu.align_y='CENTER';cu.size=sz;cu.space_character=1.025;cu.extrude=.0014;cu.bevel_depth=.00035;cu.resolution_u=5;cu.bevel_resolution=0
   o=assign(B.data.objects.new(line,cu),ink);o.location=(-1.41+d/2+.0015,y,base+h*ht);o.rotation_euler=(pi/2,0,pi/2)
   B.context.view_layer.update()
   if o.dimensions.y>w*.845:cu.size*=w*.845/o.dimensions.y
   print('Text size',line,cu.size,flush=True)
  box(-1.407+d/2,y,base+h*.539,.002,.16,.003,ink,0)
group='Plants';pack=json.load(open(web/'plants.json'));parts={}
def part(m):
 return parts.setdefault(m,([],[]))
def blade(x,y,z,h,w,t,b,m):
 v,f=part(m);j=len(v)
 for u,a in [(0,.1),(.39,1),(.78,.66),(1,.025)]:
  for sign in [-1,1]:v.append((x+cos(t)*u*b-sin(t)*w*a*sign,y+sin(t)*u*b+cos(t)*w*a*sign,z+h*(1.52*u-.52*u*u)+a*w*.22))
 for a in range(j,j+6,2):f.append((a,a+1,a+3,a+2))
def flower(x,y,z,w):
 for i in range(6):
  a=i*pi/3;v,f=part('White');j=len(v)
  for u,b in [(0,0),(.5,-.37),(.84,-.3),(1,0),(.84,.3),(.5,.37),(.53,0)]:v.append((x+w*(u*cos(a)-b*sin(a)),y+w*(u*sin(a)+b*cos(a)),z+w*(.39*u*u+abs(b)*.32)))
  for l in range(6):f.append((j+l,j+(l+1)%6,j+6))
 v,f=part('Gold');j=len(v);v.append((x,y,z+w*.18))
 for i in range(8):v.append((x+w*.19*cos(i*pi/4),y+w*.19*sin(i*pi/4),z+w*.06))
 for i in range(8):f.append((j,j+1+i,j+1+(i+1)%8))
def saveparts():
 for m,(v,f) in parts.items():geo(v,f,m,group+' '+m)
 parts.clear()
def shrub(x,y,z,h,kind):
 v,f=part('Leaf' if kind=='plant_1' else 'Fern');j=len(v);P,F=pack[kind];t=r()*6.28
 for i in range(0,len(P),3):
  a,c,b=P[i:i+3];v.append((x+h*(cos(t)*a+sin(t)*b),y+h*(sin(t)*a-cos(t)*b),z+h*c))
 f.extend((j+a,j+b,j+c) for a,b,c in zip(F[::3],F[1::3],F[2::3]))
for y in [1.35,-.08]:
 for i in range(8):
  for l in range(3):
   x=-1.105+i*.232;u=y+(l-1)*.237;shrub(x,u,.08,.20+r()*.06,'plant_1')
   for j in range(26):blade(x,u,.083,.07+r()*.134,.014+r()*.018,r()*6.28,.08+r()*.13,random.choice(['Lime','Leaf','Fern']))
   for j in range(7):
    a=x+(r()-.5)*.19;b=u+(r()-.5)*.19;z=.226+r()*.113;blade(a,b,.085,z-.085,.002,0,.003,'Leaf');flower(a,b,z,.023+r()*.027)
for i in range(14):
 x=-1.64+i*.18;shrub(x,2.125,.0,.27+r()*.16,'plant_1')
 for j in range(8):flower(x+r()*.15,2.11+r()*.09,.22+r()*.11,.039)
saveparts()
group='Meadow'
box(0,0,-.07,180,180,.11,'Lawn',0)
for i in range(65):
 x=r()*22-11;y=r()*22-11
 if abs(x)<3.8 and abs(y)<3.8 or x-y>1:continue
 shrub(x,y,-.025,.21+r()*.63,'plant_1')
saveparts()
group='Border'
for j in range(62):
 x,y=(-3.34+.24*sin(j),-4+j*.29) if j<30 else (-4+(j-30)*.26,3.51+.23*cos(j))
 h=.45+r()*.66
 for i in range(44):
  a=x+.6*r()-.3;b=y+.6*r()-.3;z=(.12+.87*r())*h
  for l in range(4):blade(a,b,z,.04+r()*.15,.027+r()*.04,1.57*l+r(),.1+r()*.13,random.choice(['Leaf','Fern','Lime','Leaf']))
  if i%4==0:flower(a,b,z+.15,.06)
 for l in range(15):blade(x,y,-.018,h*.84,.06,r()*6.28,.31,'Leaf')
saveparts()
group='Ridges' 
for j in range(3):
 v=[];f=[]
 for a in range(201):
  t=a*pi/100
  for i in range(25):
   d=11+15*j+i*.52;z=(1.7+j*2.6+1.25*sin(t*5+2*j)+1.0*sin(t*9+j)+2*noise.fractal(Vector((cos(t)*4,sin(t)*4,i*.12+j)),1.1,2,5))*sin(pi*i/24)-.05
   v.append((d*cos(t),d*sin(t),z))
   if i*a>0:
    n=len(v)-1;f.append((n-26,n-25,n,n-1))
 o=geo(v,f,'Hills' if j==0 else 'Far','Ridge')
 for p in o.data.polygons:p.use_smooth=True
B.context.view_layer.update()
dg=B.context.evaluated_depsgraph_get()
def export():
 with open(res/'Garden.bytes','wb') as dst:
  dst.write(b'OML1')
  for key,col in cols.items():
   buckets={}
   for ob in col.objects:
    obj=ob.evaluated_get(dg);d=obj.to_mesh();d.calc_loop_triangles();m=ob.data.materials[0];v,f=buckets.setdefault(m,([],[]));k=len(v)//3
    for vert in d.vertices:
     q=ob.matrix_world@vert.co;v.extend([q.x,q.z,-q.y])
    for tri in d.loop_triangles:f.extend(k+a for a in tri.vertices)
    obj.to_mesh_clear()
   for m,(v,f) in buckets.items():
    if not f:continue
    dst.write(struct.pack('<16s16s5fII',key.encode(),m.name.encode(),*m.diffuse_color[:3],m.roughness,m.metallic,len(v)//3,len(f)))
    dst.write(struct.pack('<%df'%len(v),*v));dst.write(struct.pack('<%dI'%len(f),*f))
 (web/'Garden.bytes').write_bytes((res/'Garden.bytes').read_bytes())
export()
group='Detail'
for i in range(73000):
 x=12*r()-6;y=12*r()-6;inside=abs(x)<2 and abs(y)<2.5
 if inside and (x>.82 or (x>-1.61 and (abs(y-1.35)<.51 or abs(y+.08)<.51 or y<-.84))):continue
 for j in range(3):blade(x,y,0 if inside else -.016,.018+r()*.052,.002+r()*.003,r()*6.28,.005+r()*.035,random.choice(['Grass','Lawn','Lime']))
saveparts()
def select(i,e):
 for a in 'ABC':cols[a].hide_render=cols[a].hide_viewport=a!=i
 cols['Ridges'].hide_render=cols['Ridges'].hide_viewport=not e
select('A',False)
B.ops.file.pack_all();B.ops.wm.save_as_mainfile(filepath=str(root/'Blender/Garden.blend'),compress=True)
for i in ("ABC" if "--all" in sys.argv else ""):
 for e in [0,1]:
  select(i,e);s.render.filepath=str(web/(i+str(e)+'.jpg'));B.ops.render.render(write_still=True)
