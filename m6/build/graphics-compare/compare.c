/* Feeds identical inputs to one copy of the graphics encoders and prints a hash of every output.
 * Built once from the original source and once from the changed source; the printed lines must match.
 * WS: call the changed functions the way the driver does, with one shared work area that still holds
 * the previous call's contents (odd cases) or 0xA5 junk (even cases). */
#include "agxw_agx3_render.h"
#include "agxw_agx3_translate.h"
#include "agxw_agx3_compute.h"
#include "agxw_agx3_uapi.h"
#include "agxw_g18_render.h"
#include <inttypes.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
static uint64_t rs, H; static uint64_t acc[12], tot[12], rcs[12], depth1, depthn;
static uint64_t rnd(void){rs^=rs<<13;rs^=rs>>7;rs^=rs<<17;return rs*UINT64_C(0x2545F4914F6CDD1D);}
static void hb(const void*p,size_t n){const uint8_t*b=p;while(n--){H^=*b++;H*=UINT64_C(0x100000001b3);}}
static void h64(uint64_t v){hb(&v,8);}
static void hregs(const struct agxw_g17_register_write*r,size_t n){for(size_t i=0;i<n;i++){h64(r[i].number);h64(r[i].value);}}
static void note(int f,int rc){tot[f]++;acc[f]+=rc==0;rcs[f]=rcs[f]*31+(uint32_t)rc;h64((uint64_t)(uint32_t)rc|(uint64_t)f<<32);}
static uint64_t edge(uint64_t old,int w){switch(rnd()%12){case 0:return 0;case 1:return 1;case 2:return UINT64_MAX;case 3:return rnd();
 case 4:return old^(UINT64_C(1)<<(rnd()%(w*8)));case 5:return old+0x4000;case 6:return old-0x4000;case 7:return rnd()%64;case 8:return old+1;case 9:return UINT64_C(1)<<(rnd()%64);case 10:return old&~UINT64_C(0x3fff);default:return rnd()&UINT64_C(0xffffffff);}}
static void mutate(void*s,size_t n,int k){uint8_t*b=s;while(k-->0){static const int ws[3]={8,4,1};int w=ws[rnd()%3];size_t o=(rnd()%(n/w))*w;uint64_t v=0;memcpy(&v,b+o,w);v=edge(v,w);memcpy(b+o,&v,w);}}
static int covers(void*c,uint64_t a,uint64_t s,enum agxw_g17_gpu_access x){const uint64_t*b=c;(void)x;return s!=0&&a>=b[0]&&a<b[1]&&s<=b[1]-a;}
static void w32(uint8_t*p,size_t o,uint32_t v){memcpy(p+o,&v,4);} static void w64(uint8_t*p,size_t o,uint64_t v){memcpy(p+o,&v,8);}
static uint8_t raw[0x3000]; static struct agxw_g18_render_workspace gw;
static uint8_t *ob[6]; static const size_t obn[6]={AGXW_G17_COMPUTE_DESCRIPTOR_OBJECT_BYTES,0x20000,0x20000,0x4000,AGXW_G17_COMPUTE_SIGNALS_OBJECT_BYTES,0x20000};
#ifdef WS
static struct agxw_g17_encode_workspace ew; static struct agxw_g17_translate_workspace tw;
#define E(n,...) n##_ws(&ew,__VA_ARGS__)
#define T(...) agxw_g17_translate_render_ws(&tw,__VA_ARGS__)
#define TD(...) agxw_g17_translate_render_detail(&tw,__VA_ARGS__)
#else
#define E(n,...) n(__VA_ARGS__)
#define T(...) agxw_g17_translate_render(__VA_ARGS__)
#ifdef NEW
static struct agxw_g17_translate_workspace tw;
#define TD(...) agxw_g17_translate_render_detail(&tw,__VA_ARGS__)
#else
#define TD(...) agxw_g17_translate_render_detail(__VA_ARGS__)
#endif
#endif
static void params(struct agxw_g17_render_parameters*p){memset(p,0,sizeof*p);agxw_g17_source_rsrc8(p);p->width=16u+rnd()%4096;p->height=16u+rnd()%4096;p->layers=(rnd()&3)?1u:1u+rnd()%8;
 p->context_base=UINT64_C(0x1000000000);p->tilemap=UINT64_C(0x1000260000);p->layermeta=p->tilemap+0x1000;p->heapmeta=p->layermeta+(p->layers>1?0x100:0);p->tpc=UINT64_C(0x1000280000);
 p->deflake_3=UINT64_C(0x1000068000);p->deflake_2=UINT64_C(0x1000068040);p->deflake_1=UINT64_C(0x1000068340);p->encoder=UINT64_C(0x1000018000);p->tile_config=0x281u;p->process_empty_tiles=rnd()&1;
 if(!(rnd()&3)){p->depth_buffer=UINT64_C(0x1000400000);p->depth_flags=rnd()&0xfffff;}if(!(rnd()&3))p->stencil_buffer=UINT64_C(0x1000800000);}
static void render_case(void){struct agxw_g17_render_parameters p;struct agxw_g17_render_controls c;struct agxw_g17_descriptor_objects o;struct agxw_g17_descriptor_metadata m;
 struct agxw_g17_register_write ta[AGXW_G17_TA_REGISTER_COUNT],fr[AGXW_G17_FRAGMENT_REGISTER_COUNT];
 params(&p);memset(&c,0,sizeof c);if(rnd()&1){for(size_t i=0;i<sizeof c/8;i++){uint64_t v=rnd()&rnd();memcpy((uint8_t*)&c+i*8,&v,8);}c.ta_dispatch_control&=~UINT64_C(1);c.fragment_tile_flags&=0xffff;c.partial_tile_flags&=0xffff;c.g17p_regs=rnd()&1;c.num_clusters=(uint32_t)(rnd()%9);}
 mutate(&p,sizeof p,(int)(rnd()%4));mutate(&c,sizeof c,(int)(rnd()%4));
 o=(struct agxw_g17_descriptor_objects){rnd(),rnd(),rnd(),rnd()};m=(struct agxw_g17_descriptor_metadata){1u+(uint32_t)(rnd()%257),rnd()>>2,(uint32_t)rnd(),(rnd()&15)?p.ta_hardware_buffer_id:(uint32_t)rnd(),rnd()};
 uint64_t low=(rnd()&15)?UINT64_C(0x7000000000)+(rnd()&0xffffc000):UINT64_MAX-(rnd()&0x3fff);int e;
 memset(ta,0x5c,sizeof ta);memset(fr,0x5c,sizeof fr);
 e=E(agxw_g17_build_ta_registers,&p,&c,ta);note(0,e);hregs(ta,AGXW_G17_TA_REGISTER_COUNT);
 e=E(agxw_g17_build_fragment_registers,&p,&c,fr);note(1,e);hregs(fr,AGXW_G17_FRAGMENT_REGISTER_COUNT);
 size_t l=(rnd()&15)?sizeof raw:rnd()%0x2400;memset(raw,0x5c,sizeof raw);
 e=E(agxw_g17_build_ta_descriptor_base,&p,&c,&o,&m,low,raw,l);note(2,e);hb(raw,sizeof raw);memset(raw,0x5c,sizeof raw);
 e=E(agxw_g17_build_fragment_descriptor_base,&p,&c,&o,&m,low,raw,l);note(3,e);hb(raw,sizeof raw);}
static void g18_case(void){struct agxw_g17_render_parameters p;struct agxw_g18_render_controls c;int e;params(&p);
 p.ta_timestamp_start=p.ta_timestamp_end=p.fragment_timestamp_start=p.fragment_timestamp_end=0;
 switch(rnd()&3){case 0:p.utile_config=AGXW_G18_MSAA2_UTILE_CONFIG;break;case 1:p.utile_config=AGXW_G18_MSAA4_UTILE_CONFIG;p.utile_height=16;break;default:break;}
 p.encoder=(rnd()&0x3ffffff)&~UINT64_C(3);p.deflake_1=0x68340;p.deflake_2=0x68040;p.deflake_3=0x68000;memset(&c,0,sizeof c);agxw_g18_default_controls(&p,&c);
 mutate(&p,sizeof p,(int)(rnd()%4));mutate(&c,sizeof c,(int)(rnd()%4));
 uint8_t*f=(uint8_t*)&gw+offsetof(struct agxw_g18_render_workspace,common_ta);memset(f,0xa5,sizeof gw-offsetof(struct agxw_g18_render_workspace,common_ta));
 for(int k=0;k<2;k++){e=k?agxw_g18_build_fragment_programs(&gw,&p,&c):agxw_g18_build_ta_program(&gw,&p,&c);note(4+k,e);
 hregs(gw.common_ta,AGXW_G17_TA_REGISTER_COUNT);hregs(gw.common_frag,AGXW_G17_FRAGMENT_REGISTER_COUNT);hregs(gw.ta,AGXW_G18_TA_PROGRAM_COUNT);hregs(gw.frag_main,AGXW_G18_3D_MAIN_COUNT);
 hregs(gw.frag_store,AGXW_G18_3D_STORE_COUNT);hregs(gw.frag_resume,AGXW_G18_3D_RESUME_COUNT);hregs(gw.frag_load,AGXW_G18_3D_LOAD_COUNT);
 h64(gw.ta_rce_count);h64(gw.ta_offset);h64(gw.frag_main_rce_count);h64(gw.frag_main_offset);h64(gw.frag_store_rce_count);h64(gw.frag_store_offset);h64(gw.frag_resume_rce_count);h64(gw.frag_resume_offset);h64(gw.frag_load_rce_count);h64(gw.frag_load_offset);}}
static void compute_case(int objects){struct agxw_g17_compute_descriptor d;int e;memset(&d,0,sizeof d);d.registers.preempt_base=UINT64_C(0x1000220000);d.registers.cdm_base=UINT64_C(0x1000100000);
 d.registers.dispatch_identity=UINT64_C(0x100000001);d.registers.context_id=(uint8_t)rnd();d.registers.robustness=UINT64_C(0x1000224000);d.registers.operand_state_base=UINT64_C(0x1000200000);d.registers.private_pool_hw_id=AGXW_G17_COMPUTE_USC_HARDWARE_ID;
 d.registers.descriptor_control_530=0x54b;d.registers.descriptor_control_538=0xf5;d.registers.matrix_ops=rnd()&1;d.registers.g17p_regs=(rnd()%3)==0;d.registers.m5_graph=rnd()&1;d.registers.num_clusters=(uint32_t)(rnd()%5);d.registers.cores_per_cluster=(uint32_t)(rnd()%13);
 d.scheduler_record=rnd();d.descriptor_low_alias=UINT64_C(0x7000400000);d.cdm_terminator=d.registers.cdm_base+(rnd()&0xfffc);for(int i=0;i<2;i++){d.dispatch_stamps[i]=rnd();d.status[i]=rnd();d.timestamps[i]=rnd();}
 d.event_machine_stamp=(uint32_t)rnd();d.queue_id=12;d.submission_index=(uint32_t)rnd();d.shared_control=rnd();d.shared_control_enabled=1;d.zero_page=rnd();d.owner_id=1;mutate(&d,sizeof d,(int)(rnd()%5));
 size_t l=(rnd()&15)?0x1000+rnd()%64:rnd()%0x1000;memset(raw,0x5c,sizeof raw);e=agxw_g17_encode_compute_descriptor(&d,raw,l);note(6,e);hb(raw,sizeof raw);
 if(!objects)return;
 struct agxw_g17_compute_owner w={0};struct agxw_g17_translated_compute t;memset(&t,0,sizeof t);w.storage=UINT64_C(0x1000200000);w.context_id=(uint8_t)rnd();w.usc_control=UINT64_C(0xfffffc20c101c000);w.g17p_regs=(rnd()%3)==0;w.m5_graph=rnd()&1;w.num_clusters=(uint32_t)(rnd()%5);w.cores_per_cluster=(uint32_t)(rnd()%13);
 t.control_stream_base=UINT64_C(0x1000100000);t.control_stream_terminator=t.control_stream_base+(rnd()&0xfffc);t.control_stream_end=t.control_stream_terminator+4;t.matrix_ops=rnd()&1;t.resource_plan.valid=rnd()&1;t.resource_plan.resource_flags=rnd();t.resource_plan.pressure=(uint32_t)rnd();
 mutate(&w,sizeof w,(int)(rnd()%3));mutate(&t,sizeof t,(int)(rnd()%3));for(int i=0;i<6;i++)memset(ob[i],0,obn[i]);
 struct agxw_g17_compute_objects x={ob[0],ob[1],ob[2],ob[3],ob[4],ob[5]};e=agxw_g17_compute_install_encode(&x,&w,&t);note(7,e);for(int i=0;i<6;i++)hb(ob[i],obn[i]);}
static void hp(const struct agxw_g17_render_parameters*p,const struct agxw_g17_render_controls*c){hb(p,sizeof*p);hb(c,sizeof*c);}
static void translate_case(void){uint8_t pl[600]={0};struct agxw_g17_render_parameters pp,op;struct agxw_g17_render_controls pc,oc;uint64_t u[2]={7,7},b[2]={UINT64_C(0x1000000000),(rnd()&7)?UINT64_C(0x10100000000):UINT64_C(0x1000200000)+(rnd()&0xfffff)};
 struct agxw_g17_translate_space sp={b,covers,UINT64_C(0x10000000000),0x4000,UINT64_C(0x20000000000)};struct agxw_g17_translate_detail dt;int e;
 params(&pp);memset(&pc,0,sizeof pc);mutate(&pp,sizeof pp,(int)(rnd()%2));w64(pl,8,UINT64_C(0x1000100000));w64(pl,0x30,UINT64_C(0x1000180000));w64(pl,0x38,UINT64_C(0x10002d8000));
 if(rnd()&1)w32(pl,0,AGXW_G17_RENDER_DBIAS_IS_INT);pl[0x94]=(uint8_t)rnd();pl[0x95]=(uint8_t)(rnd()%8);pl[0x96]=(uint8_t)rnd();pl[0x97]=(uint8_t)(rnd()%8);pl[0x98]=(rnd()&3)?1:1+rnd()%6;pl[0x9c]=pl[0x9d]=32;static const uint8_t sm[4]={1,1,2,4};pl[0x9e]=sm[rnd()%4];pl[0x9f]=8;
 w32(pl,0xa8,0x170000);w32(pl,0xb0,0x170400);w32(pl,0xb8,0x170000);w32(pl,0xc0,0x170400);if(rnd()&1){uint32_t w=pl[0x94]|(uint32_t)pl[0x95]<<8,h=pl[0x96]|(uint32_t)pl[0x97]<<8;uint64_t z=0;int which=1+(int)(rnd()%3);w32(pl,4,((w-1u)&0xffffu)|((h-1u)<<16));
  for(int k=0;k<2;k++){if(!(which>>k&1))continue;size_t o=k?0x60:0x48;int cp=rnd()&1;uint64_t ba=UINT64_C(0x1040000000)+(uint64_t)k*UINT64_C(0x1000000000);w64(pl,o,ba+(rnd()&0xff)*0x4000);w32(pl,o+0x10,(uint32_t)((0x800u+rnd()%0x1000)<<14|1u));
   if(cp){w64(pl,o+8,ba+UINT64_C(0x800000000)+(rnd()&0xff)*0x4000);w32(pl,o+0x14,(uint32_t)((0x1000u+rnd()%0x1000)<<14));z|=k?0x110:0x44;}z|=(k?UINT64_C(0x44000):UINT64_C(0x88000))&(rnd()|rnd());if(!k&&(rnd()&1))z|=UINT64_C(2)<<25;}w64(pl,0x78,z);}
 mutate(pl,AGXW_G17_UAPI_RENDER_SIZE,(int)(rnd()%3));size_t n=(rnd()&7)?AGXW_G17_UAPI_RENDER_SIZE:rnd()%600;
 memset(&op,0x5c,sizeof op);memset(&oc,0x5c,sizeof oc);e=T(pl,n,NULL,NULL,&sp,&pp,&pc,&op,&oc,u);note(8,e);if(!e&&(op.depth_buffer||op.stencil_buffer)){if(op.layers>1)depthn++;else depth1++;}hp(&op,&oc);h64(u[0]);h64(u[1]);
 memset(&op,0x5c,sizeof op);memset(&oc,0x5c,sizeof oc);memset(&dt,0x5c,sizeof dt);e=TD(pl,n,NULL,NULL,&sp,&pp,&pc,&op,&oc,u,&dt);note(9,e);hp(&op,&oc);h64(dt.step);h64(dt.covers_calls);h64(dt.range_refused);h64(dt.range_access);h64(dt.range_address);h64(dt.range_size);
 e=T(pl,n,NULL,NULL,&sp,&pp,&pc,&pp,&pc,u);note(10,e);hp(&pp,&pc);} /* outputs written over the profile, as documented */
int main(int c,char**v){uint64_t seed=strtoull(v[1],0,0),n=strtoull(v[2],0,0);(void)c;for(int i=0;i<6;i++)ob[i]=malloc(obn[i]);
 for(uint64_t i=0;i<n;i++){rs=(seed<<40)^(i*UINT64_C(0x9E3779B97F4A7C15))^UINT64_C(0xD1B54A32D192ED03);for(int k=0;k<4;k++)rnd();H=UINT64_C(0xcbf29ce484222325);
#ifdef WS
 if(!(i&1)){memset(&ew,0xa5,sizeof ew);memset(&tw,0xa5,sizeof tw);memset(&gw.m5,0xa5,sizeof gw.m5);}
#endif
 render_case();g18_case();compute_case((i&31)==0);translate_case();printf("%016" PRIx64 "\n",H);}
 static const char*nm[11]={"ta_registers","fragment_registers","ta_descriptor","fragment_descriptor","M6 ta_program","M6 fragment_programs","compute_descriptor","compute_install","translate","translate_detail","translate_in_place"};
 printf("# depth_or_stencil calls %8" PRIu64 " accepted %8" PRIu64 " single-layer / layered\n",depth1,depthn);for(int f=0;f<11;f++)printf("# %-22s calls %8" PRIu64 " accepted %8" PRIu64 " codes %016" PRIx64 "\n",nm[f],tot[f],acc[f],rcs[f]);return 0;}
