#!/usr/bin/env python3
"""Check every package made by make-packages.py with tools that did not write it, then plant faults that must be caught.
All must carry our own certificates, except the spare interrupt driver package.
Usage: check-packages.py [PACKAGES_FOLDER]. Reads only; faults are planted in temporary copies."""
import collections,concurrent.futures as F,glob,hashlib,os,re,shutil,subprocess,sys,tempfile
W='/Users/mac/Documents/WinonMac/m6/'; D=W+'build/drivers/'; P=os.path.abspath(sys.argv[1] if len(sys.argv)>1 else W+'build/packages')+'/'
sys.path.insert(0,W+'signing'); import dercat as d
SIGN='/opt/homebrew/bin/osslsigncode'; SSL='/opt/homebrew/bin/openssl'; CERT=P+'certificates/'
HASHES=W+'Glass/tools/internal/driver/verify-catalog-hashes.py'; RSA=W+'Glass/integration/hardware/m2-pro/usb-bot/verify-inf-catalog.py'
KEYS=W+'signing/private/'; OWN=CERT+'WinonMac-Drivers.cer'; OWNHAL=CERT+'WinonMac-Interrupt-Driver.cer'; MSHAL=CERT+'OEM_HAL_Extension_Test_Cert_2017.cer'; SPARE='j804/aic-hal-microsoft-cert'
ENV=dict(os.environ,OSSLSIGNCODE=SIGN); T=tempfile.mkdtemp(prefix='winonmac-check-')
n=collections.Counter(); bad=[]
def ok(kind,good,what):
    n[kind]+=1
    if not good: bad.append(f'{kind}: {what}')
def run(*a): return subprocess.run(a,capture_output=True,text=True,env=ENV)
def pe(p): return open(p,'rb').read(2)==b'MZ'
def names(p):
    b=open(p,'rb').read(); t=b.decode('utf-16') if b[:2] in(b'\xff\xfe',b'\xfe\xff') else b.decode('utf-8-sig'); s=None; c=None; ship=set()
    for l in t.splitlines():
        l=l.split(';')[0].strip()
        if l.startswith('['): s=l.strip('[]').lower()
        elif s and s.startswith('sourcedisksfiles') and '=' in l: ship.add(l.split('=')[0].strip())
        elif re.match(r'catalogfile\b',l,re.I): c=l.split('=')[1].strip()
    return c,ship
# OpenSSL refuses Microsoft's test root (it has no "I am a CA" field), so the signature arithmetic is checked here directly.
def key(cer):
    k=d.parse(open(cer,'rb').read())[0][2][0][2]; spki=[x for x in k if x[2] and len(x[2])==2 and x[2][1][0]==3][-1]; q=d.parse(spki[2][1][1][1:])[0][2]
    return int.from_bytes(q[0][1],'big'),int.from_bytes(q[1][1],'big')
def rsa_ok(sig,msg,cer):
    m,e=key(cer); L=(m.bit_length()+7)//8; t=bytes.fromhex('3031300d060960864801650304020105000420')+hashlib.sha256(msg).digest()
    return len(sig)==L and pow(int.from_bytes(sig,'big'),e,m).to_bytes(L,'big')==b'\0\1'+b'\xff'*(L-3-len(t))+b'\0'+t
def cert_ok(cer,by):
    k=d.parse(open(cer,'rb').read())[0][2]; return rsa_ok(k[2][1][1:],k[0][3],by)
def table(b):
    o=int.from_bytes(b[60:64],'little')+24; s=o+(112 if b[o:o+2]==b'\x0b\x02' else 96)+32; at=int.from_bytes(b[s:s+4],'little'); return at,b[at+8:]
def signature(p,cer):
    """(signed by this certificate and nothing in the signed content changed, digest the signature vouches for)"""
    try:
        b=open(p,'rb').read(); x=table(b)[1] if b[:2]==b'MZ' else b; k=x[1]&127; end=2+k+int.from_bytes(x[2:2+k],'big'); sd=d.parse(x[:end])[0][2][1][2][0][2]
        body=sd[2][2][1][2][0]; si=sd[-1][2]; own=open(cer,'rb').read(); tbs=d.parse(own)[0][2][0][2]
        if len(si)!=1 or own not in [c[3] for c in sd[3][2]]: return False,None
        si=si[0][2]; at=si[3]; md=[a[2][1][2][0][1] for a in at[2] if d.oid(a[2][0][1])=='1.2.840.113549.1.9.4']
        good=at[0]==0xa0 and md==[hashlib.sha256(body[1]).digest()] and si[1][2][1][1]==tbs[1][1] and si[1][2][0][3]==tbs[3][3] and rsa_ok(si[5][1],b'\x31'+at[3][1:],cer)
        return good,body[2][1][2][1][1] if b[:2]==b'MZ' else None
    except(FileNotFoundError,ValueError,IndexError,TypeError,AssertionError,OverflowError): return False,None
def pe_ok(p,cer):
    o=run(SIGN,'verify','-ignore-cdp','-ignore-crl','-in',p).stdout; calc=re.search(r'Calculated message digest\s*:\s*([0-9A-F]+)',o); good,dg=signature(p,cer)
    return bool(calc) and good and dg==bytes.fromhex(calc[1]),bytes.fromhex(calc[1]) if calc else b''
def hashes(cat,*f): return run(sys.executable,'-I',HASHES,cat,*f).returncode==0
def rsa(cat,f,cer): return run(sys.executable,'-I',RSA,'--catalog',cat,'--member',f,'--expected-signer-cert',cer,'--allow-additional-members','--openssl',SSL).returncode==0
def same_code(src,new):      # all bytes before the signature, apart from the checksum and the pointer to the signature
    def core(p):
        b=bytearray(open(p,'rb').read()); at,_=table(b); b=b[:at] if at else b+bytes(-len(b)%8)
        o=int.from_bytes(b[60:64],'little')+24; q=o+(112 if b[o:o+2]==b'\x0b\x02' else 96)+32; b[o+64:o+68]=bytes(4); b[q:q+8]=bytes(8); return b
    return core(src)==core(new)
def at_date(p,cer,when):     # osslsigncode's full check, trusting only this certificate, as if today were that date
    x=run(SIGN,'verify','-CAfile',T+'/'+os.path.basename(cer)+'.pem','-ignore-cdp','-ignore-crl','-time',str(when),'-in',p); return x.returncode==0 and 'Signature verification: ok' in x.stdout
for c in(OWN,OWNHAL,MSHAL): run(SSL,'x509','-inform','DER','-in',c,'-out',T+'/'+os.path.basename(c)+'.pem')
def flip(p,at):
    b=bytearray(open(p,'rb').read()); b[at]^=1; open(p,'wb').write(b)
def one(inf):
    p=os.path.dirname(inf)+'/'; rel=os.path.relpath(p,P); src=D+('j804/aic-hal' if rel==SPARE else rel)+'/'; base=os.path.basename(inf); cat,ship=names(inf); hal='HalExt' in base
    cer=MSHAL if rel==SPARE else OWNHAL if hal else OWN; ours=rel!=SPARE
    files=[base]+sorted(ship); full=[p+f for f in files]; c=p+cat
    ok('package holds exactly the installer, its files and its catalog',set(os.listdir(p))==set(files)|{cat},rel)
    for f in files:
        ok('file has the same code as the built driver',same_code(src+f,p+f) if pe(p+f) else open(src+f,'rb').read()==open(p+f,'rb').read(),rel+'/'+f)
        if not pe(p+f): ok('project signature checker accepts installer or text file with its catalog',rsa(c,p+f,cer),rel+'/'+f)
    ok('project hash checker accepts the package',hashes(c,*full),rel); ok('catalog signature is right, by the expected certificate',signature(c,cer)[0],rel)
    want32,want20=set(),set()
    for f in files:
        b=open(p+f,'rb').read()
        if pe(p+f):
            good,dg=pe_ok(p+f,cer); ok('driver file signature is right, by the expected certificate',good,rel+'/'+f); want32.add(dg)
        else: want32.add(hashlib.sha256(b).digest()); want20.add(hashlib.sha1(b).digest())
    rows=d.ctl(open(c,'rb').read())[1][2][4][2]; tags=[r[2][0][1] for r in rows]; t32={t for t in tags if len(t)==32}; t20={t for t in tags if len(t)==20}
    ok('catalog lists these files and nothing else',t32==want32 and want20<=t20 and len(tags)==2*len(files) and len(t20)==len(files) and tags==sorted(tags),rel)
    q=tempfile.mkdtemp(dir=T)+'/'
    for f in files+[cat]: shutil.copy2(p+f,q+f)
    for f in files:      # one changed bit in any file must be noticed by both checkers
        st=os.stat(q+f); flip(q+f,os.path.getsize(p+f)//2 if not pe(p+f) else 0x1000 if os.path.getsize(p+f)>0x1400 else 0x400); os.utime(q+f,(st.st_atime,st.st_mtime))
        ok('planted: one changed bit in a file is caught',not hashes(q+cat,q+f) and not (pe_ok(q+f,cer)[0] if pe(p+f) else rsa(q+cat,q+f,cer)),rel+'/'+f); shutil.copy2(p+f,q+f)
    raw=open(c,'rb').read(); at=raw.index(sorted(t32)[0])+5; flip(q+cat,at); ok('planted: one changed bit in the catalog is caught',not signature(q+cat,cer)[0],rel)
    raw=bytearray(raw); raw[-100]^=1; open(q+cat,'wb').write(raw); ok('planted: one changed bit in the signature itself is caught',not signature(q+cat,cer)[0],rel)
    ok('planted: the wrong certificate is refused',not signature(c,OWN if hal else OWNHAL)[0],rel)
    for f in [cat]+[f for f in files if pe(p+f)]:
        if ours: ok('still valid on 9 January 2027 and in June 2036',at_date(p+f,cer,1799500000) and at_date(p+f,cer,2096000000),rel+'/'+f)
    return c,p+files[1],cer
infs=sorted(glob.glob(P+'**/*.inf',recursive=True))
with F.ThreadPoolExecutor(12) as x:
    r=list(x.map(one,infs)); w=list(x.map(lambda i:(not hashes(next(q[0] for q in r[i-1::-1]+r[::-1] if os.path.basename(q[0])!=os.path.basename(r[i][0])),r[i][1]),r[i][1]),range(len(r))))
ok('spare interrupt driver package is there',P+SPARE+'/HalExtAppleInterruptController.inf' in infs,'')
for g,f in w: ok("planted: another driver's catalog is refused",g,f)
for f in('j804/tso/AppleTso.sys','j804/cpufreq-pep/AppleCpuFreqPep.sys'):
    ok('file without installer: same as built, signature is right',same_code(D+f,P+f) and pe_ok(P+f,OWN)[0] and at_date(P+f,OWN,2096000000),f)
for c,by in((OWN,OWN),(OWNHAL,OWNHAL),(MSHAL,CERT+'OEM_Intermediate_Cert_2017.cer'),(CERT+'OEM_Intermediate_Cert_2017.cer',CERT+'OEM_Root_CA_2017.cer')): ok('certificate signed by itself or by the next one',os.path.exists(c) and cert_ok(c,by),c)
def facts(cer): return run(SSL,'x509','-inform','DER','-in',cer,'-noout','-text','-certopt','no_sigdump,no_pubkey').stdout
for c,name,use in((OWN,'WinonMac driver test certificate','Code Signing'),(OWNHAL,'WinonMac interrupt driver test certificate','Code Signing, 1.3.6.1.4.1.311.61.5.1, 1.3.6.1.4.1.311.76.5.20')):
    x=facts(c); ln=[l.strip() for l in x.splitlines()]; k=KEYS+os.path.basename(c)[:-4]+'.key.pem'
    ok('our certificate: plain name, cannot vouch for other certificates, right purpose','Subject: CN='+name in ln and 'CA:FALSE' in ln and 'Digital Signature' in ln and use in ln,c)
    ok('our certificate: valid before the earliest firmware clock and past 2036','Not Before: Jan  1 00:00:00 2020 GMT' in ln and 'Not After : Dec 31 23:59:59 2036 GMT' in ln,c)
    ok('private key belongs to the certificate, is 2048 bits, readable by you only',os.path.exists(k) and key(c)[0].bit_length()==2048 and run(SSL,'pkey','-in',k,'-pubout').stdout==run(SSL,'x509','-inform','DER','-in',c,'-noout','-pubkey').stdout and os.stat(k).st_mode&0o777==0o600 and os.stat(KEYS).st_mode&0o777==0o700,k)
leak=[f for f in glob.glob(P+'**/*',recursive=True) if os.path.isfile(f) and (f.endswith(('.pem','.pfx','.key')) or b'PRIVATE KEY' in open(f,'rb').read())]
ok('no private key among the packages',not leak,str(leak))
ok('planted: a wrong link in the certificate chain is refused',not cert_ok(MSHAL,CERT+'OEM_Root_CA_2017.cer'),'')
ok('number of packages: one for each installer file, plus the spare',len(infs)==len(glob.glob(D+'**/*.inf',recursive=True))+1,str(len(infs)))
shutil.rmtree(T)
for k,v in n.items(): print(f'{v-sum(b.startswith(k+":") for b in bad):4} of {v:4}  {k}')
print(*bad[:20],sep='\n'); sys.exit(bool(bad))
