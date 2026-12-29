"""Single-board, paced, read-only AegisLink PING benchmark."""
from pathlib import Path
import csv, datetime, ipaddress, statistics, sys, time

ROOT=Path(__file__).resolve().parent
if not (ROOT/'controller.py').is_file():
    sys.exit('Copy both files beside controller.py in your configured project.')
from controller import Link

def measure(link,path,seconds=15):
    led=link.command('PING')  # Exclude session setup
    with path.open('x',newline='') as stream:
        writer=csv.writer(stream)
        writer.writerow(['target_hz','slot','start_ms','result','elapsed_ms','transmissions','led','within_slot'])
        failures=0
        for rate in (2,5,10,20):
            print(f'Running {rate} PING/s for {seconds} s ...',flush=True)
            start=time.perf_counter()
            samples=[]
            missed=0
            for slot in range(rate*seconds):
                due=start+slot/rate
                time.sleep(max(0,due-time.perf_counter()))
                now=time.perf_counter()
                if now>=due+1/rate:
                    writer.writerow([rate,slot+1,'','SKIPPED','',0,'',''])
                    missed+=1
                    continue
                try:
                    value=link.command('PING')
                    result='ACK' if value==led else 'STATE_CHANGED'
                    failures=0
                except (TimeoutError,OSError):
                    value='?'
                    result='TIMEOUT'
                    failures+=1
                end=time.perf_counter()
                elapsed=round(1000*(end-now),3)
                writer.writerow([rate,slot+1,round(1000*(now-start),3),result,elapsed,
                                 link.attempts,value,int(end<=due+1/rate)])
                if result=='ACK':
                    samples.append(elapsed)
                if failures>=3 or result=='STATE_CHANGED':
                    print('Stopped early. Check Wi-Fi or another active controller.')
                    return False
            stream.flush()
            time.sleep(max(0,start+seconds-time.perf_counter()))
            p95=statistics.quantiles(samples,n=100,method='inclusive')[94] if len(samples)>1 else None
            print(f'ACK {len(samples)}/{rate*seconds-missed} sent | {missed} skipped | P95 {p95} ms')
    return True

def main():
    key=ROOT/'.link-key'
    if not key.is_file():
        sys.exit('Missing .link-key. Use the same folder as 03_LIVE.bat.')
    ip=ipaddress.IPv4Address(input('Own Pico IP: ').strip())
    if not any(ip in ipaddress.ip_network(net) for net in ('192.168.0.0/16','10.0.0.0/8','172.16.0.0/12')):
        sys.exit('Enter the LAN address of your own Pico.')
    folder=ROOT/'experiments'
    folder.mkdir(exist_ok=True)
    path=folder/datetime.datetime.now().strftime('load_%Y%m%d_%H%M%S.csv')
    link=Link(key.read_bytes().strip(),str(ip))
    try:
        if measure(link,path):
            print('Measurement complete.')
    except (TimeoutError,OSError,ValueError) as error:
        print('Check IP, connection and project folder:',error)
    finally:
        link.sock.close()
        if path.exists():
            print('Results:',path)
if __name__=='__main__':
    main()
