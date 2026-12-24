# SPDX-License-Identifier: Apache-2.0
# SPDX-FileCopyrightText: 2026 Hedi Basly
#
# The in-house Cyphal stack as the target nexus_cyphal (SW-02, SW-22). Header-only: it is compiled with
# the options of the program that links it. Include as nexus/cyphal/<name>.hpp.

add_library(nexus_cyphal INTERFACE)
target_compile_features(nexus_cyphal INTERFACE cxx_std_17)
target_include_directories(nexus_cyphal INTERFACE ${CMAKE_CURRENT_LIST_DIR}/include)
