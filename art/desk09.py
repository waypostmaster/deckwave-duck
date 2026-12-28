"""Factory-startup Blender example. Saves into a new, explicitly named private directory."""
import bpy as b, math, sys
from mathutils import Vector
from pathlib import Path
if not b.app.background or b.data.filepath:raise RuntimeError('Run only in a fresh background Blender process')
a=sys.argv[sys.argv.index('--')+1:]
out=Path(a[0])
if not out.is_absolute() or out.exists(): raise ValueError("Supply an unused absolute output path")
out.mkdir(parents=True)
b.ops.wm.read_factory_settings(use_empty=True)
s=b.context.scene
s.render.engine='CYCLES'
s.cycles.device='CPU'
b.context.preferences.filepaths.file_preview_type='NONE'
s.cycles.samples=32 if len(a)<2 or int(a[1])>=90 else 10
s.cycles.max_bounces=5
s.cycles.use_denoising=True
s.render.resolution_x=1080;s.render.resolution_y=1080
s.render.resolution_percentage=int(a[1]) if len(a)>1 else 100
s.render.image_settings.file_format='PNG'
s.render.threads_mode='FIXED';s.render.threads=5
s.view_settings.view_transform='AgX'
s.view_settings.look='AgX - Medium High Contrast'
s.world=b.data.worlds.new('Night shift')
s.world.color=(.004,.011,.014)
s.unit_settings.system='METRIC';s.unit_settings.scale_length=.05
pi=math.pi
X=(0,pi/2,0);Y=(pi/2,0,0)
def mat(name,c,m=0,r=.32,glow=0):
 z=b.data.materials.new(name);z.diffuse_color=(*c,1)
 sh=z.node_tree.nodes.get('Principled BSDF')
 for key,v in [('Base Color',(*c,1)),('Metallic',m),('Roughness',r)]:sh.inputs[key].default_value=v
 if glow:
  sh.inputs['Emission Color'].default_value=(*c,1);sh.inputs['Emission Strength'].default_value=glow
 return z
def shade(o,material,bevel=0):
 o.data.materials.append(material)
 if bevel:
  mod=o.modifiers.new('Rolled edge','BEVEL');mod.width=bevel;mod.segments=6
  mod.harden_normals=True
  o.modifiers.new('Face normals','WEIGHTED_NORMAL')
 return o
def orb(name,p,rad,m,rot=(0,0,0)):
 b.ops.mesh.primitive_uv_sphere_add(segments=72,ring_count=48,location=p,rotation=rot)
 o=b.context.object;o.name=name;o.scale=rad
 for f in o.data.polygons:f.use_smooth=True
 return shade(o,m)
def block(name,p,dims,m,bevel=.02,rot=(0,0,0)):
 b.ops.mesh.primitive_cube_add(size=1,location=p,rotation=rot)
 o=b.context.object;o.name=name;o.dimensions=dims
 b.ops.object.transform_apply(location=False,rotation=False,scale=True)
 return shade(o,m,bevel)
def disk(name,p,r,h,m,rot=(0,0,0),bevel=.012):
 b.ops.mesh.primitive_cylinder_add(vertices=96,radius=r,depth=h,location=p,rotation=rot)
 o=b.context.object;o.name=name
 for f in o.data.polygons:f.use_smooth=abs(f.normal.z)<.1
 return shade(o,m,bevel)
def ring(name,p,r,wire,m,rot=(0,0,0)):
 b.ops.mesh.primitive_torus_add(major_radius=r,minor_radius=wire,major_segments=96,minor_segments=12,location=p,rotation=rot)
 o=b.context.object;o.name=name
 for f in o.data.polygons:f.use_smooth=True
 return shade(o,m)
def cable(name,pts,width,m):
 c=b.data.curves.new(name,'CURVE');c.dimensions='3D';c.resolution_u=10;c.bevel_depth=width;c.bevel_resolution=4
 line=c.splines.new('BEZIER');line.bezier_points.add(len(pts)-1)
 for p,v in zip(line.bezier_points,pts):p.co=v;p.handle_left_type='AUTO';p.handle_right_type='AUTO'
 o=b.data.objects.new(name,c);b.context.collection.objects.link(o);return shade(o,m)
def typeface(string,pos,size,m,rot=Y):
 b.ops.object.text_add(location=pos,rotation=rot)
 o=b.context.object;o.name=string;o.data.body=string;o.data.align_x='CENTER';o.data.align_y='CENTER'
 o.data.size=size;o.data.extrude=.002;o.data.bevel_depth=.0007;o.data.space_character=1.12
 return shade(o,m)
ink=mat('Bakelite',(0.005,.012,.017),.36,.29)
brass=mat('Brushed brass',(.68,.34,.10),.9,.28)
bright=mat('Polished bevel',(.97,.61,.2),.85,.21)
deep=mat('Oxidised bronze',(.091,.042,.013),.65,.46)
petrol=mat('Deckwave enamel',(.008,.077,.082),.46,.23)
silk=mat('Ivory type',(.98,.8,.53),.16,.38)
glass=mat('Lens',(.001,.003,.005),.21,.095)
rubber=mat('Rubber',(.006,.011,.014),0,.53)
warm=mat('Amber indicator',(1,.28,.024),0,.24,3)
mint=mat('VU phosphor',(.14,.96,.75),0,.22,2)
red=mat('Live',(1,.026,.006),.1,.27,3.2)
ground=mat('Slate',(.009,.028,.037),.18,.36)
def enamel(name,color,kind):
 z=mat(name,color,.19,.26)
 nt=z.node_tree;new=nt.nodes.new;link=nt.links.new
 shader=nt.nodes.get('Principled BSDF');shader.location=(900,150)
 nt.nodes.get('Material Output').location=(1180,150)
 shader.inputs['Coat Weight'].default_value=.25
 geo=new('ShaderNodeTexCoord');geo.location=(-1350,240)
 xyz=new('ShaderNodeSeparateXYZ');xyz.location=(-1120,520);link(geo.outputs['Generated'],xyz.inputs[0])
 def mathnode(op,v,w,x,y):
  q=new('ShaderNodeMath');q.location=(x,y);q.operation=op
  for j,val in enumerate((v,w)):
   if isinstance(val,(int,float)):q.inputs[j].default_value=val
   else:link(val,q.inputs[j])
  return q.outputs[0]
 noise=new('ShaderNodeTexNoise');noise.location=(-1100,40);link(geo.outputs['Generated'],noise.inputs['Vector'])
 noise.inputs['Scale'].default_value=32;noise.inputs['Detail'].default_value=5
 fine=new('ShaderNodeTexNoise');fine.location=(-1100,-400);link(geo.outputs['Generated'],fine.inputs['Vector']);fine.inputs['Scale'].default_value=240
 bump=new('ShaderNodeBump');bump.location=(440,-380);bump.inputs['Strength'].default_value=.13;bump.inputs['Distance'].default_value=.0015
 link(fine.outputs[0],bump.inputs['Height']);link(bump.outputs[0],shader.inputs['Normal'])
 # A defined contact region modulated by noise, never global grunge.
 if kind=='press':
  side=mathnode('SUBTRACT',1,xyz.outputs['Y'],-880,560)
  field=mathnode('MULTIPLY',side,1.75,-680,550);threshold=2.15
 else:
  side=mathnode('SUBTRACT',1,xyz.outputs['Y'],-880,560)
  field=mathnode('MULTIPLY',side,1.85,-680,550);threshold=2.245
 score=mathnode('ADD',field,noise.outputs[0],-470,420)
 cut=mathnode('GREATER_THAN',score,threshold,-260,400)
 strength=mathnode('MULTIPLY',cut,1,-60,400)
 strength.node.name='Years';strength.node.label='Service wear  0 – 1'
 for n,(key,start,end) in enumerate([('Base Color',color,(.42,.182,.048)),('Metallic',.16,.91),('Roughness',.29,.41)]):
  mix=new('ShaderNodeMixRGB');mix.location=(320,520-n*238)
  for j,v in enumerate((start,end),1):mix.inputs[j].default_value=(*(v if type(v)==tuple else (v,v,v)),1)
  link(strength,mix.inputs[0]);link(mix.outputs[0],shader.inputs[key])
 return z
yellow=(1,.498,.009)
shell=mat('Marigold',yellow,.20,.24)
wing=enamel('Wing grip',yellow,'wing')
bill=enamel('Press surface',(.98,.124,.009),'press')
# Rear tail and body
block('Worktop',(0,0,-.2),(1300,1300,.4),ground,.05)
for x in (-.85,.85):
 for y in (-.62,.62):disk('Foot',(x,y,.06),.18,.12,rubber)
block('Shadow joint',(0,0,.154),(2.63,2.12,.18),ink,.085)
block('Brass band',(0,0,.224),(2.69,2.17,.073),brass,.032)
block('Receiver',(0,0,.465),(2.74,2.2,.46),petrol,.123)
block('Faceplate',(0,-1.094,.443),(2.30,.047,.291),brass,.021)
block('Insert',(0,-1.122,.443),(2.235,.021,.244),ink,.01)
typeface('TALKBACK   /   09',(-.38,-1.135,.446),.115,silk)
for j in range(8):
 x=.37+j*.083
 block('Channel '+str(j+1),(x,-1.139,.446),(.049,.016,.115),mint if j<5 else warm if j<7 else red,.007)
for x in (-1.055,1.055):disk('Screw',(x,-1.139,.445),.027,.01,bright,Y,.003)
disk('Flange',(0,0,.71),.985,.084,deep);disk('Edge',(0,0,.775),.945,.07,brass)
ring('Gasket',(0,0,.812),.84,.033,rubber)
orb('Breast',(0,.05,1.43),(1.03,1.24,.77),shell)
orb('Tail',(0,1.056,1.57),(.59,.61,.334),shell,(.59,0,0))
disk('Collar',(0,-.29,2.017),.733,.153,ink)
ring('Collar trim',(0,-.29,2.043),.742,.043,brass)
orb('Head',(0,-.28,2.663),(.943,.908,.871),shell)
orb('Lower bill',(0,-1.25,2.349),(.564,.624,.126),mat('Burnt orange',(.76,.091,.004),.23,.28),(.045,0,0))
orb('Key gap',(0,-1.276,2.409),(.596,.654,.088),ink)
orb('Press to talk',(0,-1.241,2.487),(.625,.731,.171),bill,(-.025,0,0))
for sign in (-1,1):
 orb('Nostril',(.172*sign,-1.446,2.644),(.033,.052,.009),deep,(.083,0,0))
 axis=Vector((.525*sign,-.83,.2)).normalized()
 p=Vector((.477*sign,-1.013,2.839))
 rot=axis.to_track_quat('Z','Y').to_euler()
 disk('Eye socket',p,.182,.082,deep,rot)
 ring('Eye bezel',p+axis*.047,.159,.016,bright,rot)
 orb('Black glass',p+axis*.055,(.151,.151,.085),glass,rot)
 # Pivot and hand-fitted brass grille
 orb('Wing gasket',(.893*sign,.172,1.478),(.231,.819,.486),deep,(.26,0,0))
 orb('Wing',(.932*sign,.172,1.478),(.244,.798,.461),wing,(.26,0,0))
 for j in range(3):
  orb('Vent',(sign*1.153,.28,1.407+.1*j),(.023,.195-.03*j,.023),deep,(.27,0,0))
 disk('Pivot seal',(sign*1.139,-.139,1.389),.175,.049,deep,X)
 disk('Pivot',(sign*1.175,-.139,1.389),.144,.053,brass,X)
 disk('Pivot pin',(sign*1.209,-.139,1.389),.081,.029,bright,X)
 block('Tool slot',(sign*1.226,-.139,1.389),(.009,.124,.019),deep,.003,(.85,0,0))
 # A loose washer scores two incomplete tracks on the outside of the pivot.
 for radius,t1,t2 in [(.185,2.36,4.06),(.201,2.58,3.58),(.194,3.66,4.19)]:
  marks=[]
  for k in range(21):
   t=t1+(t2-t1)*k/20
   y=-.139+radius*math.cos(t); z=1.389+radius*math.sin(t)
   dy=y-.172;dz=z-1.478
   x=.932+.244*math.sqrt(max(0,1-((dy*math.cos(.26)+dz*math.sin(.26))/.798)**2-((dz*math.cos(.26)-dy*math.sin(.26))/.461)**2))
   marks.append((sign*x,y,z))
  cable('Washer track',marks,.004,brass)
 # Headset
 for x,r,h,m in [(.923,.445,.191,rubber),(1.032,.401,.087,brass),(1.094,.371,.128,petrol),(1.171,.262,.028,deep),(1.19,.229,.024,ink)]:
  disk('Receiver pod',(x*sign,-.155,2.671),r,h,m,X,.019)
 ring('Ear rim',(sign*1.194,-.155,2.671),.241,.018,bright,X)
 for j in range(-3,4):
  h=(.191**2-(j*.052)**2)**.5
  block('Grille',(sign*1.208,-.155,2.671+.052*j),(.017,2*h,.020),brass,.007)
 for j in range(6):
  t=2*pi*j/6
  disk('Rivet',(sign*1.162,-.155+.317*math.cos(t),2.671+.317*math.sin(t)),.021,.013,bright,X,.004)
for y in (-.258,-.052):
 cable('Headband',[(1.044*math.cos(t*pi/16),y,2.84+.91*math.sin(t*pi/16)) for t in range(17)],.043,brass)
for j in range(-5,6):
 t=pi*.5+j*.093
 block('Leather pad',(1.043*math.cos(t),-.155,2.834+.918*math.sin(t)),(.098,.353,.136),rubber,.044,(0,t-pi/2,0))
# microphone and flex
cable('Boom',[(1.09,-.416,2.45),(1.1,-.976,2.2),(.89,-1.506,2.2),(.799,-1.74,2.40)],.036,brass)
orb('Mic',(.793,-1.767,2.432),(.139,.117,.176),rubber)
ring('Ring',(.793,-1.767,2.412),.125,.011,brass)
cable('Coiled lead',[(1.09,.08,2.412),(1.199,.193,2.10),(1.27,.49,1.697),(1.287,.55,1.04),(1.112,.57,.675)],.047,ink)
for j in range(3):
 disk('Jack',(1.112,.57,.687+.043*j),.08,.039,brass if j==0 else rubber)
def point(obj,p): obj.rotation_euler=(Vector(p)-obj.location).to_track_quat('-Z','Y').to_euler()
def light(name,p,energy,r,col,target=(0,0,1.9),height=0):
 b.ops.object.light_add(type='AREA',location=p);o=b.context.object;o.name=name
 o.data.energy=energy;o.data.color=col;o.data.shape='RECTANGLE';o.data.size=r;o.data.size_y=height or r;point(o,target)
light('Softbox',(-3,-4,6),630,3.2,(1,.86,.69),height=4.2)
light('Strip',(4,1.9,5),860,1.34,(.46,.85,1),height=4)
light('Skim',(-2.3,2.8,3.4),550,1.6,(1,.49,.17))
light('Fill',(3.2,-5,3.55),245,3,(.91,.97,1))
light('Pool',(-3,3,4),460,3,(.05,.6,.72),(-3,4,0))
b.ops.object.camera_add(location=(5.66,-8.78,4.95));cam=b.context.object;s.camera=cam
point(cam,(0,-.11,1.88));cam.data.lens=68;cam.data.clip_end=700
cam.data.dof.use_dof=True;cam.data.dof.focus_distance=(cam.location-Vector((.25,-.5,2))).length;cam.data.dof.aperture_fstop=1.3
s['Wear notes']='Press surface and Wing grip each have a Years value. Set both to zero and hide Washer track curves for the control.'
s['Desk']='09   /   one key, eight returns'
s.render.filepath='//Desk09.png'
b.ops.wm.save_as_mainfile(filepath=str(out/'Desk09.blend'))
s.render.filepath=str(out/'Desk09.png')
b.ops.render.render(write_still=True)
