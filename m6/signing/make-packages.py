#!/usr/bin/env python3
"""Make ready-to-install driver packages: installer file, signed driver files, signed catalog, all signed with our own certificates
(make-certificates.sh). The interrupt driver is also made a second time with Microsoft's special test certificate, as a spare. Files only: no network, no virtual machine.
Reads build/drivers (never changes it), writes a new folder. Usage: make-packages.py [OUT_FOLDER]"""
import concurrent.futures as F,glob,importlib.util,os,re,shutil,subprocess,sys
W='/Users/mac/Documents/WinonMac/m6/'; D=W+'build/drivers/'; O=os.path.abspath(sys.argv[1] if len(sys.argv)>1 else W+'build/packages')
C=W+'workspace/build/deps/wdk-arm64-26100.6584/package/c/tools/certificates/'; SIGN='/opt/homebrew/bin/osslsigncode'; H=W+'signing/'
SPARE='j804/aic-hal-microsoft-cert'
s=importlib.util.spec_from_file_location('m',W+'signing/make-catalog.py'); m=importlib.util.module_from_spec(s); s.loader.exec_module(m)
NOINF=['j804/tso/AppleTso.sys','j804/cpufreq-pep/AppleCpuFreqPep.sys']   # installed as a service / power plug-in, no catalog needed
def text(p):
    b=open(p,'rb').read(); return b.decode('utf-16') if b[:2] in(b'\xff\xfe',b'\xfe\xff') else b.decode('utf-8-sig')
def inf_facts(p):
    sec={}; cur=None
    for l in text(p).splitlines():
        l=l.split(';')[0].strip()
        if l.startswith('['): cur=sec.setdefault(l.strip('[]').strip().lower(),[]); continue
        if l and cur is not None: cur.append(l)
    ships=[l.split('=')[0].strip() for k,v in sec.items() if k.startswith('sourcedisksfiles') for l in v]
    cat=[l.split('=',1)[1].strip() for l in sec['version'] if re.match(r'catalogfile\b',l,re.I)]
    if len(cat)!=1: raise SystemExit(p+': needs one CatalogFile line')
    copied=set()
    for v in sec.values():
        for l in v:
            if re.match(r'copyfiles\s*=',l,re.I):
                for t in l.split('=',1)[1].split(','):
                    t=t.strip()
                    copied|={t[1:]} if t.startswith('@') else {x.split(',')[0].strip() for x in sec[t.lower()]}
    if {x.lower() for x in copied}-{x.lower() for x in ships}: raise SystemExit(p+': copies files it does not list')
    return cat[0],ships
def sign(src,dst,who):      # replaces any signature that is already there
    a=[SIGN,'sign','-h','sha256']
    if who=='spare': a+=['-pkcs12',C+'OEM_HAL_Extension_Test_Cert_2017.pfx','-pass','','-ac',C+'OEM_Intermediate_Cert_2017.cer']
    else: a+=['-certs',H+'certificates/'+who+'.cer','-key',H+'private/'+who+'.key.pem']
    r=subprocess.run(a+['-in',src,'-out',dst],capture_output=True,text=True)
    if r.returncode: raise SystemExit('signing failed: '+src+r.stdout+r.stderr)
def package(job):
    inf,spare=job; rel=SPARE if spare else os.path.relpath(os.path.dirname(inf),D); src=os.path.dirname(inf)+'/'; out=O+'/'+rel+'/'; os.makedirs(out); base=os.path.basename(inf)
    cat,ships=inf_facts(inf); who='spare' if spare else 'WinonMac-Interrupt-Driver' if 'HalExt' in base else 'WinonMac-Drivers'; note=0
    shutil.copyfile(inf,out+base)
    for f in ships:
        if open(src+f,'rb').read(2)==b'MZ': sign(src+f,out+f,who); note+=1
        else: shutil.copyfile(src+f,out+f)
    rec='\n'.join(['[CatalogHeader]','Name='+cat,'ResultDir=.\\','PublicVersion=0x00000001','CatalogVersion=2','HashAlgorithms=SHA256','EncodingType=0x00010001',
        'CATATTR1=0x10010001:OSAttr:2:10.0_ARM64','','[CatalogFiles]']+[f'<HASH>{f}={f}' for f in [base]+ships])+'\n'
    r=O+'/recipes/'+rel.replace('/','_')+'.cdf'; open(r,'w').write(rec); tmp=out+base[:-4]+'.cdf'; open(tmp,'w').write(rec)
    blob,_,_=m.build(tmp); os.remove(tmp); u=out+cat+'.unsigned'; open(u,'wb').write(blob); sign(u,out+cat,who); os.remove(u)
    return rel,cat,len(ships)+1,note,who
if __name__=='__main__':
    if os.path.exists(O): sys.exit('folder already exists: '+O)
    os.makedirs(O+'/recipes'); os.makedirs(O+'/certificates')
    for d,n in ((H+'certificates/','WinonMac-Drivers'),(H+'certificates/','WinonMac-Interrupt-Driver'),(C,'OEM_Root_CA_2017'),(C,'OEM_Intermediate_Cert_2017'),(C,'OEM_HAL_Extension_Test_Cert_2017')): shutil.copyfile(d+n+'.cer',O+'/certificates/'+n+'.cer')
    infs=sorted(glob.glob(D+'**/*.inf',recursive=True))
    with F.ThreadPoolExecutor(12) as x: res=list(x.map(package,[(i,False) for i in infs]+[(i,True) for i in infs if 'HalExt' in i]))
    for f in NOINF:
        os.makedirs(os.path.dirname(O+'/'+f)); sign(D+f,O+'/'+f,'WinonMac-Drivers')
    for r in res: print(f'{r[0]:48} {r[1]:38} {r[2]} files, {r[3]} signed, {r[4]}')
    print(len(res),'packages,',sum(r[3] for r in res),'files signed, plus',len(NOINF),'without an installer file')
