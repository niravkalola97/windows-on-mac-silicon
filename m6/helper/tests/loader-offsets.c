/* Compiled for Windows on Arm: fails to compile if the offsets seen in the finished vulkan-1.dll's ARM code are wrong. */
#include "loader_common.h"
#include "loader.h"
#include <stddef.h>
_Static_assert(offsetof(struct loader_instance_dispatch_table, phys_dev_ext) == 0x328, "PhysDevExtTramp0");
_Static_assert(offsetof(struct loader_instance_dispatch_table, phys_dev_ext) + 8 * 249 == 0xaf0, "PhysDevExtTramp249");
_Static_assert(offsetof(struct loader_physical_device_tramp, phys_dev) == 0x18, "tramp phys_dev");
_Static_assert(offsetof(struct loader_physical_device_term, this_icd_term) == 0x8, "term icd");
_Static_assert(offsetof(struct loader_physical_device_term, phys_dev) == 0x10, "term phys_dev");
_Static_assert(offsetof(struct loader_icd_term, phys_dev_ext) + 8 * 249 == 0xb08, "PhysDevExtTermin249");
_Static_assert(offsetof(struct loader_dev_dispatch_table, ext_dispatch) + 8 * 249 == EXT249, "vkdev_ext249");
