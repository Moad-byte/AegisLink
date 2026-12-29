import sys,time,csv,secrets,statistics
from pathlib import Path
folder=Path(__file__).resolve().parent
sys.path.insert(0,str(folder.parent))
from controller import Link
link=Link(secrets.token_bytes(32))
link.command('PING')
path=folder/time.strftime('simulation_%Y%m%d_%H%M%S.csv')
with path.open('w',newline='') as stream:
    out=csv.writer(stream)
    out.writerow(['trial','lost_replies','delay_per_attempt_ms','result','transmissions','elapsed_ms'])
    for loss,delay in [(0,0),(0,.02),(1,.01),(3,.01)]:
        times=[]
        success=0
        for i in range(30):
            link.delay,link.drop=delay,loss
            start=time.perf_counter()
            try:
                link.command('PING')
                result='ACK'
                success+=1
            except TimeoutError:
                result='TIMEOUT'
            elapsed=(time.perf_counter()-start)*1000
            times.append(elapsed)
            out.writerow([i+1,loss,delay*1000,result,link.attempts,round(elapsed,3)])
            if result=='TIMEOUT':
                link.delay=0
                link.command('PING')
        print(f'SIM  lost={loss}  delay={delay*1000:g} ms  ACK={success}/30  median={statistics.median(times):.2f} ms')
print(path)
