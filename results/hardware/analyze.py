from pathlib import Path
import csv, statistics as st, os
import matplotlib.pyplot as plt
os.chdir(Path(__file__).resolve().parent)
def read(prefix):
    path, = Path('data').glob(prefix+'*.csv')
    return list(csv.DictReader(path.open()))
def stats(rows):
    x=[float(r['elapsed_ms']) for r in rows]
    return st.mean(x),st.median(x),st.quantiles(x,n=100,method='inclusive')[94],max(x)
data=read('load')
base=[r for r in read('pico_20261229_005432') if r['local_time']>'2026-12-29T00:57:50']
cmd=[r for r in read('pico_20261229_010512') if r['command']!='PING']
assert len(base)==72 and len(cmd)==102
assert all(r['result']=='ACK' and r['transmissions']=='1' for r in cmd+base)
assert all((r['command'],r['led'])==[('ON','1'),('OFF','0')][i%2] for i,r in enumerate(cmd))
assert len(data)==555 and all((r['result'],r['transmissions'],r['within_slot'])==('ACK','1','1') for r in data)
labels=[2,5,10,20]
values=[]
for h in labels:
    rows=[r for r in data if int(r['target_hz'])==h]
    assert [int(r['slot']) for r in rows]==list(range(1,h*15+1))
    values.append(stats(rows))
    print(h,values[-1])
print('Baseline',stats(base),'Commands',stats(cmd))
rec=read('pico_20261229_011241')
for i,r in enumerate(rec):
    if r['result']=='TIMEOUT' and rec[i-1]['result']=='ACK':
        j=next(j for j in range(i,len(rec)) if rec[j]['result']=='ACK')
        print(r['local_time'],rec[j]['local_time'],j-i,rec[i-1]['led'],rec[j]['led'])
print([r['outcome'] for r in read('security')])
fig,ax=plt.subplots(figsize=(10,4.8))
fig.subplots_adjust(left=.09,right=.98,bottom=.16,top=.76)
fig.text(.04,.90,'PING response time by request rate',fontsize=18,color='#152f45',weight='bold')
fig.text(.04,.82,'Pico 2 W   /   15 seconds per rate   /   555 of 555 replies within their scheduled intervals',color='#496378',fontsize=11)
for idx,name,color in [(1,'Median','#087f76'),(2,'95th percentile','#3251a4'),(3,'Maximum','#ac5015')]:
    y=[v[idx] for v in values]
    ax.plot(range(4),y,'o-',color=color,label=name,lw=2)
    for i,n in enumerate(y):
        ax.text(i+(-.13 if i==0 and idx==3 else .12 if i==0 and idx==2 else 0),n+(-2.4 if idx==1 else 1.0),f'{n:.2f}',ha='center',color=color)
ax.set_xticks(range(4),[f'{n} / s' for n in labels])
ax.set_ylabel('Round-trip time (ms)')
ax.set_ylim(0,35);ax.set_xlim(-.22,3.22)
ax.grid(axis='y',alpha=.18);ax.spines[:].set_visible(False)
ax.legend(loc='upper left',frameon=False)
fig.savefig('load.png',dpi=160)
