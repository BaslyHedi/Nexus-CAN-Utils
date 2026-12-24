# SPDX-License-Identifier: Apache-2.0
# SPDX-FileCopyrightText: 2026 Hedi Basly
#
# The tests of the shared code, on the PC (SW-21, SW-22). From the root of the repository:
#   git submodule update --init
#   cmake -S tests -B build -G Ninja && cmake --build build && ctest --test-dir build --output-on-failure

cmake_minimum_required(VERSION 3.25)
project(nexus_common_tests LANGUAGES C CXX)

set(_root ${CMAKE_CURRENT_LIST_DIR}/..)
if(NOT EXISTS ${_root}/third_party/doctest/doctest/doctest.h)
  message(FATAL_ERROR "doctest is missing. Run: git submodule update --init")
endif()
find_package(Python3 REQUIRED COMPONENTS Interpreter)
add_subdirectory(${_root}/cyphal cyphal)
add_subdirectory(${_root}/stm32 stm32)

# One source per line: a new test file adds one line here.
add_executable(common_tests
  main.cpp
  contract_checks.c
  ${_root}/cyphal/tests/transfer_crc_checks.cpp
  ${_root}/cyphal/tests/transport_tests.cpp
  ${_root}/cyphal/tests/types_tests.cpp)
target_include_directories(common_tests PRIVATE ${_root}/stm32/reference)
target_include_directories(common_tests SYSTEM PRIVATE ${_root}/third_party/doctest)
target_link_libraries(common_tests PRIVATE nexus_cyphal nexus_stm32)
# The sanitizers: what a target would do silently fails here.
target_compile_options(common_tests PRIVATE -g -Wall -Wextra -Wconversion -Wshadow -Werror
  -fsanitize=address,undefined -fno-sanitize-recover=all)
target_link_options(common_tests PRIVATE -fsanitize=address,undefined)
set_source_files_properties(contract_checks.c PROPERTIES COMPILE_OPTIONS "-Wno-unused-const-variable")

enable_testing()
add_test(NAME common_tests COMMAND common_tests)
add_test(NAME stm32_tools COMMAND ${Python3_EXECUTABLE} -m unittest discover -s ${_root}/stm32/tests)
