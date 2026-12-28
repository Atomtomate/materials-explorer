"""CPU-only, colour-only Open Image Denoise comparison using Studio's Blender DLL."""
import ctypes as C
from pathlib import Path
import os
import sys

import numpy as np


class Denoiser:
    def __init__(self):
        dll = next(p for q in sys.path if (p:=Path(q)/"bpy"/"OpenImageDenoise.dll").is_file())
        self.directory = os.add_dll_directory(str(dll.parent))
        self.cpu = C.CDLL(str(dll.with_name("OpenImageDenoise_device_cpu.dll")))
        self.lib = C.CDLL(str(dll))
        void,ptr,num,text,size = None,C.c_void_p,C.c_int,C.c_char_p,C.c_size_t
        def api(name,ret,*args):
            f = getattr(self.lib,'oidn'+name)
            f.argtypes,f.restype = args,ret
            setattr(self,name,f)
        api('NewDevice',ptr,num)
        api('SetDeviceInt',void,ptr,text,num)
        api('GetDeviceInt',num,ptr,text)
        api('CommitDevice',void,ptr)
        api('GetDeviceError',num,ptr,C.POINTER(text))
        api('ReleaseDevice',void,ptr)
        api('NewFilter',ptr,ptr,text)
        api('SetSharedFilterImage',void,ptr,text,ptr,num,size,size,size,size,size)
        api('SetFilterBool',void,ptr,text,C.c_bool)
        api('CommitFilter',void,ptr)
        api('ExecuteFilter',void,ptr)
        api('ReleaseFilter',void,ptr)
        self.device = self.NewDevice(1)  # OIDN_DEVICE_TYPE_CPU
        self.check()
        self.SetDeviceInt(self.device,b'numThreads',3)
        self.CommitDevice(self.device)
        self.check()
        self.version = self.GetDeviceInt(self.device,b'version')
        self.check()

    def check(self):
        message = C.c_char_p()
        if self.GetDeviceError(self.device,C.byref(message)):
            raise RuntimeError(message.value)

    def __call__(self,rgb):
        h,w,c = rgb.shape
        assert c==3
        src = np.ascontiguousarray(rgb,dtype=np.float32)
        out = np.empty_like(src)
        f = self.NewFilter(self.device,b'RT')
        try:
            self.SetFilterBool(f,b'hdr',True)
            for name,array in ((b'color',src),(b'output',out)):
                self.SetSharedFilterImage(f,name,array.ctypes.data,3,w,h,0,0,0)
            self.CommitFilter(f)
            self.check()
            self.ExecuteFilter(f)
            self.check()
            assert np.isfinite(out).all()
        finally:
            self.ReleaseFilter(f)
        return out

    def close(self):
        self.ReleaseDevice(self.device)
        self.directory.close()
