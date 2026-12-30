# Builds Dream's receiver as the library SDRME_SDR loads (see build_drm_lib.sh, which puts this file and src/ over
# a copy of Dream's source). SPDX-License-Identifier: GPL-3.0-or-later
cmake_minimum_required(VERSION 3.18)
project(sdrmedrm LANGUAGES C CXX)
set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(CMAKE_POSITION_INDEPENDENT_CODE ON)
set(CMAKE_CXX_VISIBILITY_PRESET hidden)
set(CMAKE_C_VISIBILITY_PRESET hidden)
if(NOT CMAKE_BUILD_TYPE)
  set(CMAKE_BUILD_TYPE Release)
endif()

add_library(dream SHARED src/sdrme/drm_api.cpp src/sdrme/aac_library.cpp)
include(cmake/Sources.cmake)          # Dream's own list, minus the parts build_drm_lib.sh takes out
if(WIN32)
  target_sources(dream PRIVATE src/windows/Pacer.cpp src/windows/platform_util.cpp)
  target_compile_definitions(dream PRIVATE UNICODE _UNICODE NOMINMAX _USE_MATH_DEFINES)
  target_link_libraries(dream PRIVATE ws2_32)
  # Windows' headers first, before Dream's headers bring std::byte into the global namespace
  target_compile_options(dream PRIVATE "$<$<COMPILE_LANGUAGE:CXX>:-includewinsock2.h>")
else()
  target_sources(dream PRIVATE src/linux/Pacer.cpp)
  target_compile_definitions(dream PRIVATE HAVE_DLFCN_H HAVE_MEMORY_H HAVE_STDLIB_H HAVE_STRINGS_H HAVE_STRING_H
    STDC_HEADERS HAVE_INTTYPES_H HAVE_SYS_STAT_H HAVE_SYS_TYPES_H HAVE_UNISTD_H)
  target_link_options(dream PRIVATE -Wl,--no-undefined)
endif()
target_compile_definitions(dream PRIVATE NO_QT EXECUTABLE_NAME=dream HAVE_STDINT_H)
target_compile_options(dream PRIVATE -w -ffunction-sections -fdata-sections)
target_link_options(dream PRIVATE -Wl,--gc-sections)
target_include_directories(dream PRIVATE . src "${FFTW_DIR}/include")
find_package(Threads REQUIRED)
target_link_libraries(dream PRIVATE "${FFTW_DIR}/lib/libfftw3.a" Threads::Threads ${CMAKE_DL_LIBS})
set_target_properties(dream PROPERTIES PREFIX "lib" OUTPUT_NAME "sdrmedrm")
