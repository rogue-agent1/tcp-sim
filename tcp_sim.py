#!/usr/bin/env python3
"""TCP protocol simulator (3-way handshake, flow control, congestion) — zero-dep."""
import random

class TCPState:
    CLOSED="CLOSED"; LISTEN="LISTEN"; SYN_SENT="SYN_SENT"
    SYN_RCVD="SYN_RCVD"; ESTABLISHED="ESTABLISHED"
    FIN_WAIT1="FIN_WAIT1"; FIN_WAIT2="FIN_WAIT2"
    CLOSE_WAIT="CLOSE_WAIT"; LAST_ACK="LAST_ACK"; TIME_WAIT="TIME_WAIT"

class TCPConnection:
    def __init__(self, name):
        self.name=name; self.state=TCPState.CLOSED
        self.seq=random.randint(1000,9999); self.ack=0
        self.cwnd=1; self.ssthresh=16; self.log=[]
    def _log(self, msg): self.log.append(f"[{self.name}] {self.state}: {msg}")
    def connect(self, peer):
        self.state=TCPState.SYN_SENT; self._log(f"SYN seq={self.seq}")
        peer.state=TCPState.SYN_RCVD; peer.ack=self.seq+1
        peer._log(f"SYN-ACK seq={peer.seq} ack={peer.ack}")
        self.ack=peer.seq+1; self.seq+=1; self.state=TCPState.ESTABLISHED
        self._log(f"ACK seq={self.seq} ack={self.ack}")
        peer.state=TCPState.ESTABLISHED; peer._log("Connection established")
    def send(self, data_size, loss_rate=0.1):
        sent=0; window=self.cwnd
        while sent<data_size:
            chunk=min(window,data_size-sent)
            if random.random()<loss_rate:
                self._log(f"LOSS at seq={self.seq+sent} (cwnd={self.cwnd})")
                self.ssthresh=max(self.cwnd//2,1); self.cwnd=1
            else:
                sent+=chunk; self.cwnd=min(self.cwnd*2 if self.cwnd<self.ssthresh else self.cwnd+1,64)
                self._log(f"Sent {chunk}B (total={sent}, cwnd={self.cwnd})")
            window=self.cwnd
    def close(self, peer):
        self.state=TCPState.FIN_WAIT1; self._log("FIN")
        peer.state=TCPState.CLOSE_WAIT; peer._log("ACK (of FIN)")
        self.state=TCPState.FIN_WAIT2
        peer.state=TCPState.LAST_ACK; peer._log("FIN")
        self.state=TCPState.TIME_WAIT; self._log("ACK (of FIN)")
        peer.state=TCPState.CLOSED; self.state=TCPState.CLOSED

if __name__=="__main__":
    random.seed(42)
    client=TCPConnection("Client"); server=TCPConnection("Server")
    server.state=TCPState.LISTEN
    client.connect(server); client.send(20,loss_rate=0.15); client.close(server)
    print("=== Connection Log ===")
    for l in client.log+server.log: print(f"  {l}")
