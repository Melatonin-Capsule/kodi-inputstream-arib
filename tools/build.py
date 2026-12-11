#!/usr/bin/env python3
"""Build Android ARMv7 dependencies and the InputStream add-on."""
import argparse
import os
import subprocess
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]


def run(args,**kwargs):
    subprocess.run([str(x) for x in args],check=True,**kwargs)


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--ndk',default=os.environ.get('ANDROID_NDK_HOME'))
    parser.add_argument('--jobs',type=int,default=2)
    args=parser.parse_args()
    if not args.ndk:parser.error('Specify --ndk or ANDROID_NDK_HOME (NDK r21e)')
    ndk=Path(args.ndk).resolve();tool=ndk/'build/cmake/android.toolchain.cmake'
    if not tool.is_file():parser.error('Invalid NDK path')
    if '21.4.7075529' not in (ndk/'source.properties').read_text():parser.error('This recipe is pinned to NDK r21e / 21.4.7075529')
    run(['python3',ROOT/'tools/fetch_deps.py'])
    jobs=str(max(1,args.jobs));prefix=ROOT/'install/armeabi-v7a'
    cross=['-DCMAKE_TOOLCHAIN_FILE='+str(tool),'-DANDROID_ABI=armeabi-v7a','-DANDROID_PLATFORM=android-21','-DANDROID_STL=c++_shared']
    for name,options in [
        ('freetype',['-DBUILD_SHARED_LIBS=OFF',*['-DFT_DISABLE_'+n+'=ON' for n in ['ZLIB','BZIP2','PNG','HARFBUZZ','BROTLI']]]),
        ('libaribcaption',['-DARIBCC_USE_EMBEDDED_FREETYPE=OFF','-DFREETYPE_LIBRARY_RELEASE='+str(prefix/'lib/libfreetype.a'),'-DFREETYPE_INCLUDE_DIR_freetype2='+str(prefix/'include/freetype2'),'-DFREETYPE_INCLUDE_DIR_ft2build='+str(prefix/'include/freetype2'),'-DCMAKE_PREFIX_PATH='+str(prefix),'-DARIBCC_BUILD_TESTS=OFF','-DARIBCC_SHARED_LIBRARY=OFF','-DARIBCC_NO_EXCEPTIONS=ON','-DARIBCC_NO_RTTI=ON'])]:
        build=ROOT/'build'/name
        run(['cmake','-S',ROOT/'deps'/name,'-B',build,'-G','Ninja','-DCMAKE_BUILD_TYPE=Release','-DCMAKE_POSITION_INDEPENDENT_CODE=ON','-DCMAKE_INSTALL_LIBDIR=lib','-DCMAKE_INSTALL_PREFIX='+str(prefix),*cross,*options])
        run(['cmake','--build',build,'--parallel',jobs]);run(['cmake','--install',build])
    build=ROOT/'build/ffmpeg';build.mkdir(parents=True,exist_ok=True);bin_dir=ndk/'toolchains/llvm/prebuilt/linux-x86_64/bin';ff=ROOT/'install/ffmpeg-android'
    env=dict(os.environ,PKG_CONFIG_PATH=str(prefix/'lib/pkgconfig'),PKG_CONFIG_LIBDIR=str(prefix/'lib/pkgconfig'))
    run([ROOT/'deps/ffmpeg/configure','--prefix='+str(ff),'--disable-everything','--disable-autodetect','--disable-doc','--disable-debug','--disable-programs','--disable-avdevice','--disable-avfilter','--disable-postproc','--disable-swresample','--disable-swscale','--enable-pic','--enable-static','--disable-shared','--enable-network','--enable-libaribcaption','--enable-decoder=libaribcaption,dvbsub,mpeg2video,h264,hevc,aac,aac_latm,mp2,mp3,ac3,eac3','--enable-encoder=dvbsub','--enable-demuxer=mpegts','--enable-parser=mpegvideo,h264,hevc,aac,aac_latm,mpegaudio,ac3','--enable-bsf=extract_extradata,h264_mp4toannexb,hevc_mp4toannexb','--enable-protocol=http,tcp,udp,file','--pkg-config=pkg-config','--pkg-config-flags=--static','--enable-cross-compile','--target-os=android','--arch=arm','--cpu=cortex-a9','--cc='+str(bin_dir/'armv7a-linux-androideabi21-clang'),'--cxx='+str(bin_dir/'armv7a-linux-androideabi21-clang++'),'--ar='+str(bin_dir/'llvm-ar'),'--ranlib='+str(bin_dir/'llvm-ranlib'),'--nm='+str(bin_dir/'llvm-nm'),'--strip='+str(bin_dir/'llvm-strip'),'--extra-libs=-lc++_shared'],cwd=build,env=env)
    targets=[]
    for lib in ['avformat','avcodec','avutil']:targets.extend(['install-lib'+lib+'-static','install-lib'+lib+'-headers','install-lib'+lib+'-pkgconfig'])
    run(['make','-j'+jobs,*targets],cwd=build,env=env)
    run(['cmake','-S',ROOT,'-B',ROOT/'build/addon','-G','Ninja',*cross,'-DCMAKE_BUILD_TYPE=Release'])
    run(['cmake','--build',ROOT/'build/addon','--parallel',jobs])


if __name__=='__main__':main()
