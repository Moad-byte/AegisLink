"""Stop-and-wait transport for one controller and one LED endpoint."""
import hmac, secrets, socket, time, re

def packet(key, body):
    data = body.encode('ascii')
    return data + b'|' + hmac.digest(key, data, 'sha256').hex().encode()

def verify(key, raw):
    body, _, mac = raw.rpartition(b'|')
    if not body or len(raw)>200 or not body.isascii():
        return None
    if hmac.compare_digest(packet(key,body.decode()),raw):
        return body.decode().split('|')

class Simulator:
    def __init__(self,key):
        self.key=key
        self.boot=secrets.token_hex(16)
        self.last=self.led=self.executions=0
        self.prev=self.ack=None

    def receive(self,raw):
        f=verify(self.key,raw)
        if not f:
            return
        if len(f)==2 and f[0]=='H' and len(f[1])==32:
            return packet(self.key,f'S|{f[1]}|{self.boot}|{self.last}')
        if raw==self.prev:
            return self.ack
        if len(f)!=4 or f[:2]!=['C',self.boot] or not re.fullmatch('[1-9][0-9]{0,8}',f[2]):
            return
        n,cmd=int(f[2]),f[3]
        if n<=self.last or cmd not in ('ON','OFF','PING'):
            return
        if cmd!='PING':
            self.led=int(cmd=='ON')
            self.executions+=1
        self.last,self.prev=n,raw
        self.ack=packet(self.key,f'A|{self.boot}|{n}|{cmd}|{self.led}')
        return self.ack

class Link:
    def __init__(self,key,ip=None,port=4210):
        self.key=key
        self.sim=None if ip else Simulator(key)
        self.sock=None
        if ip:
            self.sock=socket.socket(socket.AF_INET,socket.SOCK_DGRAM)
            self.sock.connect((ip,port))
        self.boot=None
        self.drop=0
        self.delay=0
        self.attempts=0

    def exchange(self,body,accept):
        data=packet(self.key,body)
        for timeout in (.35,.55,.85):
            self.attempts+=1
            try:
                if self.sim:
                    raw=self.sim.receive(data)
                    time.sleep(self.delay)
                    if self.drop:
                        self.drop-=1
                        continue
                    fields=verify(self.key,raw or b'')
                    if fields and accept(fields):
                        return fields
                else:
                    self.sock.send(data)
                    end=time.monotonic()+timeout
                    while time.monotonic()<end:
                        self.sock.settimeout(max(.001,end-time.monotonic()))
                        fields=verify(self.key,self.sock.recv(512))
                        if fields and accept(fields):
                            return fields
            except OSError:
                continue
        self.boot=None
        raise TimeoutError('No verified reply')

    def command(self,cmd):
        self.attempts=0
        if self.boot is None:
            nonce=secrets.token_hex(16)
            fields=self.exchange('H|'+nonce,lambda f: len(f)==4 and f[:2]==['S',nonce]
                and re.fullmatch('[0-9a-f]{32}',f[2]) and re.fullmatch('[0-9]{1,9}',f[3]))
            self.boot,self.n=fields[2],max(getattr(self,"n",0),int(fields[3]))
        self.n+=1
        if self.n>999999999:
            raise ValueError('Restart board to renew session')
        tail=[self.boot,str(self.n),cmd]
        ack=self.exchange('C|'+'|'.join(tail),lambda f: len(f)==5 and f[:4]==['A']+tail and f[4] in ('0','1'))
        return int(ack[4])
