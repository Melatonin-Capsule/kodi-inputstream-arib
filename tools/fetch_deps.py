#!/usr/bin/env python3
"""Fetch verified native sources and the pinned Kodi SDK headers."""
import hashlib
import shutil
import subprocess
import tarfile
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SDK_REVISION = 'd1a1d48c3cb3722d39264ffdd8132f755ffecd27'
DEPENDENCIES = [
 ('ffmpeg','ffmpeg-6.0.1.tar.gz','https://ffmpeg.org/releases/ffmpeg-6.0.1.tar.gz','375fd8abab657d18578554927d23abfc9cb3b6794bd9839330230cf5f9fcea26'),
 ('libaribcaption','libaribcaption-1.1.2.tar.gz','https://codeload.github.com/xqq/libaribcaption/tar.gz/refs/tags/v1.1.2','649b50bde99272b97c66af2a8400163e2f84eae072d252daa26baaaf0866a1c2'),
 ('freetype','freetype-2.13.2.tar.xz','https://download.savannah.gnu.org/releases/freetype/freetype-2.13.2.tar.xz','12991c4e55c506dd7f9b765933e62fd2be2e06d421505d7950a132e4f1bb484d'),
]


def main():
    (ROOT/'.cache').mkdir(exist_ok=True)
    (ROOT/'deps').mkdir(exist_ok=True)
    for name,filename,url,expected in DEPENDENCIES:
        target=ROOT/'deps'/name;marker=target/'.source-ready'
        if marker.exists() and marker.read_text().strip()==expected:continue
        archive=ROOT/'.cache'/filename
        if not archive.exists():
            temporary=archive.with_suffix('.part')
            with urllib.request.urlopen(url,timeout=60) as source,temporary.open('wb') as dest:shutil.copyfileobj(source,dest)
            temporary.replace(archive)
        if hashlib.sha256(archive.read_bytes()).hexdigest()!=expected:raise RuntimeError('SHA-256 mismatch: '+filename)
        if target.exists():raise RuntimeError('Incomplete dependency directory: '+name)
        with tarfile.open(archive,'r:*') as tar:
            prefix=tar.getnames()[0].split('/')[0];tar.extractall(ROOT/'deps',filter='data')
        extracted=ROOT/'deps'/prefix
        if extracted!=target:extracted.rename(target)
        if name=='ffmpeg':subprocess.run(['patch','-p1','-i',str(ROOT/'patches/ffmpeg-6.0.1-libaribcaption.patch')],cwd=target,check=True)
        marker.write_text(expected+'\n');print(name+': verified')
    sdk=ROOT/'deps/kodi-sdk'
    if not (sdk/'.source-revision').exists():
        temporary=ROOT/'deps/kodi-sdk-fetch'
        if temporary.exists():raise RuntimeError('Remove incomplete deps/kodi-sdk-fetch before retrying')
        subprocess.run(['git','clone','--depth','1','--filter=blob:none','--sparse','--branch','21.2-Omega','https://github.com/xbmc/xbmc.git',str(temporary)],check=True)
        revision=subprocess.check_output(['git','rev-parse','HEAD'],cwd=temporary,text=True).strip()
        if revision!=SDK_REVISION:raise RuntimeError('Unexpected Kodi SDK revision')
        subprocess.run(['git','sparse-checkout','set','xbmc/addons/kodi-dev-kit/include'],cwd=temporary,check=True)
        sdk.mkdir(exist_ok=True)
        shutil.copytree(temporary/'xbmc/addons/kodi-dev-kit/include',sdk/'include')
        shutil.copy2(temporary/'LICENSE.md',sdk/'LICENSE.md');(sdk/'.source-revision').write_text(revision+'\n');shutil.rmtree(temporary)
    if (sdk/'.source-revision').read_text().strip()!=SDK_REVISION:raise RuntimeError('Unexpected prepared SDK revision')


if __name__=='__main__':main()
