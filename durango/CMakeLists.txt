# OpenBOR-Durango : OpenBOR pour Xbox One (appli UWP, mode développeur)
# Configuration : voir build.ps1
cmake_minimum_required(VERSION 3.22)
project(OpenBOR C CXX)

set(OB ${CMAKE_CURRENT_SOURCE_DIR}/../openbor/engine)

file(GLOB         SRC_OBOR ${OB}/*.c)
file(GLOB_RECURSE SRC_CORE ${OB}/source/*.c)
list(FILTER SRC_CORE EXCLUDE REGEX ".*test.*")
list(FILTER SRC_CORE EXCLUDE REGEX ".*/webmlib/.*")
file(GLOB         SRC_SDL  ${OB}/sdl/*.c)
list(FILTER SRC_SDL EXCLUDE REGEX ".*gl\\.c$")

set(SRC_DURANGO
  src/durango_c.c
  src/durango_winrt.cpp
  src/SDL_winrt_main_NonXAML.cpp
)

set(VCPKG_UWP "$ENV{VCPKG_ROOT}/installed/x64-uwp" CACHE PATH "Bibliotheques vcpkg x64-uwp")
set(CERT_THUMBPRINT "" CACHE STRING "Empreinte du certificat de signature (magasin CurrentUser\\My)")
if(NOT CERT_THUMBPRINT)
  message(FATAL_ERROR "Donner -DCERT_THUMBPRINT=<empreinte> (voir build.ps1)")
endif()
set(DLLS
  ${VCPKG_UWP}/bin/SDL2.dll ${VCPKG_UWP}/bin/libpng16.dll ${VCPKG_UWP}/bin/libz.dll
  ${VCPKG_UWP}/bin/ogg.dll ${VCPKG_UWP}/bin/vorbis.dll ${VCPKG_UWP}/bin/vorbisfile.dll)
file(GLOB ASSETS Assets/*.png)

add_executable(OpenBOR WIN32 ${SRC_OBOR} ${SRC_CORE} ${SRC_SDL} ${SRC_DURANGO}
  Package.appxmanifest ${ASSETS} ${DLLS})

set_property(SOURCE ${ASSETS} PROPERTY VS_DEPLOYMENT_CONTENT 1)
set_property(SOURCE ${ASSETS} PROPERTY VS_DEPLOYMENT_LOCATION "Assets")
set_property(SOURCE ${DLLS}   PROPERTY VS_DEPLOYMENT_CONTENT 1)

# C++/CX seulement pour les deux fichiers Windows Runtime
set_source_files_properties(src/durango_winrt.cpp src/SDL_winrt_main_NonXAML.cpp PROPERTIES COMPILE_FLAGS "/ZW /EHsc")
set_target_properties(OpenBOR PROPERTIES VS_WINRT_COMPONENT FALSE)

target_compile_definitions(OpenBOR PRIVATE
  WIN SDL=1 DURANGO OV_EXCLUDE_STATIC_CALLBACKS
  _CRT_SECURE_NO_WARNINGS _CRT_NONSTDC_NO_WARNINGS WIN32_LEAN_AND_MEAN NOMINMAX)
target_compile_options(OpenBOR PRIVATE /sdl- $<$<COMPILE_LANGUAGE:C>:/std:c11 /W0 /utf-8>)

target_include_directories(OpenBOR PRIVATE
  src compat
  ${OB} ${OB}/source ${OB}/source/gamelib ${OB}/source/gfxlib ${OB}/source/openborscript
  ${OB}/source/pnglib ${OB}/source/preprocessorlib ${OB}/source/ramlib ${OB}/source/randlib
  ${OB}/source/scriptlib ${OB}/source/tracelib2 ${OB}/source/webmlib ${OB}/sdl
  ${VCPKG_UWP}/include ${VCPKG_UWP}/include/SDL2)

target_link_libraries(OpenBOR PRIVATE
  ${VCPKG_UWP}/lib/SDL2.lib ${VCPKG_UWP}/lib/libpng16.lib ${VCPKG_UWP}/lib/libz.lib
  ${VCPKG_UWP}/lib/vorbisfile.lib ${VCPKG_UWP}/lib/vorbis.lib ${VCPKG_UWP}/lib/ogg.lib
  vccorlib.lib msvcrt.lib WindowsApp.lib)
# vccorlib doit passer avant msvcrt (C++/CX)
target_link_options(OpenBOR PRIVATE /NODEFAULTLIB:vccorlib.lib /NODEFAULTLIB:msvcrt.lib)

set_target_properties(OpenBOR PROPERTIES
  VS_GLOBAL_PackageCertificateThumbprint "${CERT_THUMBPRINT}"
  VS_GLOBAL_AppxPackageSigningEnabled "true"
  VS_GLOBAL_AppxBundle "Never"
  VS_GLOBAL_GenerateAppInstallerFile "False"
  VS_GLOBAL_AppxPackageDir "${CMAKE_CURRENT_SOURCE_DIR}/../build/paquets/")
