"""Private adapter for derivatives of the first pressed-glass control."""
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import vessel_host as runner

if __name__=='__main__':
    # Frozen modules have already loaded. Resolve only additional T6 siblings
    # here, recording every locally loaded Python component in the receipt.
    sys.modules[runner.package].__path__.append(str(HERE))
    runner.host.SOURCE['formed_host.py']=runner.host.digest(__file__)
    original=runner.load
    def load(name):
        item=original(name)
        for key,obj in tuple(sys.modules.items()):
            if key.startswith(runner.package+'.') and getattr(obj,'__file__',None):
                path=Path(obj.__file__).resolve()
                if path.parent==HERE:
                    runner.host.SOURCE[path.name]=runner.host.digest(path)
        return item
    runner.load=load
    runner.main()
