#!/usr/bin/env python3
"""Rebuild parts of Microsoft's genuine catalogs with make-catalog.py's own functions and compare byte for byte."""
import glob,sys,importlib.util,collections
W='/Users/mac/Documents/WinonMac/m6/'; sys.path.insert(0,W+'signing')
import dercat as d
s=importlib.util.spec_from_file_location('m',W+'signing/make-catalog.py'); m=importlib.util.module_from_spec(s); s.loader.exec_module(m)
c=collections.Counter()
for f in sorted(glob.glob(W+'workspace/sdk-merged/Catalogs/*.cat')):
    sd,x=d.ctl(open(f,'rb').read()); k=x[2]
    def same(name,a,b): c[name,a==b]+=1
    same('usage',m.seq(m.oid(m.MS+'12.1.1')),k[0][3])
    rows=[]
    for r in k[4][2]:
        at=[]
        for a in r[2][1][2]:
            o=d.oid(a[2][0][1]); v=a[2][1][2][0]
            if o==m.MS+'2.1.4':
                pe=d.oid(v[2][0][2][0][1])==m.MS+'2.1.15'; dg=v[2][1][2][1][1]
                data=m.seq(m.oid(m.MS+'2.1.15'),m.PE_DATA) if pe else m.seq(m.oid(m.MS+'2.1.25'),m.LINK_EMPTY)
                n=m.attr(o,m.seq(data,m.seq(m.seq(m.oid('1.3.14.3.2.26'),m.NULL),m.tlv(4,dg)))); same('file digest entry '+('PE' if pe else 'plain'),n,a[3])
            elif o==m.MS+'12.2.1':
                q=v[2]; n=m.attr(o,m.namevalue(q[0][1].decode('utf-16-be'),int.from_bytes(q[1][1],'big'),q[2][1].decode('utf-16-le')[:-1])); same('name attribute',n,a[3])
            else: n=a[3]
            at.append(n)
        n=m.seq(m.tlv(4,r[2][0][1]),m.setof(*at)); same('member',n,r[3]); rows.append((r[2][0][1],n))
    same('member list',m.seq(*[n for _,n in sorted(rows,key=lambda r:r[0])]),k[4][3])
    e=k[5][2][0][2]; ex=[]
    for a in e:
        q=d.parse(a[2][1][1])[0][2]; ex.append(m.seq(m.oid(m.MS+'12.2.1'),m.tlv(4,m.namevalue(q[0][1].decode('utf-16-be'),int.from_bytes(q[1][1],'big'),q[2][1].decode('utf-16-le')[:-1]))))
    same('OSAttr extension',m.tlv(0xa0,m.seq(*ex)),k[5][3])
for (n,ok),v in sorted(c.items()): print(f'{"same" if ok else "DIFFERENT":10}{v:6}  {n}')
sys.exit(any(not ok for _,ok in c))
