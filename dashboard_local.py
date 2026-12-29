"""AegisLink browser dashboard. Loopback only. No third-party dependencies."""
from pathlib import Path
import csv,datetime,ipaddress,json,queue,re,secrets,sys,threading,time,webbrowser
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from collections import deque
ROOT=Path(__file__).resolve().parent
if not (ROOT/'controller.py').exists():
    sys.exit('Copy all dashboard files beside controller.py first.')
from controller import Link

class Meter(Link):
    def exchange(self,body,accept):
        self.exchanges+=1
        return super().exchange(body,accept)

class Session:
    def __init__(self,link,folder):
        self.link=link
        self.mode='Simulation' if link.sim else 'Pico 2 W'
        self.lock=threading.Lock()
        self.jobs=queue.Queue(1)
        self.events=deque(maxlen=60)
        self.total=self.acks=self.retries=0
        self.since=None
        folder.mkdir(exist_ok=True)
        self.file=folder/datetime.datetime.now().strftime(('demo' if link.sim else 'live')+'_dashboard_%Y%m%d_%H%M%S_%f.csv')
        self.file.write_text('time,mode,command,result,led,elapsed_ms,attempts,retries\n')
        self.error=''
    def record(self,cmd):
        link=self.link
        link.exchanges=0
        if link.sim:
            link.delay=.008
            if cmd in ('LOSS','OUTAGE'):
                link.drop=1 if cmd=='LOSS' else 3
                link.delay=.12
        start=time.monotonic()
        try:
            led=link.command(cmd if cmd in ('ON','OFF') else 'PING')
            status='ACK'
        except (TimeoutError,OSError,ValueError):
            led=None
            status='TIMEOUT'
        now=time.monotonic()
        retry=max(0,link.attempts-link.exchanges)
        row=dict(time=datetime.datetime.now().isoformat(timespec='milliseconds'),mode=self.mode,
                 command=cmd,result=status,led=led,ms=round((now-start)*1000,3),tx=link.attempts,retries=retry)
        with self.lock:
            self.total+=1
            self.retries+=retry
            if status=='ACK':
                self.acks+=1
                if self.since is None:self.since=now
            else:self.since=None
            self.events.append(row)
            try:
                with self.file.open('a',newline='') as f:csv.writer(f).writerow(row.values())
            except OSError:self.error='Log incomplete. Close any spreadsheet using the CSV.'
    def run(self):
        self.record('PING')
        while True:
            try:cmd=self.jobs.get(timeout=2.5)
            except queue.Empty:cmd='PING'
            self.record(cmd)
    def snapshot(self):
        with self.lock:
            return dict(mode=self.mode,events=list(self.events),total=self.total,acks=self.acks,
                        retries=self.retries,uptime=int(time.monotonic()-self.since) if self.since else 0,
                        error=self.error)

class Handler(BaseHTTPRequestHandler):
    def log_message(self,*args): pass
    def send(self,data,mime='application/json'):
        self.send_response(200)
        self.send_header('Content-Type',mime)
        self.send_header('Cache-Control','no-store')
        self.send_header('X-Frame-Options','DENY')
        self.send_header('Content-Length',str(len(data)))
        self.end_headers()
        self.wfile.write(data)
    def allowed(self):
        return self.headers.get('Host')==self.server.address and self.headers.get('X-Session')==self.server.token
    def do_GET(self):
        if self.path=='/' and self.headers.get('Host')==self.server.address:
            return self.send((ROOT/'panel.html').read_bytes(),'text/html; charset=utf-8')
        if not self.allowed():return self.send_error(403)
        s=self.server.state
        if self.path=='/state':return self.send(json.dumps(s.snapshot()).encode())
        if self.path=='/csv':
            with s.lock:raw=s.file.read_bytes()
            return self.send(raw,'text/csv')
        self.send_error(404)
    def do_POST(self):
        if not self.allowed() or self.headers.get('Origin')!='http://'+self.server.address:
            return self.send_error(403)
        s=self.server.state
        cmd=self.path[1:]
        if cmd not in (['ON','OFF','PING']+(['LOSS','OUTAGE'] if s.link.sim else [])):
            return self.send_error(400)
        try:s.jobs.put_nowait(cmd)
        except queue.Full:return self.send_error(409)
        self.send(b'{}')

def serve(link,folder):
    http=ThreadingHTTPServer(('127.0.0.1',0),Handler)
    http.address='127.0.0.1:'+str(http.server_port)
    http.token=secrets.token_urlsafe(24)
    http.state=Session(link,folder)
    threading.Thread(target=http.state.run,daemon=True).start()
    return http

if __name__=='__main__':
    addr=input('Pico IP or D for demo: ').strip()
    if addr.lower()=='d':
        link=Meter(secrets.token_bytes(32))
    else:
        try:ip=ipaddress.IPv4Address(addr)
        except ValueError:sys.exit('Invalid IPv4 address.')
        if not any(ip in ipaddress.ip_network(net) for net in ('192.168.0.0/16','10.0.0.0/8','172.16.0.0/12')):
            sys.exit('Use your private Pico address.')
        key=ROOT/'.link-key'
        if not key.exists() or not re.fullmatch(b'[0-9a-f]{64}',key.read_bytes().strip()):
            sys.exit('Use the configured project folder containing .link-key.')
        link=Meter(key.read_bytes().strip(),str(ip))
    server=serve(link,ROOT/'experiments')
    url='http://'+server.address+'/#'+server.token
    print('Local session only. Keep this URL private. Ctrl+C stops monitoring.\n'+url)
    print('Session log:',server.state.file)
    webbrowser.open(url)
    try:server.serve_forever()
    except KeyboardInterrupt:server.server_close()
