"""In a disposable background session, render the reopened model twice at the same seed."""
import bpy as b,sys,json
from pathlib import Path
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
s=b.context.scene
assert b.app.background and b.data.filepath and 'Wear notes' in s
out=Path(sys.argv[sys.argv.index('--')+1])
if not out.is_absolute() or out.exists():raise ValueError('Supply a fresh absolute output folder')
out.mkdir(parents=True)
s.render.resolution_percentage=50
s.cycles.samples=10
s.cycles.seed=113
s.cycles.use_denoising=False
s.cycles.device='CPU'
s.render.threads_mode='FIXED';s.render.threads=5
tracks=[o for o in s.objects if o.name.startswith('Washer track')]
assert len(tracks)==6 and sum(o.name.startswith('Channel ') for o in s.objects)==8
assert not b.data.libraries and not [i for i in b.data.images if i.source=='FILE' and i.filepath]
def grab(title):
 s.render.filepath=str(out/(title+'.png'))
 b.ops.render.render(write_still=True)
 im=b.data.images.load(s.render.filepath)
 width,height=im.size
 assert width==height==540
 return list(im.pixels[:])
a=grab('Service')
for key in ('Wing grip','Press surface'):
 gain=b.data.materials[key].node_tree.nodes['Years'].inputs[1]
 assert gain.default_value==1
 gain.default_value=0
for o in tracks:o.hide_render=True
c=grab('Factory')
def window(pt,w,h):
 pos=world_to_camera_view(s,s.camera,Vector(pt))
 x,y=round(pos.x*540),round(pos.y*540)
 assert 0<x-w<x+w<540 and 0<y-h<y+h<540
 ix=[4*(u+540*v) for v in range(y-h,y+h) for u in range(x-w,x+w)]
 changes=[max(abs(a[i+j]-c[i+j]) for j in (0,1,2))*255 for i in ix]
 return {'center_from_top':[x,540-y],'pixels':len(ix),'changed_over_12':sum(v>12 for v in changes),'mean_peak_delta':round(sum(changes)/len(changes),3)}
zones={'key':window((0,-1.94,2.52),43,15),'wing':window((1.035,-.53,1.28),25,24),
       'body':window((.32,-1.12,1.43),20,18),'label':window((-.38,-1.14,.445),30,8)}
print(zones)
assert all(zones[k]['changed_over_12']>15 for k in ('key','wing'))
assert all(zones[k]['mean_peak_delta']<1.5 for k in ('body','label'))
(out/'checks.json').write_text(json.dumps({'blender':b.app.version_string,'objects':len(s.objects),'seed':113,'samples':10,'regions':zones},indent=2),encoding='utf8')