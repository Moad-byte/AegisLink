import unittest, socket, threading
from controller import Link, Simulator, packet, verify

class Checks(unittest.TestCase):
    def setUp(self):
        self.key=b'a'*64
        self.link=Link(self.key)
        self.dev=self.link.sim
        self.link.command('PING')

    def test_led(self):
        self.assertEqual([self.link.command(c) for c in ('ON','PING','OFF')],[1,1,0])

    def test_lost_ack(self):
        self.link.drop=1
        self.assertEqual(self.link.command('ON'),1)
        self.assertEqual((self.dev.executions,self.link.attempts),(1,2))

    def test_outage(self):
        self.link.drop=3
        with self.assertRaises(TimeoutError):
            self.link.command('PING')
        self.assertEqual(self.link.command('ON'),1)

    def test_old_message(self):
        self.link.command('ON')
        old=self.dev.prev
        self.link.command('OFF')
        self.assertIsNone(self.dev.receive(old))
        self.assertEqual(self.dev.led,0)

    def test_modified_message(self):
        self.link.command('ON')
        self.assertIsNone(self.dev.receive(self.dev.prev.replace(b'ON',b'OFF')))
        self.assertIsNone(verify(self.key,self.dev.ack.replace(b'|1|',b'|0|')))

    def test_restart(self):
        old=self.dev.prev
        self.assertIsNone(Simulator(self.key).receive(old))

    def test_wrong_key(self):
        self.assertIsNone(verify(b'b'*64,self.dev.ack))

    def test_malformed(self):
        for raw in (b'',b'bad',b'X'*800,packet(self.key,'C|bad')):
            self.assertIsNone(self.dev.receive(raw))

    def test_udp_loopback(self):
        with socket.socket(socket.AF_INET,socket.SOCK_DGRAM) as server:
            server.bind(('127.0.0.1',0))
            server.settimeout(2)
            def respond():
                for _ in range(3):
                    msg,peer=server.recvfrom(512)
                    server.sendto(self.dev.receive(msg),peer)
            t=threading.Thread(target=respond,daemon=True)
            t.start()
            client=Link(self.key,'127.0.0.1',server.getsockname()[1])
            try:
                self.assertEqual(client.command('ON'),1)
                self.assertEqual(client.command('OFF'),0)
            finally:
                client.sock.close()
                t.join(3)
