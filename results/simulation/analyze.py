from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt
import numpy as np
import base64, os
os.chdir(Path(__file__).resolve().parent)
source='simulation_20261228_015928.csv'
data=pd.read_csv(source)
assert len(data)==120 and not data.isna().any().any()
profiles=[('Baseline',0,0,1,'ACK'),('20 ms delay',0,20,1,'ACK'),('One lost reply',1,10,2,'ACK'),('Three lost replies',3,10,3,'TIMEOUT')]
groups=[]
for name,lost,delay,count,result in profiles:
    d=data.query('lost_replies==@lost and delay_per_attempt_ms==@delay')
    assert sorted(d.trial)==list(range(1,31)) and d.result.eq(result).all() and d.transmissions.eq(count).all()
    groups.append(d.sort_values('trial'))
colors=['#00776e','#3366ac','#7550ab','#b45120']
plt.rcParams.update({'font.size':11,'text.color':'#18314a','axes.labelcolor':'#18314a','xtick.color':'#456077','ytick.color':'#456077','axes.spines.top':False,'axes.spines.right':False,'axes.spines.left':False,'axes.spines.bottom':False})
def save(fig,name,title,note):
    fig.text(.055,.93,title,fontsize=19,weight='bold')
    fig.text(.055,.865,note,fontsize=11)
    fig.subplots_adjust(top=.755,bottom=.14,left=.085,right=.95,wspace=.35,hspace=.76)
    fig.savefig(name+'.png',dpi=170,facecolor='white')
    plt.close(fig)
fig,ax=plt.subplots(2,2,figsize=(11,7))
rows=[]
for a,g,p,c in zip(ax.flat,groups,profiles,colors):
    x=g.elapsed_ms
    a.boxplot(x,vert=False,showfliers=False,widths=.4,patch_artist=True,boxprops=dict(facecolor=c+'25',edgecolor=c),medianprops=dict(color=c,lw=2))
    a.scatter(x,1+.11*np.sin(np.arange(30)*2.4),s=18,color=c,alpha=.67)
    a.set_yticks([]); a.grid(axis='x',alpha=.2)
    a.set_title(p[0]+'  /  '+p[-1],loc='left',weight='bold',color=c,fontsize=12)
    a.set_xlabel('Elapsed time (ms)')
    vals=[x.mean(),x.median(),x.std(),x.min(),x.quantile(.95),x.max()]
    rows.append('| '+p[0]+' | '+' | '.join(f'{v:.5f}' for v in vals)+' |')
save(fig,'timing','Elapsed time across 30 trials per profile','Each dot is one trial. Panels use independent scales. Orange measures time to timeout.')
fig,axes=plt.subplots(1,2,figsize=(11,5))
for ax,values,title,lim in zip(axes,[[g.result.eq('ACK').sum() for g in groups],[g.transmissions.sum()-len(g) for g in groups]],['Acknowledged trials','Additional transmissions'],[36,72]):
    for i,(v,c) in enumerate(zip(values,colors)):
        ax.barh(i,v,color=c,height=.5)
        ax.text(v+lim*.02,i,str(v)+('/30' if ax==axes[0] else ''),va='center',weight='bold')
    ax.set_xlim(0,lim); ax.set_ylim(3.5,-.5);ax.set_xticks([])
    ax.set_yticks(range(4),[p[0] for p in profiles] if ax==axes[0] else ['']*4)
    ax.tick_params(length=0);ax.set_title(title,loc='left',fontsize=13,weight='bold')
fig.text(.05,.91,'One retry recovered every single-loss trial',fontsize=18,weight='bold')
fig.text(.05,.83,'When all three replies were lost, each trial exhausted two retries without an ACK.')
fig.subplots_adjust(left=.21,right=.96,top=.69,bottom=.07)
fig.savefig('delivery.png',dpi=170);plt.close(fig)
report=f"""# AegisLink V2 | LinkRescue simulation

**30 of 30 single-loss trials received an acknowledgement on the second transmission.** When all three replies were discarded, every trial ended in a timeout. The controller respected its three-transmission limit in all 120 trials.

![Acknowledged trials and retry counts](delivery.png)

## Transmission budget

| Profile | Delay per attempt | ACKs | Timeouts | Total sends | Retries |
|---|---:|---:|---:|---:|---:|
| Baseline | 0 ms | 30/30 (100%) | 0 | 30 | 0 |
| 20 ms delay | 20 ms | 30/30 (100%) | 0 | 30 | 0 |
| One lost reply | 10 ms | 30/30 (100%) | 0 | 60 | 30 |
| Three lost replies | 10 ms | 0/30 (0%) | 30 | 90 | 60 |

Across the four deliberately balanced scenarios, 120 initial transmissions and 90 retries produced 210 sends. The mix was chosen for testing, so the pooled ACK rate cannot estimate reliability on a real network.

## Elapsed time in milliseconds

The first three rows measure time to ACK. The last row measures time until the controller declared a timeout. A missing reply leaves execution at the receiver unconfirmed.

| Profile | Mean | Median | Sample SD | Min | P95 | Max |
|---|---:|---:|---:|---:|---:|---:|
{chr(10).join(rows)}

![Elapsed time distributions with box plots](timing.png)

## Interpretation

The 20 ms delay profile and the single-loss profile both schedule 20 ms of total delay. The second uses two transmissions of 10 ms each. Their medians differ by 0.306 ms. This design cannot isolate the cost of retransmission from timer scheduling and processing overhead.

In the baseline, 0.040 ms was the longest observation, compared with a median of 0.009 ms. The median describes a typical run better than the mean here. The simulator skips real network waits. The 31.4675 ms timeout median reflects three simulated delays and local processing.

## Evidence limits and next measurement

This run measures simulated PING exchanges. It does not establish Wi-Fi latency, duplicate physical actuation, or time to reconnect. The CSV has no recovery timestamps. After flashing the Pico, record 30 steady-state PINGs separately from startup, verify the onboard LED against ON and OFF acknowledgements, and time the first confirmed response after restoring connectivity.

## Reproduce

The [original CSV]({source}) has 30 distinct trial IDs per profile, from 1 to 30, with no missing fields. The script verifies each outcome and transmission count. Sample SD uses n − 1. P95 uses linear interpolation at index 0.95 × (n − 1) in sorted data. Box edges show quartiles, the inner line shows the median and whiskers extend to observations within 1.5 interquartile ranges. Vertical offsets separate overlapping points.

Run `python -m pip install pandas matplotlib numpy` then `python analyze.py` in this directory. The script regenerates the Markdown and both figures. Source of all measurements is the linked CSV.
"""
Path('README.md').write_text(report,encoding='utf8')
