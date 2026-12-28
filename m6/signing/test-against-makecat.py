#!/usr/bin/env python3
"""Rebuild a genuine version 2 catalog made by Microsoft's makecat (osslsigncode tests/files/unsigned.cat), byte for byte.
unsigned.exe's fingerprints and marks come from make-catalog.py's own code; the six files we don't have give only their hashes."""
import sys,importlib.util
W='/Users/mac/Documents/WinonMac/m6/signing/'; sys.path.insert(0,W); import dercat as d
s=importlib.util.spec_from_file_location('m',W+'make-catalog.py'); m=importlib.util.module_from_spec(s); s.loader.exec_module(m)
raw=open(W+'reference/unsigned.cat','rb').read(); k=d.ctl(raw)[1][2]; rows={}; bad=0
def check(n,ok):
    global bad; bad+=not ok; print('ok  ' if ok else 'FAIL',n)
exe=open(W+'reference/unsigned.exe','rb').read(); mine=m.member(W+'reference/unsigned.exe'); d1,d2=(m.pe_digest(exe,a) for a in('sha1','sha256'))
genuine={r[2][0][1]:r for r in k[4][2]}
check('makecat lists our SHA-1 fingerprint of unsigned.exe',d1 in genuine); check('makecat lists our SHA-256 fingerprint of unsigned.exe',d2 in genuine)
check('20-byte entry for unsigned.exe is identical',m.seq(m.tlv(4,d1),m.setof(*mine[d1]))==genuine[d1][3])
for t,r in genuine.items():
    at=[]
    for a in r[2][1][2]:
        o=d.oid(a[2][0][1]); v=a[2][1][2][0]
        if o==m.MS+'12.2.3': at.append(m.attr(o,m.PE_MARK if t in(d1,d2) else a[2][1][1]))
        elif o==m.MS+'12.2.1':
            q=v[2]; f=int.from_bytes(q[1][1],'big'); at.append(m.attr(o,m.namevalue('File',f,q[2][1].decode('utf-16-le')[:-1])) if f&0x10000 else m.attr(o,m.seq(m.tlv(30,'File'.encode('utf-16-be')),m.integer(f),m.tlv(4,q[2][1]))))
        else:
            kind=d.oid(v[2][0][2][0][1]); flat=kind==m.MS+'2.1.25'      # makecat was asked for page hashes here; those bytes are taken over
            data=m.seq(m.oid(kind),m.LINK_EMPTY if flat else v[2][0][2][1][3])
            at.append(m.attr(o,m.seq(data,m.seq(m.seq(m.oid(m.SHA256),m.NULL),m.tlv(4,t)))))
    rows[t]=at
body=m.seq(*[m.seq(m.tlv(4,t),m.setof(*rows[t])) for t in sorted(rows)]); check('member list is identical',body==k[4][3])
ext=m.tlv(0xa0,m.seq(m.seq(m.oid(m.MS+'12.2.1'),m.tlv(4,m.namevalue('OSAttr',0x10010001,'2:6.0'))))); check('OSAttr is identical',ext==k[5][3])
ctl=m.seq(m.seq(m.oid(m.MS+'12.1.1')),m.tlv(4,k[1][1]),m.tlv(23,k[2][1]),m.seq(m.oid(m.MS+'12.1.3'),m.NULL),body,ext)
full=m.seq(m.oid('1.2.840.113549.1.7.2'),m.tlv(0xa0,m.seq(m.integer(1),m.tlv(49),m.seq(m.oid(m.MS+'10.1'),m.tlv(0xa0,ctl)),m.tlv(49))))
check(f'whole file: {len(full)} of {len(raw)} bytes identical',full==raw)
if full!=raw: i=next((n for n,(a,b) in enumerate(zip(full,raw)) if a!=b),None); print('first difference at',i,full[:40].hex(),raw[:40].hex())
sys.exit(bad!=0)
