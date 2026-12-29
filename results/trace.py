"""Regenerate the report figures and check source logs. Python standard library only."""
import csv
from pathlib import Path
from datetime import datetime
from statistics import median,quantiles
root=Path(__file__).resolve().parent
def read(pattern):
    path,=root.glob(pattern)
    with path.open(newline="") as f:
        return list(csv.DictReader(f))
def start(title,caption,h):
    global elements
    elements=[f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1100 {h}" width="1100" height="{h}" font-family="Arial,sans-serif"><rect width="100%" height="100%" fill="#081421" rx="16"/>']
    label(38,48,title,29,'#f1f7ff')
    label(38,82,caption,19)
def label(x,y,s,size=17,color='#afc6d9',anchor='start'):
    elements.append(f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" text-anchor="{anchor}">{s}</text>')
def line(x,y,u,v,c,w=1):
    elements.append(f'<path d="M{x:.1f} {y}L{u:.1f} {v}" stroke="{c}" stroke-width="{w}"/>')
def dot(x,y,c,r):
    elements.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{c}"/>')
def save(name):
    (root/name).write_text('\n'.join(elements+['</svg>']))
mint,amber='#63efd1','#ffc16a'
load=read('hardware/data/load*.csv')
assert len(load)==555 and all(r['result']=='ACK' and r['within_slot']=='1' and r['transmissions']=='1' for r in load)
start('Every PING in the load test','555 round trips   /   15 seconds per rate   /   one dot per reply   /   amber marks the slowest reply in each run',452)
for ms in range(0,31,5):
    y=378-ms*8
    line(82,y,1062,y,'#25384b')
    label(64,y+6,ms,16,anchor='end')
label(32,114,'ms')
for i,h in enumerate([2,5,10,20]):
    group=[r for r in load if int(r['target_hz'])==h]
    assert [int(r['slot']) for r in group]==list(range(1,15*h+1))
    vals=[float(r['elapsed_ms']) for r in group]
    x=82+i*245
    line(x,122,x,378,'#334659')
    label(x+122,417,f'{h} Hz   /   {len(group)} replies',18,mint,'middle')
    for j,v in enumerate(vals):
        dot(x+(j+.5)*245/len(vals),378-v*8,mint,2.4)
    dot(x+(vals.index(max(vals))+.5)*245/len(vals),378-max(vals)*8,amber,5)
    print(h,len(vals),sum(v>10 for v in vals),sum(v>20 for v in vals),median(vals),quantiles(vals,n=100,method='inclusive')[94],max(vals))
save('load-trace.svg')
rows=read('dashboard.csv')
assert len(rows)==259 and sum(r['result']=='ACK' for r in rows)==254
assert sum(int(r['retries']) for r in rows)==12
i=next(i for i,r in enumerate(rows) if r['result']=='TIMEOUT')
assert all(r['result']=='TIMEOUT' and r['retries']=='2' for r in rows[i:i+5])
assert rows[i+5]['result']=='ACK' and rows[i+5]['retries']=='2'
ts=lambda r:datetime.fromisoformat(r['time'])
gap=(ts(rows[i+5])-ts(rows[i])).total_seconds()
assert gap==20.708
start('When the board goes quiet','Browser session   /   exchange completion times relative to the first timeout',268)
line(58,161,1040,161,'#344e62',3)
for k,r in enumerate(rows[i-1:i+7]):
    dt=(ts(r)-ts(rows[i])).total_seconds()
    x=208+dt*33.2
    ok=r['result']=='ACK'
    c=mint if ok else amber
    dot(x,161,c,8)
    label(x,135,'ACK' if ok else 'Timeout',18,c,'middle')
    label(x,202,f'{dt:+.2f} s' if dt else '0 s',17,anchor='middle')
label(38,245,'Five unanswered checks over 20.708 seconds. The first verified reply reports OFF.',18,'#dae6f2')
save('outage.svg')
