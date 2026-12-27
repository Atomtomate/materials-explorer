"""Compare Cycles devices on one saved room without changing user preferences.

Run from Studio, using the local renderer. Pass a packed room file and one or
more of CUDA CPU OPTIX. Each pass gets the same camera, samples and denoiser.
"""
from pathlib import Path
import time
start=time.perf_counter()
import os, json, sys, subprocess

args=sys.argv[1:]
if len(args)<2 or any(x not in ('CPU','CUDA','OPTIX') for x in args[1:]):
    raise SystemExit('Pass a local study .blend followed by CPU, CUDA or OPTIX')
work=Path(os.environ.get('STAR_GLASS_CACHE','.work/star-glass')).resolve()/'bench'
work.mkdir(parents=True,exist_ok=True)
os.environ['BLENDER_USER_RESOURCES']=str(work/'preferences')
os.environ['TEMP']=os.environ['TMP']=str(work)
import bpy

def stamp():
    return round(time.perf_counter()-start,3)

def smi():
    try:
        x=subprocess.run(['nvidia-smi','--query-gpu=name,utilization.gpu,memory.free,power.draw','--format=csv,noheader'],
                         capture_output=True,text=True,timeout=10)
        return x.stdout.strip()
    except (OSError,subprocess.TimeoutExpired):
        return None

loaded=stamp()
room=Path(args[0]).resolve()
assert room.is_file() and room.suffix=='.blend'
bpy.ops.wm.open_mainfile(filepath=str(room),use_scripts=False,load_ui=False)
scene=bpy.context.scene
assert scene['frameId'] and scene.render.engine=='CYCLES'
scene.render.use_persistent_data=False
scene.render.threads_mode='FIXED'
scene.render.threads=8
scene.cycles.use_denoising=True
scene.cycles.denoiser='OPENIMAGEDENOISE'
scene.cycles.denoising_use_gpu=False
scene.render.compositor_device='CPU'
scene.render.use_overwrite=True
w,h=scene.render.resolution_x,scene.render.resolution_y
profile={'frame':scene['frameId'],'geometry':scene['roomSHA256'],'version':bpy.app.version_string,
         'width':w,'height':h,'samples':scene.cycles.samples,'cpuThreads':scene.render.threads,
         'denoiser':scene.cycles.denoiser,'loadSec':stamp(),'importSec':loaded}
print('BENCH',profile,flush=True)
prefs=bpy.context.preferences.addons['cycles'].preferences
for n,mode in enumerate(args[1:]):
    before=smi()
    clock=time.perf_counter()
    if mode=='CPU':
        scene.cycles.device='CPU'
        hardware='CPU'
    else:
        prefs.compute_device_type=mode
        options=prefs.get_devices_for_type(mode)
        only=next((d for d in options if d.type==mode),None)
        if only is None:
            print('No available device for',mode,flush=True)
            continue
        for d in options:d.use=(d==only)
        assert [d.type for d in options if d.use]==[mode]
        assert prefs.has_active_device()
        hardware=only.name
        scene.cycles.device='GPU'
    setup=round(time.perf_counter()-clock,3)
    # Keep both the control and the expressive model when timing the same view.
    label='atelier-' if 'physicalRoom' in scene else ''
    name=label+scene['frameId']+'-'+str(w)+'-'+mode+'-'+str(n)
    out=work/(name+'.png')
    scene.render.filepath=str(out)
    print('DEVICE',mode,hardware,setup,before,flush=True)
    started=time.perf_counter()
    try:
        result=bpy.ops.render.render(write_still=True)
        assert 'FINISHED' in result and out.is_file() and out.stat().st_size>10000
        duration=round(time.perf_counter()-started,3)
        info=dict(profile,backend=mode,hardware=hardware,deviceSetupSec=setup,
                  renderSec=duration,firstFrameSec=round(profile['loadSec']+setup+duration,3),
                  before=before,after=smi(),order=n)
        print('RESULT '+json.dumps(info),flush=True)
        (work/(name+'.json')).write_text(json.dumps(info,indent=2)+'\n',encoding='utf-8')
    except Exception as e:
        print('FAILED',mode,type(e).__name__,e,flush=True)
        raise
