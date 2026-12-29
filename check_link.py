"""AegisLink LED endpoint acceptance checks. Run with the dashboard closed."""
import csv, datetime, ipaddress, secrets, socket, sys
from pathlib import Path
ROOT=Path(__file__).resolve().parent
if not (ROOT/'controller.py').exists():
    sys.exit('Copy both files beside controller.py and 03_LIVE.bat, then retry.')
from controller import Link,packet,verify

def run(link,path):
    with path.open('x',newline='') as f:
        writer=csv.writer(f)
        writer.writerow(['check','outcome','observations'])
        def record(name,result,note):
            writer.writerow([name,result,note])
            f.flush()
            print(result,name,'-',note)
        def state(cmd,expected):
            actual=link.command(cmd)
            if actual!=expected:
                raise ValueError('Unexpected LED state after '+cmd)
        def inspect():
            nonce=secrets.token_hex(16)
            reply=link.exchange('H|'+nonce,lambda r:len(r)==4 and r[:2]==['S',nonce])
            return reply[2],int(reply[3])
        try:
            state('ON',1)
            old=packet(link.key,f'C|{link.boot}|{link.n}|ON')
            state('OFF',0)
            record('Valid ON and OFF','PASS','Verified LED states 1 then 0')
            for case in ['Modified command','Different test key','Stale ON','Invalid format']:
                prefix=f'C|{link.boot}|{link.n+1}|'
                raw={'Modified command':packet(link.key,prefix+'OFF').replace(b'|OFF|',b'|ON|'),
                     'Different test key':packet(secrets.token_bytes(32),prefix+'ON'),
                     'Stale ON':old,
                     'Invalid format':packet(link.key,prefix+'ON|EXTRA')}[case]
                for _ in range(3):
                    link.sock.send(raw)
                    link.sock.settimeout(.35)
                    try:
                        response=link.sock.recv(512)
                    except socket.timeout:
                        pass
                    else:
                        record(case,'REVIEW','Unexpected reply; verified='+str(bool(verify(link.key,response))))
                        return False
                    if inspect()!=(link.boot,link.n):
                        record(case,'REVIEW','Boot ID or sequence changed')
                        return False
                    state('PING',0)
                record(case,'CONSISTENT','3 silent probes, unchanged sequence and verified LED 0')
            state('ON',1)
            state('OFF',0)
            record('Final valid control','PASS','Verified LED states 1 then 0')
            return True
        except (OSError,ValueError) as e:
            record('Interrupted','INCONCLUSIVE',type(e).__name__+' - check connection and LED state')
            return False
        finally:
            try:
                link.command('OFF')
            except (OSError,ValueError):
                print('Check LED manually. Cleanup OFF unconfirmed.')

if __name__=='__main__':
    keyfile=ROOT/'.link-key'
    if not keyfile.exists():
        sys.exit('Missing .link-key. Use your existing configured project directory.')
    ip=ipaddress.IPv4Address(input('Own Pico IP: ').strip())
    if not any(ip in ipaddress.ip_network(net) for net in ('192.168.0.0/16','10.0.0.0/8','172.16.0.0/12')):
        sys.exit('Use your private Pico IPv4 address.')
    folder=ROOT/'experiments'
    folder.mkdir(exist_ok=True)
    path=folder/datetime.datetime.now().strftime('security_%Y%m%d_%H%M%S.csv')
    link=Link(keyfile.read_bytes().strip(),str(ip))
    try:
        ok=run(link,path)
        print('Results:',path)
        print('CONSISTENT = evidence of rejection; UDP delivery is unconfirmed.')
        sys.exit(0 if ok else 1)
    finally:
        link.sock.close()
