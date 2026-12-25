/*
 * SPDX-License-Identifier: Apache-2.0
 * SPDX-FileCopyrightText: 2026 Hedi Basly
 */

/**
 * @file      stm32/include/nexus_stm32/start_record.h
 * @brief     The record that counts the starts which the application has not confirmed.
 *
 * Element:   none, the contract between the bootloader and the application
 * Decisions: SW-10, SW-22, SW-24
 *
 * The record is at NEXUS_START_RECORD_ORIGIN (memory_map.h), in the backup SRAM. The FBL adds 1 to it
 * before each start of the application. It is valid when the magic is right and count_inverted is
 * ~count. A record that is not valid counts as 0 starts: that is what a power loss leaves.
 *
 * To clear it, write 0 to the magic: the application does it to confirm its start, the FBL when a
 * downloaded image is valid. The access is the one of hand_off.h: the clock of the backup SRAM, the
 * write access to the backup domain, and whole words.
 */

#ifndef NEXUS_STM32_START_RECORD_H
#define NEXUS_STM32_START_RECORD_H

#include <stdint.h>

/* "NXST" in a memory dump. */
#define NEXUS_START_RECORD_MAGIC 0x5453584EUL

typedef struct {
    uint32_t magic;
    uint32_t count;          /* starts without a confirmation */
    uint32_t count_inverted; /* ~count */
} nexus_start_record_t;

#endif
