/*
 * SPDX-License-Identifier: Apache-2.0
 * SPDX-FileCopyrightText: 2026 Hedi Basly
 */

/* The headers of stm32/ compile as C, and their layouts are the ones of SW-17 and SW-18. */

#include <stddef.h>

#include "nexus_stm32/hand_off.h"
#include "nexus_stm32/image_record.h"
#include "nexus_stm32/memory_map.h"
#include "nexus_stm32_reference/hand_off.h"

_Static_assert(sizeof(nexus_hand_off_t) == 268, "hand-off: 268 bytes, no padding");
_Static_assert(offsetof(nexus_hand_off_t, server_node_id) == 4, "hand-off: the server at 4");
_Static_assert(offsetof(nexus_hand_off_t, path_length) == 5, "hand-off: the length of the path at 5");
_Static_assert(offsetof(nexus_hand_off_t, path) == 8, "hand-off: the path at 8");
_Static_assert(offsetof(nexus_hand_off_t, crc) == 264, "hand-off: the CRC at 264");
_Static_assert(sizeof(nexus_hand_off_t) <= NEXUS_HANDOFF_LENGTH, "hand-off: the record fits its region");
_Static_assert(sizeof(nexus_reference_short) == sizeof(nexus_hand_off_t), "reference: one record");
_Static_assert(sizeof(nexus_reference_long) == sizeof(nexus_hand_off_t), "reference: one record");
_Static_assert(NEXUS_RECORD_IMAGE_CRC_OFFSET == NEXUS_RECORD_IMAGE_LENGTH_OFFSET + 4, "record: the CRC follows the length");
_Static_assert(NEXUS_RECORD_IMAGE_CRC_OFFSET + 4 <= NEXUS_VERSION_SIZE, "record: the fields are inside it");
