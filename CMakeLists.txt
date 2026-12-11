cmake_minimum_required(VERSION 3.28)
project(inputstream_arib LANGUAGES C CXX)
set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(CMAKE_POSITION_INDEPENDENT_CODE ON)
set(CMAKE_CXX_VISIBILITY_PRESET hidden)
set(CMAKE_VISIBILITY_INLINES_HIDDEN ON)
set(KODI_SDK "${CMAKE_CURRENT_SOURCE_DIR}/deps/kodi-sdk/include" CACHE PATH "Kodi 21.2 SDK headers")
set(ARIB_PREFIX "${CMAKE_CURRENT_SOURCE_DIR}/install/armeabi-v7a" CACHE PATH "ARIB renderer dependencies")
set(FFMPEG_PREFIX "${CMAKE_CURRENT_SOURCE_DIR}/install/ffmpeg-android" CACHE PATH "Minimal FFmpeg")
file(GLOB_RECURSE ADDON_SOURCES CONFIGURE_DEPENDS source/src/*.cpp)
add_library(inputstream.arib SHARED ${ADDON_SOURCES})
target_include_directories(inputstream.arib PRIVATE ${KODI_SDK} ${KODI_SDK}/kodi
    ${FFMPEG_PREFIX}/include ${ARIB_PREFIX}/include)
target_compile_definitions(inputstream.arib PRIVATE TARGET_ANDROID TARGET_LINUX TARGET_POSIX BUILD_KODI_ADDON
    ADDON_GLOBAL_VERSION_GENERAL_USED ADDON_GLOBAL_VERSION_FILESYSTEM_USED
    ADDON_GLOBAL_VERSION_NETWORK_USED ADDON_INSTANCE_VERSION_INPUTSTREAM_USED
    FFMPEGDIRECT_VERSION=0.1.0 __STDC_CONSTANT_MACROS __STDC_FORMAT_MACROS)
set_target_properties(inputstream.arib PROPERTIES PREFIX "" OUTPUT_NAME "inputstream.arib")
target_link_libraries(inputstream.arib PRIVATE
    ${FFMPEG_PREFIX}/lib/libavformat.a ${FFMPEG_PREFIX}/lib/libavcodec.a ${FFMPEG_PREFIX}/lib/libavutil.a
    ${ARIB_PREFIX}/lib/libaribcaption.a ${ARIB_PREFIX}/lib/libfreetype.a m z log)
target_link_options(inputstream.arib PRIVATE -Wl,--exclude-libs,ALL -Wl,--no-undefined
    -Wl,--version-script=${CMAKE_CURRENT_SOURCE_DIR}/exports.map -Wl,-Bsymbolic)
