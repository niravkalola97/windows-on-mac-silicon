#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
typedef uint64_t u64; typedef uint32_t u32;
#define ALIGN_UP(x,a) (((x)+((a)-1))&~((u64)(a)-1))
#define ALIGN_DOWN(x,a) ((x)&~((u64)(a)-1))
#define SZ_16K 0x4000UL
#define T8152 0x8152
struct prop{const char*name;u32 size;u64 value[2];};
static struct prop props[]={{"region-id-68",16,{0x107ffd00000ULL,0x20000ULL}},
{"region-id-98",16,{0x107d98d4000ULL,0x188000ULL}},
{"region-id-180",16,{0x10149088000ULL,0x2000000ULL}},
{"region-id-36",16,{0x30bf00000ULL,0x50000ULL}},
{"region-id-96",16,{0x107ff29c000ULL,0x40000ULL}},
{"region-id-439",16,{0x320000000ULL,0x8000000ULL}},
{"region-id-168",16,{0x10081aa4000ULL,0x37c000ULL}},
{"region-id-64",16,{0x10000b08000ULL,0x4000ULL}},
{"region-id-94",16,{0x107d8970000ULL,0x364000ULL}},
{"region-id-62",16,{0x10000ae4000ULL,0x20000ULL}},
{"region-id-167",16,{0x10074004000ULL,0x9c00000ULL}},
{"region-id-32",16,{0x300500000ULL,0xd0000ULL}},
{"region-id-438",16,{0x301000000ULL,0x40000ULL}},
{"region-id-437",16,{0x300730000ULL,0x14000ULL}},
{"region-id-90",16,{0x107ffe20000ULL,0x4000ULL}},
{"region-id-166",16,{0x100822f8000ULL,0x10000ULL}},
{"region-id-436",16,{0x308700000ULL,0x2c000ULL}},
{"region-id-165",16,{0x1007dc4c000ULL,0x440000ULL}},
{"region-id-441",16,{0x31a000000ULL,0x4000ULL}},
{"region-id-159",16,{0x10080a94000ULL,0x1000000ULL}},
{"region-id-435",16,{0x308100000ULL,0xa8000ULL}},
{"region-id-164",16,{0x100822a4000ULL,0x48000ULL}},
{"region-id-440",16,{0x3082c8000ULL,0x4000ULL}},
{"region-id-434",16,{0x28a000000ULL,0x800000ULL}},
{"region-id-163",16,{0x1007dc08000ULL,0x40000ULL}},
{"region-id-433",16,{0x402000000ULL,0x1000000ULL}},
{"region-id-162",16,{0x107ff2e0000ULL,0x800000ULL}},
{"region-id-289",16,{0x282ba0000ULL,0x3000ULL}},
{"region-id-432",16,{0x331100000ULL,0x200000ULL}},
{"region-id-294",16,{0x107ffeb4000ULL,0x100000ULL}},
{"region-id-161",16,{0x10081a98000ULL,0x8000ULL}},
{"region-id-155",16,{0x100822f4000ULL,0x4000ULL}},
{"region-id-288",16,{0x282ab0000ULL,0x2000ULL}},
{"region-id-19",16,{0x101479e0000ULL,0x16a8000ULL}},
{"region-id-49",16,{0x10000c50000ULL,0x828000ULL}},
{"region-id-79",16,{0x10080090000ULL,0xa00000ULL}},
{"region-id-287",16,{0x282aa0000ULL,0x2000ULL}},
{"region-id-154",16,{0x100822f0000ULL,0x4000ULL}},
{"region-id-292",16,{0x282cb0000ULL,0x10000ULL}},
{"region-id-17",16,{0x107ffd90000ULL,0x10000ULL}},
{"region-id-47",16,{0x10042000000ULL,0x100000ULL}},
{"region-id-8",16,{0x107ffeb0000ULL,0x4000ULL}},
{"region-id-77",16,{0x1007e090000ULL,0x1000000ULL}},
{"region-id-153",16,{0x100822ec000ULL,0x4000ULL}},
{"region-id-286",16,{0x2829b0000ULL,0x2000ULL}},
{"region-id-15",16,{0x107d3100000ULL,0x4000ULL}},
{"region-id-4",16,{0x107cd520000ULL,0x2038000ULL}},
{"region-id-291",16,{0x282ca0000ULL,0x10000ULL}},
{"region-id-45",16,{0x10004000000ULL,0x20000000ULL}},
{"region-id-285",16,{0x2829a0000ULL,0x3000ULL}},
{"region-id-290",16,{0x282bb0000ULL,0x2000ULL}},
{"region-id-73",16,{0x107d1930000ULL,0xb98000ULL}},
{"region-id-279",16,{0x2826a0000ULL,0x2000ULL}},
{"region-id-284",16,{0x2828b0000ULL,0x2000ULL}},
{"region-id-278",16,{0x2825b0000ULL,0x4000ULL}},
{"region-id-283",16,{0x2828a0000ULL,0x4000ULL}},
{"region-id-277",16,{0x2825a0000ULL,0x4000ULL}},
{"region-id-282",16,{0x2827b0000ULL,0x2000ULL}},
{"region-id-276",16,{0x2824b0000ULL,0x2000ULL}},
{"region-id-281",16,{0x2827a0000ULL,0x3000ULL}},
{"region-id-275",16,{0x2824a0000ULL,0x2000ULL}},
{"region-id-280",16,{0x2826b0000ULL,0x2000ULL}},
{"region-id-269",16,{0x101449d8000ULL,0x4000ULL}},
{"region-id-274",16,{0x1000000c000ULL,0x4000ULL}},
{"region-id-266",16,{0x10140180000ULL,0x4000ULL}},
{"region-id-28",16,{0x10000848000ULL,0x260000ULL}},
{"region-id-88",16,{0x107d0178000ULL,0xb98000ULL}},
{"region-id-265",16,{0x10140184000ULL,0x40000ULL}},
{"region-id-270",16,{0x107ffb00000ULL,0x20000ULL}},
{"region-id-56",16,{0x107ffe28000ULL,0x4000ULL}},
{"region-id-26",16,{0x10000810000ULL,0x1d9c000ULL}},
{"region-id-259",16,{0x101449dc000ULL,0x4000ULL}},
{"region-id-264",16,{0x10140030000ULL,0x50000ULL}},
{"region-id-24",16,{0x10005d4c000ULL,0x7c77b4000ULL}},
{"region-id-84",16,{0x107ffc30000ULL,0x10000ULL}},
{"region-id-258",16,{0x10081f18000ULL,0x40000ULL}},
{"region-id-52",16,{0x107ffe30000ULL,0x80000ULL}},
{"region-id-257",16,{0x10000210000ULL,0x200000ULL}},
{"region-id-50",16,{0x107d24e8000ULL,0xb98000ULL}},
{"region-id-80",16,{0x107ffdf8000ULL,0x18000ULL}},
{"region-id-256",16,{0x10000610000ULL,0x200000ULL}},
{"region-id-261",16,{0x303080000ULL,0x18000ULL}},
{"region-id-255",16,{0x101401c4000ULL,0x4000ULL}},
{"region-id-260",16,{0x303000000ULL,0x18000ULL}},
{"region-id-249",16,{0x10081f0c000ULL,0x4000ULL}},
{"region-id-248",16,{0x10100000000ULL,0x40000000ULL}},
{"region-id-1",16,{0x10000000000ULL,0x4000ULL}},
{"region-id-252",16,{0x107ffdf0000ULL,0x4000ULL}},
{"region-id-69",16,{0x107ffcc0000ULL,0x10000ULL}},
{"region-id-97",16,{0x107ff268000ULL,0x34000ULL}},
{"region-id-243",16,{0x107ffb20000ULL,0x20000ULL}},
{"region-id-95",16,{0x107d88b0000ULL,0xc0000ULL}},
{"region-id-63",16,{0x10000b04000ULL,0x4000ULL}},
{"region-id-31",16,{0x310c00000ULL,0x300000ULL}},
{"region-id-61",16,{0x10000aa8000ULL,0x3c000ULL}},
{"region-id-91",16,{0x314c00000ULL,0x140000ULL}},
{"region-id-235",16,{0x107d0158000ULL,0x20000ULL}},
{"region-id-229",16,{0x107ffba0000ULL,0x20000ULL}},
{"region-id-234",16,{0x107d1910000ULL,0x20000ULL}},
{"region-id-228",16,{0x107ffbc0000ULL,0x20000ULL}},
{"region-id-233",16,{0x107d24c8000ULL,0x20000ULL}},
{"region-id-227",16,{0x107ffbe0000ULL,0x20000ULL}},
{"region-id-636",16,{0x10000c34000ULL,0x4000ULL}},
{"region-id-232",16,{0x107ffb40000ULL,0x20000ULL}},
{"region-id-635",16,{0x10000bd0000ULL,0x4000ULL}},
{"region-id-231",16,{0x107ffb60000ULL,0x20000ULL}},
{"region-id-629",16,{0x10000bac000ULL,0x20000ULL}},
{"region-id-634",16,{0x10000b6c000ULL,0x4000ULL}},
{"region-id-230",16,{0x107ffb80000ULL,0x20000ULL}},
{"region-id-219",16,{0xa80000000ULL,0x2000000ULL}},
{"region-id-628",16,{0x10000b48000ULL,0x20000ULL}},
{"region-id-224",16,{0x10000010000ULL,0x200000ULL}},
{"region-id-633",16,{0x10000c30000ULL,0x4000ULL}},
{"region-id-218",16,{0x1078d500000ULL,0x40000000ULL}},
{"region-id-627",16,{0x10000bd4000ULL,0x3c000ULL}},
{"region-id-223",16,{0x10000410000ULL,0x200000ULL}},
{"region-id-18",16,{0x107ffda0000ULL,0x30000ULL}},
{"region-id-632",16,{0x10000bcc000ULL,0x4000ULL}},
{"region-id-78",16,{0x1007f090000ULL,0x1000000ULL}},
{"region-id-217",16,{0x107ffe2c000ULL,0x4000ULL}},
{"region-id-626",16,{0x10000b70000ULL,0x3c000ULL}},
{"region-id-16",16,{0x107ffdd0000ULL,0x20000ULL}},
{"region-id-631",16,{0x10000b68000ULL,0x4000ULL}},
{"region-id-76",16,{0x107ffe10000ULL,0x10000ULL}},
{"region-id-222",16,{0x10000004000ULL,0x8000ULL}},
{"region-id-349",16,{0x1014b704000ULL,0x100000ULL}},
{"region-id-48",16,{0x10042100000ULL,0x20000000ULL}},
{"region-id-2",16,{0x107d9a5c000ULL,0x25800000ULL}},
{"region-id-14",16,{0x107d3104000ULL,0x57ac000ULL}},
{"region-id-625",16,{0x10000b0c000ULL,0x3c000ULL}},
{"region-id-74",16,{0x107d0d10000ULL,0xc00000ULL}},
{"region-id-630",16,{0x10000c10000ULL,0x20000ULL}},
{"region-id-354",16,{0x10000410000ULL,0x82c000ULL}},
{"region-id-220",16,{0x107ff25c000ULL,0xc000ULL}},
{"region-id-209",16,{0x107ffc90000ULL,0x30000ULL}},
{"region-id-353",16,{0x10005d4c000ULL,0x1e2b4000ULL}},
{"region-id-348",16,{0x1014b304000ULL,0x400000ULL}},
{"region-id-46",16,{0x10024000000ULL,0x1e000000ULL}},
{"region-id-70",16,{0x107ffcd0000ULL,0x30000ULL}},
{"region-id-208",16,{0x107ffd20000ULL,0x30000ULL}},
{"region-id-622",16,{0x107fffb4000ULL,0x8000ULL}},
{"region-id-207",16,{0x107ffd50000ULL,0x20000ULL}},
{"region-id-206",16,{0x107ffd70000ULL,0x20000ULL}},
{"region-id-344",16,{0x1014b294000ULL,0x70000ULL}},
{"region-id-205",16,{0x101409cc000ULL,0x4000ULL}},
{"region-id-343",16,{0x1014b288000ULL,0xc000ULL}},
{"region-id-210",16,{0x107ffc00000ULL,0x30000ULL}},
{"region-id-204",16,{0x101405c8000ULL,0x4000ULL}},
{"region-id-203",16,{0x101449d0000ULL,0x8000ULL}},
{"region-id-29",16,{0x30bf00000ULL,0x50000ULL}},
{"region-id-89",16,{0x107cf558000ULL,0xc00000ULL}},
{"region-id-57",16,{0x107d8cd4000ULL,0xc00000ULL}},
{"region-id-25",16,{0x10004328000ULL,0x1a24000ULL}},
{"region-id-55",16,{0x107ffe24000ULL,0x4000ULL}},
{"region-id-85",16,{0x107ffc40000ULL,0x30000ULL}},
{"region-id-195",16,{0x101409d0000ULL,0x3c00000ULL}},
{"region-id-189",16,{0x107ff2dc000ULL,0x4000ULL}},
{"region-id-83",16,{0x107ffc70000ULL,0x20000ULL}},
{"region-id-194",16,{0x101405cc000ULL,0x400000ULL}},
{"region-id-327",16,{0x10140178000ULL,0x8000ULL}},
{"region-id-53",16,{0x100025ac000ULL,0x1d7c000ULL}},
{"region-id-23",16,{0x10074000000ULL,0x4000ULL}},
{"region-id-81",16,{0x107fffc0000ULL,0x40000ULL}},
{"region-id-193",16,{0x101401c8000ULL,0x400000ULL}},
{"region-id-186",16,{0x10062600000ULL,0x10000000ULL}},
{"region-id-191",16,{0x101449e0000ULL,0x3000000ULL}},
{"region-id-7",16,{0x107fffbc000ULL,0x4000ULL}},
{"region-id-185",16,{0x10062500000ULL,0x100000ULL}},
{"region-id-190",16,{0x10140010000ULL,0x20000ULL}},
{"region-id-179",16,{0x1014b088000ULL,0x200000ULL}},
{"region-id-322",16,{0x107ffae0000ULL,0x20000ULL}},
{"region-id-184",16,{0x10062100000ULL,0x400000ULL}},
{"region-id-321",16,{0x10000838000ULL,0x10000ULL}},
{"region-id-183",16,{0x107d3080000ULL,0x80000ULL}},
{"region-id-592",16,{0x300000000ULL,0x80000ULL}},
{"region-id-177",16,{0x107ffdf4000ULL,0x4000ULL}},
{"region-id-182",16,{0x10140080000ULL,0xf8000ULL}},
{"region-id-176",16,{0x101445d0000ULL,0x400000ULL}},
{"region-id-181",16,{0x10140000000ULL,0x10000ULL}}};
#define N (sizeof(props)/sizeof(*props))
static struct{u64 phys_base,mem_size;}cur_boot_args={0x10005d4c000ULL,0x7c77b4000ULL};
static int chip_id=T8152; static void*adt; static u64 hw;
static u64 heapblock_high_water(void){return hw;}
static int adt_path_offset(void*a,const char*p){(void)a;(void)p;return 1;}
#define ADT_FOREACH_PROPERTY(a,n,p) for(struct prop*p=props;p<props+N;p++)
static void run(u64*g,u64*t){
    u64 mem_top = cur_boot_args.phys_base + cur_boot_args.mem_size;
    u64 guest_phys_base = ALIGN_UP(heapblock_high_water() + (64UL << 20), 16UL << 20);
    if (chip_id == T8152) {
        /*
         * Trim [guest_phys_base, mem_top) clear of /chosen/carveout-memory-map
         * entries (e.g. MTE tag storage region-id-218 at the top of RAM) so
         * neither Mu's PrePi stack nor Windows uses firmware-reserved RAM.
         */
        int cnode = adt_path_offset(adt, "/chosen/carveout-memory-map");
        if (cnode >= 0) {
            ADT_FOREACH_PROPERTY(adt, cnode, prop)
            {
                u64 r[2];
                if (prop->size != sizeof(r))
                    continue;
                memcpy(r, prop->value, sizeof(r));
                if (!r[1] || r[0] + r[1] < r[0] ||
                    (r[0] == cur_boot_args.phys_base && r[1] == cur_boot_args.mem_size))
                    continue;
                u64 r_end = r[0] + r[1];
                if (r[0] <= cur_boot_args.phys_base && r_end >= mem_top)
                    continue;
                if (r[0] <= guest_phys_base && r_end > guest_phys_base)
                    guest_phys_base = ALIGN_UP(r_end, 16UL << 20);
                else if (r[0] > guest_phys_base && r[0] < mem_top)
                    mem_top = ALIGN_DOWN(r[0], SZ_16K);
            }
        }
    }

*g=guest_phys_base;*t=mem_top;}
int main(void){u64 g,t;int photo=0,big=0;u64 best=0;hw=0x1000e000000ULL;
run(&g,&t);printf("listed order: [0x%llx, 0x%llx)\n",g,t);
srand(1);for(int i=0;i<200000;i++){for(int j=N-1;j>0;j--){int k=rand()%(j+1);struct prop x=props[j];props[j]=props[k];props[k]=x;}
hw=0x10008000000ULL+(u64)(rand()%30)*(16<<20);run(&g,&t);photo+=g==0x10042000000ULL&&t==g;if(t>g){if(t-g>best)best=t-g;big+=t-g>(1ULL<<30);}}
printf("200000 random orders: photo result %d times; most memory ever left %llu MB; over 1 GB: %d times\n",photo,best>>20,big);}
