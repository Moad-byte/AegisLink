import subprocess, sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from controller import packet,Simulator
key=b'a'*64
device=Simulator(key)
device.boot='b'*32
msgs=[packet(key,'H|'+'c'*32)]
for n,cmd in [(1,'ON'),(1,'ON'),(1,'OFF'),(2,'OFF'),(1,'ON'),(3,'PING')]:
    msgs.append(packet(key,f'C|{device.boot}|{n}|{cmd}'))
msgs.append(msgs[-1].replace(b'PING',b'PONG'))
expected=[device.receive(m) or b'' for m in msgs]
actual=subprocess.check_output([sys.argv[1]],input=b'\n'.join(msgs)+b'\n').splitlines()
assert actual==expected
print('C++ and Python agree on all',len(msgs),'frames.')
