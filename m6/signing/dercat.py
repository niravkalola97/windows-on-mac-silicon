#!/usr/bin/env python3
"""Read a Windows security catalog (.cat). Reader only; shares no code with the writer (make-catalog.py)."""
import sys,collections
def parse(b,p=0,end=None):
    end=len(b) if end is None else end; out=[]
    while p<end:
        s=p; t=b[p]; p+=1
        if t&31==31: raise ValueError('high tag')
        n=b[p]; p+=1
        if n==0x80: raise ValueError('indefinite length')
        if n&128:
            k=n&127; n=int.from_bytes(b[p:p+k],'big')
            if n<128 or b[p]==0: raise ValueError('non-minimal length')
            p+=k
        if p+n>end: raise ValueError('overrun')
        out.append((t,b[p:p+n],parse(b,p,p+n) if t&32 else None,b[s:p+n])); p+=n
    return out
def oid(v):
    a=[]; c=0
    for x in v:
        c=c<<7|x&127
        if not x&128: a.append(c); c=0
    f=min(a[0]//40,2); return '.'.join(map(str,[f,a[0]-40*f]+a[1:]))
def show(n,d=0,out=sys.stdout,maxd=99):
    t,v,k,_=n; names={2:'INT',3:'BITS',4:'OCTETS',5:'NULL',6:'OID',12:'UTF8',19:'PRINTABLE',22:'IA5',23:'UTCTIME',24:'GENTIME',30:'BMP',48:'SEQ',49:'SET'}
    s=oid(v) if t==6 else v.decode('utf-16-be') if t==30 else v.decode() if t in(12,19,22,23,24) else v.hex() if k is None else f'({len(k)})'
    print('  '*d+names.get(t,hex(t)),s if len(s)<150 else s[:150]+f'... [{len(v)}]',file=out)
    if k and d<maxd:
        for c in k: show(c,d+1,out,maxd)
def ctl(b):
    r=parse(b); assert len(r)==1 and r[0][0]==48; r=r[0][2]; assert oid(r[0][1])=='1.2.840.113549.1.7.2'
    sd=r[1][2][0][2]; ci=sd[2][2]; assert oid(ci[0][1])=='1.3.6.1.4.1.311.10.1',oid(ci[0][1]); return sd,ci[1][2][0]
if __name__=='__main__':
    sd,c=ctl(open(sys.argv[1],'rb').read()); f=c[2]
    for i,x in enumerate(f):
        if x[0]==48 and i>=4 and x[2] and x[2][0][0]==48:
            print(f'MEMBERS ({len(x[2])})'); [show(m,1) for m in x[2][:int(sys.argv[2]) if len(sys.argv)>2 else 2]]
        else: show(x)
