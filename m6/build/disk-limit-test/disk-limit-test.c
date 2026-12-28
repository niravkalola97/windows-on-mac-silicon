#include <stdio.h>
#include "AppleNvmeScsiPolicyCore.h"
/* This Mac's layout in 4096-byte blocks. Windows is imagined in the last 80 GB of the macOS area. */
#define B(x) ((x)/4096ULL)
int main(void){
  unsigned long long total=B(1000555581440ULL), isc0=B(24576ULL), mac0=B(576741376ULL), rec0=B(995186896896ULL), rec1=rec0+B(5368664064ULL)-1;
  unsigned long long w1=rec0-1, w0=rec0-B(80000000000ULL);
  char fenced[200]; snprintf(fenced,sizeof fenced,"profile=modern;sart=4;write_ranges=%llu-%llu",w0,w1);
  char bad[200]; snprintf(bad,sizeof bad,"profile=modern;sart=4;write_ranges=%llu",w0);
  const char *args[]={"profile=modern;sart=4",fenced,bad}; const char *names[]={"as shipped","with the limit set","limit mistyped"};
  struct {const char*n; unsigned long long lba; unsigned c;} p[]={{"disk map (first blocks)",0,1},{"Apple startup area",isc0+10,8},{"macOS and your files",mac0+1000000,8},{"last block before Windows",w0-1,1},{"crossing into Windows",w0-1,2},{"Windows area",w0,8},{"crossing out of Windows",w1,2},{"Apple Recovery",rec0+5,8},{"disk map (backup copy)",total-1,1}};
  for(int a=0;a<3;a++){ struct ntasi_apple_nvme_scsi_policy q; int s=ntasi_apple_nvme_scsi_policy_init(&q,args[a],0); printf("%s: setup %s\n",names[a],s==0?"accepted":"REFUSED"); if(s) continue;
    for(unsigned i=0;i<sizeof p/sizeof*p;i++) printf("   write to %-28s %s\n",p[i].n,ntasi_apple_nvme_scsi_policy_io_allowed(&q,1,p[i].lba,p[i].c,total)?"ALLOWED":"blocked"); }
  (void)rec1; return 0; }
