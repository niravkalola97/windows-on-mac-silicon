/* Loads a built AppleNvme.sys into memory (nothing is installed or started) and calls the driver's own compiled
 * write check with this Mac's disk layout. Usage: built-driver-test AppleNvme.sys <rva init> <rva io_allowed> */
#include "AppleNvmeScsiPolicyCore.h"
#include <libkern/OSCacheControl.h>
#include <pthread.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/mman.h>
typedef int (*init_fn)(struct ntasi_apple_nvme_scsi_policy *, const char *, bool);
typedef bool (*io_fn)(const struct ntasi_apple_nvme_scsi_policy *, bool, uint64_t, uint32_t, uint64_t);
static uint32_t u32(const uint8_t *p){uint32_t v;memcpy(&v,p,4);return v;}
static uint16_t u16(const uint8_t *p){uint16_t v;memcpy(&v,p,2);return v;}
/* Windows supplies these; everything else must not be reached by the write check. */
static void not_expected(void){fputs("  STOPPED: the driver called a Windows function this test does not provide\n",stderr);exit(3);}
static void *provide(const char *n){
    if(!strcmp(n,"strlen"))return (void*)strlen; if(!strcmp(n,"strchr"))return (void*)strchr; if(!strcmp(n,"strncmp"))return (void*)strncmp;
    if(!strcmp(n,"strcmp"))return (void*)strcmp; if(!strcmp(n,"strstr"))return (void*)strstr; if(!strcmp(n,"memcmp"))return (void*)memcmp;
    if(!strcmp(n,"memchr"))return (void*)memchr; if(!strcmp(n,"memset"))return (void*)memset; if(!strcmp(n,"memcpy"))return (void*)memcpy; return (void*)not_expected;}
int main(int c, char **v){
    if(c!=4) return 2;
    FILE *f=fopen(v[1],"rb"); fseek(f,0,SEEK_END); long n=ftell(f); rewind(f); uint8_t *b=malloc(n); fread(b,1,n,f); fclose(f);
    uint8_t *pe=b+u32(b+0x3c); uint32_t image=u32(pe+24+56); uint16_t ns=u16(pe+6), os=u16(pe+20);
    uint8_t *m=mmap(NULL,(image+0x3fff)&~0x3fffu,PROT_READ|PROT_WRITE|PROT_EXEC,MAP_PRIVATE|MAP_ANON|MAP_JIT,-1,0);
    if(m==MAP_FAILED){perror("mmap");return 2;}
    pthread_jit_write_protect_np(0);
    for(int i=0;i<ns;i++){uint8_t *s=pe+24+os+40*i; uint32_t raw=u32(s+16), vs=u32(s+8); memcpy(m+u32(s+12),b+u32(s+20),raw<vs?raw:vs);}
    for(uint8_t *d=m+u32(pe+24+112+8); u32(d+12); d+=20){uint32_t names=u32(d)?u32(d):u32(d+16), iat=u32(d+16);
        for(int i=0;;i++){uint64_t e; memcpy(&e,m+names+8*i,8); if(!e)break; void *fn=(e>>63)?(void*)not_expected:provide((char*)m+(uint32_t)e+2); memcpy(m+iat+8*i,&fn,8);}}
    pthread_jit_write_protect_np(1); sys_icache_invalidate(m,image);
    init_fn init=(init_fn)(m+strtoul(v[2],0,16)); io_fn ok=(io_fn)(m+strtoul(v[3],0,16));
    const uint64_t B=4096,total=1000555581440ull/B, mac=576741376ull/B, rec=995186896896ull/B;
    const uint64_t w0=(995186896896ull-120000000000ull)/B, w1=rec-1; char lim[128];
    snprintf(lim,sizeof lim,"profile=modern;sart=4;write_ranges=%llu-%llu",w0,w1);
    struct {const char*n;uint64_t l;} q[]={{"disk map",0},{"Apple startup area",24576/B},{"macOS",mac+1000},{"just before Windows",w0-1},{"Windows area",w0},{"Apple Recovery",rec},{"end of disk",total-1}};
    const char *args[]={"profile=modern;sart=4",lim}; const char *nm[]={"no limit set","limit set"};
    for(int a=0;a<2;a++){struct ntasi_apple_nvme_scsi_policy p; memset(&p,0xA5,sizeof p); int r=init(&p,args[a],false); printf("  %s (setup %s):",nm[a],r==0?"ok":"refused");
        for(int i=0;i<7;i++) printf(" %s=%s%s",q[i].n,ok(&p,true,q[i].l,1,total)?"WRITES":"blocked",i<6?",":""); printf("; reads %s\n",ok(&p,false,mac+1000,1,total)?"ok":"blocked");}
    struct ntasi_apple_nvme_scsi_policy p; printf("  mistyped limit: setup %s\n",init(&p,"profile=modern;sart=4;write_ranges=5000",false)==0?"ACCEPTED":"refused"); return 0;}
