"""Queries for the finite certificates, not the unrestricted search heuristic."""
from pathlib import Path
from array import array
from functools import lru_cache
import sys
from layout import Level,period

def line(i):
    w=100
    while i%10==0:
        i//=10
        w*=100
    return period(w)

class Board:
    def __init__(self,d):
        if d not in range(1,6):raise ValueError('depth must be in 1..5')
        self.n=10**(d-1)
        self.d=d
        self.total=100**d
        m=min(self.n,1000)
        folder=Path(__file__).resolve().parent
        self.tiles=(folder/'tiles.bin').read_bytes() if d==5 else None
        if d>=3:
            self.ids=array('I',(folder/f'd{d}.bin').read_bytes())
            if sys.byteorder!='little': self.ids.byteswap()
        else:
            self.ids=array('I',range(m*m))
        assert len(self.ids)==m*m
        self.inv=array('I',[0])*(m*m)
        for j,q in enumerate(self.ids):self.inv[q]=j

    def block(self,x,y):
        if self.d<5:return self.ids[self.n*y+x]
        q=1000*(y//10)+x//10
        return self.ids[q]*100+self.tiles[100*q+10*(y%10)+x%10]-1

    def find(self,b):
        if self.d<5:
            i=self.inv[b]
            return i%self.n,i//self.n
        i=self.inv[b//100]
        j=self.tiles.index(b%100+1,100*i,100*i+100)-100*i
        return 10*(i%1000)+j%10,10*(i//1000)+j//10

    @lru_cache(maxsize=256)
    def tile(self,x,y):
        # A 17-round halo with a spare line for classifying neighbouring sides.
        spans=[range(max(0,c-18),min(self.n,c+19)) for c in (x,y)]
        starts={(i,j):100*self.block(i,j) for j in spans[1] for i in spans[0]}
        lines=[{i:line(i) for i in range(r.start+1,r.stop)} for r in spans]
        m=Level(self.n,100,starts,lines).tile(x,y)
        return tuple(m[k] for k in range(100))

    def rank(self,x,y):
        if not (0<=x<self.n*10 and 0<=y<self.n*10):raise ValueError('outside grid')
        return self.block(x//10,y//10)*100+self.tile(x//10,y//10)[10*(y%10)+x%10]

    def encode(self,x,y):
        r=self.rank(x,y)
        return r^(r>>1)^(self.total//2)

    def decode(self,z):
        if not 0<=z<self.total:raise ValueError('outside label set')
        r=z^(self.total//2)
        shift=1
        while shift<r.bit_length():
            r^=r>>shift
            shift*=2
        x,y=self.find(r//100)
        k=self.tile(x,y).index(r%100)
        return 10*x+k%10,10*y+k//10
