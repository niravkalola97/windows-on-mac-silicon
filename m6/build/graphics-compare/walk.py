# Runs the real AgxwSyncLinkedCdmStreamForGpuLocked (and its reader) from the original and the changed source on the same
# made-up command streams in fake memory, and compares every memory-sync request, flush, status and link count.
import re,subprocess,sys,os
old,new,out=sys.argv[1:4]; CC='/opt/homebrew/opt/llvm@22/bin/clang'; F='/drivers/AppleAgxWddm/km/AppleAgxWddmMemoryCdd.c'
SHIM=r'''
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stddef.h>
typedef int NTSTATUS; typedef unsigned char BOOLEAN; typedef uint32_t ULONG,*PULONG; typedef int64_t LONG64,LONGLONG; typedef size_t SIZE_T;
#define TRUE 1
#define FALSE 0
#define STATUS_SUCCESS 0
#define NT_SUCCESS(s) ((s)>=0)
#define PASSIVE_LEVEL 0
#define KeGetCurrentIrql() 0
#define RtlZeroMemory(p,n) memset(p,0,n)
#define RtlCopyMemory memcpy
#define MM_COPY_MEMORY_PHYSICAL 1
#define NTASI_AGX_UAT_PERM_R 1
#define AGXW_SOURCE_ALIAS_BATCH_PAGES 8
#ifndef AGXW_CDM_WALK_CHUNK_BYTES
#define AGXW_CDM_WALK_CHUNK_BYTES 2048u
#endif
#define AGXW_CDM_WALK_VISITED_COUNT 128u
#undef AGXW_CDM_WALK_CHUNK_BYTES
#define SHIM_CHUNK 2048u
struct ntasi_agx_uat_walk_cache{uint64_t x[16];};
typedef struct {union{struct{LONGLONG QuadPart;}PhysicalAddress;}; } MM_COPY_ADDRESS;
typedef struct {ULONG AllocationShadowLookupCount,NonPrimaryCpuVisibleShadowCount,ShadowCopyInQueueCount;LONG64 ShadowCopyInFlushes;
 uint64_t CdmWalkVisited[128];uint8_t CdmWalkChunk[SHIM_CHUNK];uint64_t guard;} AGXW_ADAPTER,*PAGXW_ADAPTER;
static uint64_t H,rs;static void h(uint64_t v){for(int i=0;i<8;i++){H^=v>>(i*8)&255;H*=UINT64_C(0x100000001b3);}}
static uint64_t rnd(void){rs^=rs<<13;rs^=rs>>7;rs^=rs<<17;return rs*UINT64_C(0x2545F4914F6CDD1D);}
#define MEM (160u*0x20000u)
#define VA0 UINT64_C(0x1000000)
static uint8_t *mem; static int failsync; static uint64_t hole;
static BOOLEAN AgxwG17RenderHasLiveShadowSlabs(PAGXW_ADAPTER a){(void)a;return TRUE;}
static NTSTATUS AgxwSyncNonPrimaryShadowRangeCachedForGpuLocked(PAGXW_ADAPTER a,uint32_t vm,uint64_t va,uint64_t n,struct ntasi_agx_uat_walk_cache*c){(void)c;h(1);h(vm);h(va);h(n);if(failsync&&--failsync==0)return -5;if(rnd()&1)a->ShadowCopyInQueueCount++;return 0;}
static NTSTATUS AgxwFlushShadowCopyInQueueLocked(PAGXW_ADAPTER a){h(2);h(a->ShadowCopyInQueueCount);a->ShadowCopyInQueueCount=0;a->ShadowCopyInFlushes++;return 0;}
static NTSTATUS AgxwMemoryPagingVirtualWalkLocked(PAGXW_ADAPTER a,uint32_t vm,uint64_t va,int p,void*c,uint64_t*pa,void*z){(void)a;(void)vm;(void)p;(void)c;(void)z;h(3);h(va);if(va<VA0||va>=VA0+MEM||va==hole)return -1;*pa=va-VA0+0x4000;return 0;}
static NTSTATUS MmCopyMemory(void*d,MM_COPY_ADDRESS s,SIZE_T n,int f,SIZE_T*got){(void)f;uint64_t o=(uint64_t)s.PhysicalAddress.QuadPart-0x4000;h(4);h(o);if(o+n>MEM)return -1;memcpy(d,mem+o,n);*got=n;return 0;}
'''
MAIN=r'''
static uint64_t links,refused,maxl;
int main(int c,char**v){(void)c;uint64_t n=strtoull(v[1],0,0);mem=calloc(1,MEM);AGXW_ADAPTER*a=calloc(1,sizeof*a);memset(a->CdmWalkVisited,0xa5,sizeof a->CdmWalkVisited);memset(a->CdmWalkChunk,0xa5,sizeof a->CdmWalkChunk);
 for(uint64_t i=0;i<n;i++){rs=(i+1)*UINT64_C(0x9E3779B97F4A7C15);H=UINT64_C(0xcbf29ce484222325);uint32_t blocks=1u+(uint32_t)((i%7)==0?rnd()%160:rnd()%12);
  for(uint32_t b=0;b<blocks;b++){uint8_t*m=mem+b*0x20000u;uint32_t o=0,recs=(uint32_t)(rnd()%((i%5)?40:600));for(uint32_t r=0;r<recs;r++){uint32_t w,l;switch(rnd()%8){case 0:w=3u<<29;l=4;break;case 1:w=5u<<29;l=4;break;
    case 2:{uint64_t t=VA0+(rnd()%blocks)*0x20000u;w=1u<<29|1u<<28|(uint32_t)(t>>32&0xffff);uint32_t lo=(uint32_t)t;memcpy(m+o+4,&lo,4);l=8;break;}
    default:{uint32_t k=(uint32_t)(rnd()%3);w=k<<27|(uint32_t)(rnd()&0xffff);l=k==2?24:k==1?36:40;}}memcpy(m+o,&w,4);o+=l;}
   uint32_t w,lo=0;uint64_t t=VA0+((rnd()&7)?(uint64_t)((b+1)%blocks):rnd()%blocks)*0x20000u;if((rnd()%40)==0)w=2u<<29;else{if((rnd()%60)==0)t|=2;w=1u<<29|(uint32_t)(t>>32&0xffff);lo=(uint32_t)t;}memcpy(m+o,&w,4);memcpy(m+o+4,&lo,4);}
  a->AllocationShadowLookupCount=(rnd()&31)!=0;a->NonPrimaryCpuVisibleShadowCount=1;a->ShadowCopyInQueueCount=(ULONG)(rnd()%3);failsync=(rnd()&7)?0:1+(int)(rnd()%5);hole=(rnd()&7)?0:VA0+(rnd()%(blocks*8u))*0x4000u;
  ULONG got=77;uint64_t base=VA0+((rnd()&15)?0:(rnd()&0xff)*4);uint64_t end=(rnd()&15)?base+0x20000:base+rnd()%0x300000;NTSTATUS s=AgxwSyncLinkedCdmStreamForGpuLocked(a,(uint32_t)(rnd()%8),base,end,(rnd()&7)?&got:NULL);
  h((uint64_t)(uint32_t)s);h(got);h(a->ShadowCopyInQueueCount);if(got!=77){links+=got;if(got>maxl)maxl=got;}refused+=s!=0;if(a->guard){puts("OVERRUN");return 9;}printf("%016llx\n",(unsigned long long)H);}
 fprintf(stderr,"links followed %llu, most in one stream %llu, failures passed on %llu\n",(unsigned long long)links,(unsigned long long)maxl,(unsigned long long)refused);return 0;}
'''
def fn(t,name):
    i=re.search(r'^(static BOOLEAN|NTSTATUS) '+name+r'\(',t,re.M).start(); return t[i:t.index('\n}\n',i)+3]
def build(tag,root,edit=None):
    t=open(root+F).read(); body=fn(t,'AgxwReadVmU32PhysicalLocked')+fn(t,'AgxwSyncLinkedCdmStreamForGpuLocked')
    if edit: assert edit[0] in body,edit; body=body.replace(*edit)
    src=f'{out}/{tag}.c'; open(src,'w').write(SHIM+'#define AGXW_CDM_WALK_CHUNK_BYTES 2048u\n'+body+MAIN)
    for ext,fl in (('',['-O2']),('.san',['-O1','-g','-fsanitize=address,undefined','-fno-sanitize-recover=undefined'])): subprocess.run([CC,'-std=c11','-w',*fl,'-o',f'{out}/{tag}{ext}',src],check=True)
build('old',old);build('new',new);build('bug',new,('links++;','links += 2u;'))
def run(x,n): return subprocess.Popen([f'{out}/{x}',str(n)],stdout=subprocess.PIPE,stderr=subprocess.PIPE)
ps={x:run(x,n) for x,n in (('old',40000),('new',40000),('bug',40000),('new.san',6000))}; r={k:(p.communicate(),p.returncode) for k,p in ps.items()}
o,n,b,s=(r[k][0][0].split() for k in ('old','new','bug','new.san'))
print('sync walk:','identical' if o==n and len(o)==40000 else 'DIFFERS',f'({len(n)} streams; {r["new"][0][1].decode().strip()})')
print('sync walk, memory checker:','identical, no complaints' if s==o[:6000] and r['new.san'][1]==0 and not re.search(b'ERROR|runtime error',r['new.san'][0][1]) else 'PROBLEM '+r['new.san'][0][1].decode()[:400])
print('sync walk, planted bug:','caught' if b!=o else 'NOT CAUGHT')
sys.exit(0 if o==n else 1)
