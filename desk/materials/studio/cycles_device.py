"""Select a Cycles device for a single background job. Never save user preferences.

From Studio: python -m cycles_device --probe
             python -m cycles_device -m scenes.studies.atlas.render ...
             python -m cycles_device composer/worker.py 5.2.6
"""
from contextlib import contextmanager
import json
import os
from pathlib import Path
import runpy
import sys

# Prefer the faster of the two measured backends on the Explorer workstation.
BACKENDS = ('CUDA', 'OPTIX', 'HIP', 'METAL', 'ONEAPI')
EVENT = 'CYCLES_DEVICE '


def requested(value=None):
    if value is None:
        value = os.environ.get('NOCTURNE_DEVICE') or ('CUDA' if os.environ.get('CABINET_CUDA') else 'AUTO')
    mode = str(value).strip().upper()
    if mode not in ('AUTO', 'GPU', 'CPU', *BACKENDS):
        raise ValueError('Unknown Cycles device. Choose AUTO, GPU, CPU or ' + ', '.join(BACKENDS))
    return mode


def choose(prefs, value=None):
    """Probe real device entries. A compiled backend alone is insufficient."""
    mode = requested(value)
    cpu = dict(backend='CPU', device='CPU')
    if mode == 'CPU':
        return cpu
    failures = []
    for backend in BACKENDS if mode in ('AUTO', 'GPU') else (mode,):
        try:
            prefs.compute_device_type = backend
            options = prefs.get_devices_for_type(backend)
            matching = [d for d in options if d.type == backend]
            if mode == 'AUTO' and backend == 'METAL':
                matching = [d for d in matching if 'paravirtual' not in d.name.lower()]
            if not matching:
                continue
            # One GPU, no CPU co-rendering. Prefer a non-display board if present.
            primary = min(matching, key=lambda d: '(Display)' in d.name)
            for device in options:
                device.use = device == primary
            if not prefs.has_active_device():
                continue
            return dict(backend=backend, device=primary.name)
        except (RuntimeError, ValueError, TypeError, AttributeError) as exc:
            failures.append(backend + ' ' + (str(exc) or type(exc).__name__).splitlines()[0][:130])
    if mode == 'AUTO':
        return {**cpu, 'reason': 'No active Cycles GPU found'}
    raise RuntimeError('No active Cycles device for ' + mode + '. Choose AUTO for CPU fallback. ' +
                       ' '.join(failures))


def virtual_mac():
    if sys.platform != 'darwin':
        return False
    import subprocess
    try:
        model = subprocess.check_output(['/usr/sbin/sysctl', '-n', 'hw.model'],
                                        text=True, timeout=3).strip()
    except (OSError, subprocess.SubprocessError):
        return False
    return model.startswith('VirtualMac')


def select(value=None):
    mode = requested(value)
    if mode == 'CPU':
        return dict(backend='CPU', device='CPU')
    # A virtual Mac can expose Metal for display without a usable Cycles GPU.
    # Avoid compiling kernels on it. Explicit backend requests stay explicit.
    if mode == 'AUTO' and virtual_mac():
        return dict(backend='CPU', device='CPU', reason='Virtual Mac')
    import bpy
    return choose(bpy.context.preferences.addons['cycles'].preferences, value)


def emit(result):
    print(EVENT + json.dumps(result, ensure_ascii=True), flush=True)


def apply(scene, selection):
    scene.cycles.device = 'CPU' if selection['backend'] == 'CPU' else 'GPU'
    # Keep the denoiser and compositor fixed across hardware comparisons.
    scene.cycles.denoiser = 'OPENIMAGEDENOISE'
    scene.cycles.denoising_use_gpu = False
    scene.render.compositor_device = 'CPU'


def _claim(path):
    """Return a live, exclusively locked descriptor, or None if in use."""
    import errno
    fd = os.open(path, os.O_CREAT | os.O_RDWR, 0o600)
    try:
        if os.name == 'nt':
            from msvcrt import locking, LK_NBLCK
            locking(fd, LK_NBLCK, 1)
        else:
            from fcntl import flock, LOCK_EX, LOCK_NB
            flock(fd, LOCK_EX | LOCK_NB)
    except OSError as exc:
        os.close(fd)
        if exc.errno not in (errno.EACCES, errno.EAGAIN, errno.EDEADLK):
            raise
        return None
    return fd


@contextmanager
def _gate(place):
    """Protect ticket assignment and collection, never a render or a wait."""
    import time
    while (fd := _claim(place/'queue.lock')) is None:
        time.sleep(.025)
    try:
        yield
    finally:
        os.close(fd)


def _line(place):
    # A previous owner may have crashed. Only an unlocked ticket is stale.
    active = []
    for path in sorted(place.glob('turn-*.wait')):
        if not path.stem[5:].isdecimal():
            continue
        stale = _claim(path)
        if stale is None:
            active.append(path)
        else:
            os.close(stale)
            path.unlink()
    return active


@contextmanager
def render_slot(folder=None):
    """Give each waiting frame a turn, including between frames of a batch.

    Job work directories and TEMP differ. Keep one queue per user and use
    OS locks for both live tickets and the actual GPU. A cancelled process
    loses both automatically. Old clients still respect the GPU lock.
    """
    import time
    place = Path(folder) if folder else Path(os.getenv('LOCALAPPDATA') or Path.home()/'.cache')/'Nocturne'/'Cycles'
    place.mkdir(parents=True, exist_ok=True)
    file = place/'render.lock'
    start = time.monotonic()
    gpu = turn = None
    try:
        with _gate(place):
            queue = _line(place)
            if not queue:
                gpu = _claim(file)
            if gpu is None:
                number = int(queue[-1].stem[5:])+1 if queue else 1
                path = place/('turn-%020d.wait' % number)
                turn = _claim(path)
                if turn is None:
                    raise RuntimeError('Could not reserve a place in the Cycles render queue')
        if turn is not None:
            print('CYCLES_SLOT Waiting for another Explorer render', flush=True)
            while gpu is None:
                time.sleep(.18)
                with _gate(place):
                    if _line(place)[0] == path:
                        gpu = _claim(file)
                        if gpu is not None:
                            os.close(turn)
                            turn = None
                            path.unlink()
            print('CYCLES_SLOT Acquired after %.1f s' % (time.monotonic()-start), flush=True)
        yield
    finally:
        if gpu is not None:
            os.close(gpu)
        if turn is not None:
            with _gate(place):
                os.close(turn)
                path.unlink()


_slot = None


def _begin(scene,*_):
    global _slot
    if _slot or scene.render.engine != 'CYCLES' or scene.cycles.device != 'GPU':
        return
    slot = render_slot()
    slot.__enter__()
    _slot = slot


def _end(*_):
    global _slot
    if _slot:
        held, _slot = _slot, None
        held.__exit__(None,None,None)


def _schedule():
    import bpy
    if not bpy.app.background:
        return
    handlers = bpy.app.handlers
    # Stay out of geometry checks and post-production. Holding the slot for
    # a whole Python session could block every other study for hours.
    for event, hook in ((handlers.render_pre,_begin),(handlers.render_complete,_end),
                        (handlers.render_cancel,_end)):
        if hook not in event:
            event.append(handlers.persistent(hook))


def configure(scene, value=None):
    selected = select(value)
    apply(scene, selected)
    _schedule()
    emit(selected)
    return selected


@contextmanager
def bind(value=None):
    """Select once per job and restore the caller's environment on exit."""
    import bpy
    if not bpy.app.background:
        raise RuntimeError('Use the Explorer launcher only with the background renderer')
    pinned = select(value)
    legacy = os.environ.pop('CABINET_CUDA', None)
    previous = os.environ.get('NOCTURNE_DEVICE')
    os.environ['NOCTURNE_DEVICE'] = pinned['backend']
    failures = []

    # Opening a .blend and loading factory settings can both clear preferences.
    # A persistent handler runs before Cycles builds the render session.
    @bpy.app.handlers.persistent
    def before_render(scene, *_):
        if scene.render.engine != 'CYCLES':
            return
        try:
            selected = select(pinned['backend'])
            if selected['device'] != pinned['device']:
                raise RuntimeError('The selected graphics card changed during this job')
            apply(scene, pinned)
            emit(pinned)
        except Exception as exc:
            # Blender logs handler exceptions but does not propagate them.
            failures.append(str(exc))

    handlers = bpy.app.handlers.render_init
    handlers.append(before_render)
    _schedule()
    try:
        yield pinned
    finally:
        _end()
        if before_render in handlers:
            handlers.remove(before_render)
        if legacy is not None:
            os.environ['CABINET_CUDA'] = legacy
        if previous is None:
            os.environ.pop('NOCTURNE_DEVICE', None)
        else:
            os.environ['NOCTURNE_DEVICE'] = previous
        if failures:
            raise RuntimeError(failures[0])


def launch(args):
    """Run a stock script or module without editing a frozen study's source."""
    if not args or args[0] in ('-h', '--help'):
        print(__doc__)
        return
    if args == ['--probe']:
        emit(select())
        return
    module = args[0] == '-m'
    if module:
        args = args[1:]
    if not args or args[0].startswith('-'):
        raise ValueError('Expected -m MODULE or a Python script path')
    if not module and not Path(args[0]).is_file():
        raise FileNotFoundError(args[0])
    sys.argv[:] = args
    with bind('CUDA' if '--cuda' in args else None):
        if module:
            runpy.run_module(args[0], run_name='__main__', alter_sys=True)
        else:
            script = Path(args[0]).resolve()
            sys.path.insert(0, str(script.parent))
            runpy.run_path(str(script), run_name='__main__')


if __name__ == '__main__':
    # A wrapped module can also import configure() directly. Both callers
    # must share the same render callbacks and the same slot.
    sys.modules.setdefault('cycles_device',sys.modules[__name__])
    launch(sys.argv[1:])
