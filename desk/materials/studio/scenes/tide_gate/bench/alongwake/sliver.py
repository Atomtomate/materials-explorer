"""One small CPU material sample of the crossing. No whole-harbour render."""
import json
from pathlib import Path
import sys
import reach
from reach import bpy, DOCS, REGION, HERE
from field import masks, meter, read

out = Path(sys.argv[2]).resolve()
assert out.drive.upper()=="D:"
mood = sys.argv[3]
variant = sys.argv[4]
samples = int(sys.argv[5]) if len(sys.argv)>5 else 32
s,water,pose = reach.build(mood,wet=True)
assert s.cycles.device=="CPU"
print("WORLD",s.world.cycles.sampling_method,s.world.cycles.sample_map_resolution)
if variant!="original":
    from scenes.tide_gate import alongwake
    assert Path(alongwake.__file__).resolve()==HERE/"alongwake.py"
    print("FIT",json.dumps(alongwake.build(s,pose)))
r,c = s.render,s.cycles
r.resolution_x,r.resolution_y,r.resolution_percentage = 1024,576,100
r.image_settings.file_format,r.image_settings.color_depth = "OPEN_EXR","32"
r.image_settings.color_mode,r.image_settings.exr_codec = "RGB","NONE"
r.use_border = r.use_crop_to_border = True
x0,y0,x1,y1 = REGION
r.border_min_x,r.border_max_x = x0/1024,x1/1024
r.border_min_y,r.border_max_y = (576-y1)/576,(576-y0)/576
r.compositor_device = "CPU"
c.samples,c.seed = samples,DOCS[mood]["seed"]
c.use_adaptive_sampling,c.use_denoising = False,False
c.max_bounces,c.diffuse_bounces,c.glossy_bounces,c.transmission_bounces = 6,2,3,5
c.transparent_max_bounces,c.volume_bounces,c.volume_biased = 10,1,False
c.sample_clamp_direct,c.sample_clamp_indirect = 0.,36.
path = out/(mood+"-"+variant+".exr")
r.filepath = str(path)
bpy.ops.render.render(write_still=True)
rows = masks(json.loads((out/"mask.json").read_text()))
result = meter(rows,read(path,REGION))
path.with_suffix(".json").write_text(json.dumps(result,indent=2))
print("RESULT",mood,variant,{k:v["mean"] for k,v in result.items()})
