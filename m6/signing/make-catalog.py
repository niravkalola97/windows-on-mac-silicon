#!/usr/bin/env python3
"""Make a Windows security catalog (.cat, version 2, SHA-256) from a .cdf recipe. No Windows, no virtual machine.

Usage: make-catalog.py RECIPE.cdf OUT.cat [--time YYMMDDHHMMSSZ] [--list-id HEX32]
Written from public facts: Microsoft's headers (mscat.h, wintrust.h), the MakeCat documentation, Microsoft's MIT-licensed
catalog writer in dotnet/arcade, and the layout of genuine catalogs. The result is unsigned; sign it with osslsigncode.
"""
import hashlib,os,struct,sys,time
def tlv(t,*v):
    b=b''.join(v); n=len(b)
    if n<128: return bytes([t,n])+b
    l=n.to_bytes((n.bit_length()+7)//8,'big'); return bytes([t,128|len(l)])+l+b
def oid(s):
    a=[int(x) for x in s.split('.')]; a=[a[0]*40+a[1]]+a[2:]; o=b''
    for x in a:
        p=bytes([x&127]); x>>=7
        while x: p=bytes([x&127|128])+p; x>>=7
        o+=p
    return tlv(6,o)
seq=lambda *v: tlv(48,*v)
setof=lambda *v: tlv(49,*sorted(v))
def integer(n): return tlv(2,n.to_bytes(n.bit_length()//8+1,'big'))
MS='1.3.6.1.4.1.311.'; NULL=b'\x05\0'
SHA256='2.16.840.1.101.3.4.2.1'
FLAT_MARK=b'\x82\0'      # member info for plain files, as in Microsoft's dotnet/arcade writer
PE_MARK=b'\x80\0'        # member info for .sys/.dll/.exe
LINK_EMPTY=bytes.fromhex('a2028000')                      # empty file link
PE_DATA=bytes.fromhex('300a030205a0a004a2028000')         # as in genuine catalogs
def pe_digest(b,alg):
    """Authenticode digest: leaves out the checksum, the certificate table entry and the certificate table."""
    pe=struct.unpack_from('<I',b,0x3c)[0]
    if b[pe:pe+4]!=b'PE\0\0': raise ValueError('not a PE file')
    opt=pe+24; magic=struct.unpack_from('<H',b,opt)[0]
    if magic not in (0x10b,0x20b): raise ValueError('unknown PE kind')
    dirs=opt+(96 if magic==0x10b else 112); cs=opt+64; sec=dirs+32
    off,size=struct.unpack_from('<II',b,sec) if struct.unpack_from('<I',b,dirs-4)[0]>4 else (0,0)
    end=off if size else len(b)
    if size and off+size!=len(b): raise ValueError('data after the signature')
    h=hashlib.new(alg); h.update(b[:cs]); h.update(b[cs+4:sec]); h.update(b[sec+8:end])
    if end%8: h.update(b'\0'*(8-end%8))                   # signing pads the file to 8 bytes
    return h.digest()
def attr(o,v): return seq(oid(o),tlv(49,v))
def namevalue(name,flags,text): return seq(tlv(30,name.encode('utf-16-be')),integer(flags),tlv(4,(text+'\0').encode('utf-16-le')))
def member(path):
    b=open(path,'rb').read(); pe=b[:2]==b'MZ'
    d1,d2=(pe_digest(b,'sha1'),pe_digest(b,'sha256')) if pe else (hashlib.sha1(b).digest(),hashlib.sha256(b).digest())
    info=attr(MS+'12.2.3',PE_MARK if pe else FLAT_MARK)
    data=seq(oid(MS+'2.1.15'),PE_DATA) if pe else seq(oid(MS+'2.1.25'),LINK_EMPTY)
    ind=attr(MS+'2.1.4',seq(data,seq(seq(oid(SHA256),NULL),tlv(4,d2))))
    return {d1:[info],d2:[info,ind]}
def read_recipe(path):
    head={}; files=[]; part=None
    for raw in open(path,encoding='utf-8-sig'):
        s=raw.strip()
        if not s or s[0]==';': continue
        if s[0]=='[': part=s.lower(); continue
        k,v=(x.strip() for x in s.split('=',1))
        if part=='[catalogheader]': head[k.lower()]=v
        elif part=='[catalogfiles]':
            if not k.startswith('<HASH>') or k.split('>',1)[1]=='' : raise ValueError('only <HASH> members are supported: '+s)
            files.append((k[6:],v))
        else: raise ValueError('text outside a section: '+s)
    known={'name','resultdir','publicversion','catalogversion','hashalgorithms','encodingtype'}
    attrs=[]
    for k,v in head.items():
        if k in known: continue
        if not k.startswith('catattr'): raise ValueError('unknown setting '+k)
        f,n,t=v.split(':',2); attrs.append((n,int(f,0),t))
    if head.get('catalogversion')!='2' or head.get('hashalgorithms','').upper()!='SHA256': raise ValueError('only version 2, SHA256')
    if int(head.get('encodingtype','0x00010001'),0)!=0x10001: raise ValueError('encoding type')
    return head,attrs,files
def build(recipe,when=None,list_id=None):
    head,attrs,files=read_recipe(recipe); base=os.path.dirname(os.path.abspath(recipe)); rows={}
    if not files: raise ValueError('no members')
    for tag,name in files:
        p=os.path.join(base,*name.replace('\\','/').split('/'))
        rows.update(member(p))
    body=seq(*[seq(tlv(4,k),setof(*rows[k])) for k in sorted(rows)])
    ext=tlv(0xa0,seq(*[seq(oid(MS+'12.2.1'),tlv(4,namevalue(*a))) for a in attrs])) if attrs else b''
    if list_id is None: list_id=hashlib.sha256(b''.join(sorted(rows))).digest()[:16]
    ctl=seq(seq(oid(MS+'12.1.1')),tlv(4,list_id),tlv(23,(when or time.strftime('%y%m%d%H%M%SZ',time.gmtime())).encode()),
            seq(oid(MS+'12.1.3'),NULL),body,ext)
    sd=seq(integer(1),tlv(49),seq(oid(MS+'10.1'),tlv(0xa0,ctl)),tlv(49))
    return seq(oid('1.2.840.113549.1.7.2'),tlv(0xa0,sd)),head,files
if __name__=='__main__':
    a=sys.argv[1:]; opt={}
    for o in ('--time','--list-id'):
        if o in a: i=a.index(o); opt[o]=a[i+1]; del a[i:i+2]
    if len(a)!=2: sys.exit(__doc__)
    cat,head,files=build(a[0],opt.get('--time'),bytes.fromhex(opt['--list-id']) if '--list-id' in opt else None)
    if os.path.basename(a[1]).lower()!=head['name'].lower(): sys.exit('the recipe names '+head['name'])
    open(a[1],'wb').write(cat); print(os.path.basename(a[1]),len(files),'files',len(cat),'bytes')
