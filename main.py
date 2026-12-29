import csv, datetime, ipaddress, queue, secrets, sys, threading, time
from pathlib import Path
import tkinter as tk
from tkinter import simpledialog, messagebox
from controller import Link

ROOT=Path(__file__).resolve().parent
NAVY='#101c30'
MINT='#64e4c2'
WHITE='#eff5ff'
MUTED='#b6c6dd'

def configure():
    import getpass
    ssid=input('2.4 GHz Wi-Fi name: ')
    pwd=getpass.getpass('Wi-Fi password (hidden): ')
    if not 1<=len(ssid.encode())<=32 or not 8<=len(pwd.encode())<=63:
        raise SystemExit('Use a WPA personal network with a name of 1-32 bytes and password of 8-63 bytes.')
    keyfile=ROOT/'.link-key'
    if not keyfile.exists():
        keyfile.write_text(secrets.token_hex(32),encoding='ascii')
    key=keyfile.read_text().strip()
    if len(key)!=64 or not all(c in '0123456789abcdef' for c in key):
        raise SystemExit('Invalid local key file.')
    def literal(s):
        return '"'+''.join('\\%03o'%b for b in s.encode())+'"'
    header=ROOT/'firmware/AegisLink/secrets.h'
    header.write_text('#pragma once\n'+''.join('const char '+name+'[] = '+literal(val)+';\n'
        for name,val in [('WIFI_NAME',ssid),('WIFI_PASSWORD',pwd),('LINK_KEY',key)]),encoding='ascii')
    print('Configuration saved locally. Keep secrets.h and .link-key private. Open firmware/AegisLink/AegisLink.ino.')

class Dashboard:
    def __init__(self,root,link):
        self.root,self.link=root,link
        self.jobs=queue.PriorityQueue(maxsize=5)
        self.results=queue.Queue()
        self.serial=0
        self.busy=threading.Event()
        self.mode='SIMULATION' if link.sim else 'PICO 2 W'
        folder=ROOT/'experiments'
        folder.mkdir(exist_ok=True)
        self.path=folder/(('sim' if link.sim else 'pico')+time.strftime('_%Y%m%d_%H%M%S.csv'))
        self.path.write_text('local_time,mode,command,result,led,elapsed_ms,transmissions\n')
        root.title('AegisLink V2  /  LinkRescue')
        root.configure(bg=NAVY,padx=24,pady=20)
        def label(parent,s,size,color=WHITE):
            item=tk.Label(parent,text=s,font=('Segoe UI',size,'bold'),fg=color,bg=NAVY)
            item.pack(anchor='w')
            return item
        label(root,'AEGISLINK   /   '+self.mode,11,MINT)
        self.status=label(root,'Connecting…',23)
        self.metrics=label(root,'Waiting for a verified response',11,MUTED)
        bar=tk.Frame(root,bg=NAVY)
        bar.pack(fill='x',pady=18)
        def button(name,fn,color=MINT):
            tk.Button(bar,text=name,command=fn,bg=color,fg=NAVY,relief='flat',
                      font=('Segoe UI',10,'bold'),padx=14,pady=9).pack(side='left',padx=(0,8))
        for cmd in ('ON','OFF','PING'):
            button('LED '+cmd if cmd!='PING' else cmd,lambda c=cmd:self.submit(c))
        if link.sim:
            button('Lose 1 reply',lambda:self.submit('LOSS'),'#ffd595')
            button('Outage',lambda:self.submit('OUTAGE'),'#ffd595')
        label(root,'EVENT LOG    /    newest first',10,MUTED)
        self.log=tk.Text(root,width=71,height=13,bg='#081322',fg=WHITE,relief='flat',
                         font=('Consolas',10),padx=12,pady=10,state='disabled')
        self.log.pack(fill='both',expand=True,pady=8)
        label(root,'CSV   /   experiments/'+self.path.name,9,MUTED)
        threading.Thread(target=self.worker,daemon=True).start()
        self.poll()
        self.pulse()

    def submit(self,cmd):
        self.serial+=1
        try:
            self.jobs.put_nowait((2 if cmd=='PING' else 1,self.serial,cmd))
        except queue.Full:
            self.status.config(text='Queue full • try again')

    def pulse(self):
        if not self.busy.is_set() and self.jobs.empty():
            self.submit('PING')
        self.root.after(2500,self.pulse)

    def worker(self):
        while True:
            _,_,name=self.jobs.get()
            self.busy.set()
            start=time.monotonic()
            if name in ('LOSS','OUTAGE'):
                self.link.drop=1 if name=='LOSS' else 3
                self.link.delay=.12
            try:
                led=self.link.command('PING' if name in ('LOSS','OUTAGE') else name)
                result='ACK'
            except (TimeoutError,ValueError):
                result,led='TIMEOUT','?'
            self.link.delay=0
            self.results.put((datetime.datetime.now().isoformat(timespec='seconds'),self.mode,
                              name,result,led,round((time.monotonic()-start)*1000,2),self.link.attempts))
            self.busy.clear()

    def poll(self):
        while not self.results.empty():
            row=self.results.get()
            stamp,mode,cmd,status,led,ms,count=row
            ok=status=='ACK'
            self.status.config(text=('Connected   /   LED '+('ON' if led else 'OFF')) if ok else 'Offline   /   retrying',
                               fg=MINT if ok else '#ffd595')
            self.metrics.config(text=f'{cmd}     •     {ms} ms     •     {count} transmissions')
            self.log.config(state='normal')
            self.log.insert('1.0',f'{stamp[11:]}    {cmd:8}  {status:8}   LED {led}    {ms:8.2f} ms    TX {count}\n')
            self.log.delete('201.0','end')
            self.log.config(state='disabled')
            try:
                with self.path.open('a',newline='') as file:
                    csv.writer(file).writerow(row)
            except OSError:
                self.metrics.config(text='CSV unavailable. Close the open log in Excel.')
        self.root.after(80,self.poll)

if __name__=='__main__':
    if 'configure' in sys.argv:
        configure()
        sys.exit()
    app=tk.Tk()
    app.withdraw()
    if 'live' in sys.argv:
        try:
            key=(ROOT/'.link-key').read_bytes().strip()
            addr=simpledialog.askstring('AegisLink','Pico IP shown in Serial Monitor',parent=app)
            if not addr:
                sys.exit()
            ip=ipaddress.IPv4Address(addr.strip())
            if not ip.is_private or ip.is_multicast or ip.is_unspecified:
                raise ValueError('Enter the private LAN address of your Pico.')
            link=Link(key,str(ip))
        except (OSError,ValueError) as error:
            messagebox.showerror('Check configuration',str(error)+'\nRun 02_CONFIGURE first and verify the Pico IP.')
            sys.exit(1)
    else:
        link=Link(secrets.token_hex(32).encode())
        link.delay=.015
    Dashboard(app,link)
    app.deiconify()
    app.mainloop()
