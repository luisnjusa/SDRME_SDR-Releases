# One shared library with the SoapySDR C API and the SoapyRemote client linked in (no plugin files to find at run time).
# Used by ../build_soapy_remote.sh, which passes SOAPYSDR_SRC and SOAPYREMOTE_SRC (the pinned upstream checkouts).
cmake_minimum_required(VERSION 3.16)
project(sdrme_soapy_remote CXX)
set(CMAKE_CXX_STANDARD 11)
set(CMAKE_CXX_VISIBILITY_PRESET hidden)
set(CMAKE_VISIBILITY_INLINES_HIDDEN ON)
set(CMAKE_POSITION_INDEPENDENT_CODE ON)
find_package(Threads REQUIRED)

set(S ${SOAPYSDR_SRC}/lib)
set(C ${SOAPYREMOTE_SRC}/client)
set(R ${SOAPYREMOTE_SRC}/common)

set(SOAPY_SDR_VERSION "0.8.1")
configure_file(${S}/Version.in.cpp Version.cpp @ONLY)

if(WIN32)
  set(HAS_WINSOCK2_H 1)
  set(HAS_WS2TCPIP_H 1)
else()
  foreach(h NETDB_H UNISTD_H NETINET_IN_H NETINET_TCP_H SYS_TYPES_H SYS_SOCKET_H ARPA_INET_H IFADDRS_H NET_IF_H FCNTL_H)
    set(HAS_${h} 1)
  endforeach()
endif()
# Upstream puts its Winsock code (WSAStartup, ioctlsocket, error texts, gethostid) under _MSC_VER; MinGW needs it too
set(P ${CMAKE_CURRENT_BINARY_DIR}/patched)
foreach(f common/SoapySocketDefs.in.hpp common/SoapyInfoUtils.in.cpp common/SoapyRPCSocket.cpp client/DiscoverServers.cpp)
  file(READ ${SOAPYREMOTE_SRC}/${f} text)
  string(REPLACE "_MSC_VER" "_WIN32" patched "${text}")
  if(patched STREQUAL text)
    message(FATAL_ERROR "${f}: nothing to patch; check it against the pinned SoapyRemote commit")
  endif()
  get_filename_component(name ${f} NAME)
  file(CONFIGURE OUTPUT ${P}/${name} CONTENT "${patched}" @ONLY NEWLINE_STYLE LF)
endforeach()
configure_file(${P}/SoapySocketDefs.in.hpp SoapySocketDefs.hpp)
configure_file(${P}/SoapyInfoUtils.in.cpp SoapyInfoUtils.cpp @ONLY)

set(IFADDRS ${R}/SoapyIfAddrsUnix.cpp)
if(WIN32)
  set(IFADDRS ${R}/SoapyIfAddrsWindows.cpp)
endif()

add_library(soapyremote SHARED
  modules_stub.cpp ${CMAKE_CURRENT_BINARY_DIR}/Version.cpp ${CMAKE_CURRENT_BINARY_DIR}/SoapyInfoUtils.cpp
  ${S}/Device.cpp ${S}/Factory.cpp ${S}/Registry.cpp ${S}/Types.cpp ${S}/NullDevice.cpp ${S}/Logger.cpp ${S}/Errors.cpp
  ${S}/Formats.cpp ${S}/ConverterRegistry.cpp ${S}/DefaultConverters.cpp ${S}/TypesC.cpp ${S}/ModulesC.cpp
  ${S}/VersionC.cpp ${S}/DeviceC.cpp ${S}/FactoryC.cpp ${S}/LoggerC.cpp ${S}/TimeC.cpp ${S}/ErrorsC.cpp ${S}/FormatsC.cpp
  ${S}/ConvertersC.cpp
  ${C}/Registration.cpp ${C}/Settings.cpp ${C}/Streaming.cpp ${C}/LogAcceptor.cpp ${C}/ClientStreamData.cpp
  ${P}/DiscoverServers.cpp
  ${R}/SoapyURLUtils.cpp ${P}/SoapyRPCSocket.cpp ${R}/SoapyRPCPacker.cpp ${R}/SoapyRPCUnpacker.cpp
  ${R}/SoapyStreamEndpoint.cpp ${R}/SoapyHTTPUtils.cpp ${R}/SoapySSDPEndpoint.cpp ${R}/SoapyIfAddrs.cpp
  ${R}/SoapyMDNSEndpointNone.cpp ${IFADDRS})
target_include_directories(soapyremote PRIVATE ${SOAPYSDR_SRC}/include ${S} ${C} ${R} ${CMAKE_CURRENT_BINARY_DIR})
target_compile_definitions(soapyremote PRIVATE SOAPY_SDR_DLL_EXPORTS)
target_link_libraries(soapyremote PRIVATE Threads::Threads ${CMAKE_DL_LIBS})
if(WIN32)
  target_compile_definitions(soapyremote PRIVATE NOMINMAX _WIN32_WINNT=0x0601)
  target_link_libraries(soapyremote PRIVATE ws2_32 iphlpapi)
  target_link_options(soapyremote PRIVATE -static)
else()
  # libstdc++ / libgcc inside: works whatever libstdc++ the frozen bridge or the distro brings
  target_link_options(soapyremote PRIVATE -static-libstdc++ -static-libgcc -Wl,--exclude-libs,ALL)
endif()
