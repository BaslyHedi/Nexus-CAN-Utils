# SPDX-License-Identifier: Apache-2.0
# SPDX-FileCopyrightText: 2026 Hedi Basly
#
# The contract between the bootloader and the application as the target nexus_stm32 (SW-12, SW-22): plain
# C headers, included as nexus_stm32/<name>.h.

add_library(nexus_stm32 INTERFACE)
target_include_directories(nexus_stm32 INTERFACE ${CMAKE_CURRENT_LIST_DIR}/include)
