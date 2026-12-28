/* What our graphics driver reports for the M6 MacBook Pro (J804, T8152), given to Mesa's own acceptance checks:
 * the calls agx_device_d3dkmt.c and agx_open_device() make before the first GPU use. Runs on the Mac; no GPU, no Windows. */
#include "agx_chip.h"
#include "agx_d3dkmt_core.h"
#include "agxw_agx3_params.h"
#include "agxw_profile.h"
#include <stdio.h>
#include <string.h>
static int bad, n;
#define CHECK(c) do { n++; if (!(c)) { bad++; printf("FAIL line %d: %s\n", __LINE__, #c); } } while (0)
static bool accepts(const struct drm_asahi_params_global *p) { return agx_params_driver_supported(p) || agx_params_m5_supported(p) || agx_params_g18g_bringup_supported(p); }
int main(void)
{
   const struct agxw_hardware_profile *prof = agxw_profile_lookup(AGXW_PROFILE_J804); CHECK(prof != NULL);
   /* 2 clusters of 6 cores on 1 die; every revision byte and every core mask; ioreg on this Mac shows G18 'G', 2 groups, masks 63 and 63 (0xfff) */
   for (unsigned rev = 0; rev < 256; rev++) for (unsigned m = 1; m < 4096; m++) {
      struct agxw_g17_params_identity id = {.id_version = 0x0C020000u | rev << 8, .id_counts_1 = ID_COUNTS, .core_masks = {m, 0, 0}};
      struct agxw_g17_params_global k; const bool known = (rev & 0xf) <= 1 && (rev >> 4) <= 2; /* A0 A1 B0 B1 C0 C1: the driver's own rule */
      const bool built = agxw_g17_params_build(&id, prof, &k) == AGXW_G17_PARAMS_OK; CHECK(built == known); if (!built) continue;
      struct agxw_adapter_identity a; memset(&a, 0, sizeof a); agxw_g17_params_identity_fill(&k, &a);
      struct drm_asahi_params_global p; memset(&p, 0, sizeof p); CHECK(sizeof k <= sizeof p); memcpy(&p, &k, sizeof k);
      if (m == 4095 && rev == 0x10) printf("chip 0x%x G%u%c rev 0x%x, %u die, %u x %u cores, HAL %u, USC %u, features 0x%llx -> %s\n", p.chip_id, p.gpu_generation, p.gpu_variant, p.gpu_revision, p.num_dies, p.num_clusters_total, p.num_cores_per_cluster, p.gpu_hal_generation, p.usc_generation, (unsigned long long)p.features, agx_chip_name(agx_chip_from_params(&p)));
      CHECK(agx_d3dkmt_params_match_identity(&a, p.chip_id, p.gpu_generation, p.gpu_variant, p.gpu_revision));
      struct agxw_va_layout va; CHECK(agxw_va_layout_from_params_ex(p.gpu_generation, p.gpu_variant, p.vm_start, p.vm_end, p.vm_kernel_min_size, &va) == 0);
      p.features = agx_d3dkmt_published_features(p.features, true);
      CHECK(agx_chip_from_params(&p) == AGX_CHIP_G18G); CHECK(accepts(&p)); CHECK(agx_params_g18g_bringup_supported(&p));
      /* and it must still refuse what is not this chip */
      struct drm_asahi_params_global q = p; q.chip_id = 0x8142; CHECK(!accepts(&q)); q = p; q.num_dies = 2; CHECK(!accepts(&q)); q = p; q.gpu_hal_generation = 400; CHECK(!accepts(&q)); q = p; q.usc_generation = 2; CHECK(!accepts(&q));
   }
   struct agxw_g17_params_identity m5 = {.id_version = 0x0B022000u, .id_counts_1 = ID_COUNTS, .core_masks = {0xfff, 0, 0}}; struct agxw_g17_params_global k; CHECK(agxw_g17_params_build(&m5, prof, &k) != AGXW_G17_PARAMS_OK);
   printf("%s: %d checks, %d failed\n", bad ? "FAIL" : "PASS", n, bad); return bad != 0;
}
