#!/usr/bin/env python3
"""Package the add-on, optional playlist helper and corresponding sources."""
import argparse
import hashlib
import json
import shutil
import struct
import subprocess
import tarfile
import zipfile
from pathlib import Path
from xml.etree import ElementTree

ROOT = Path(__file__).resolve().parents[1]


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--library', type=Path, default=ROOT/'build/addon/inputstream.arib.so')
    args = parser.parse_args()
    binary = args.library.read_bytes()
    if binary[:7] != b'\x7fELF\x01\x01\x01' or struct.unpack_from('<H', binary, 18)[0] != 40:
        raise ValueError('Expected an ELF32 little-endian ARM library')
    metadata = ElementTree.parse(ROOT/'packaging/addon.xml').getroot()
    version = metadata.attrib['version']
    dist = ROOT/'dist'
    dist.mkdir(exist_ok=True)
    stage = ROOT/'build/package/inputstream.arib'
    if stage.exists():
        shutil.rmtree(stage)
    stage.mkdir(parents=True)
    shutil.copy2(args.library, stage/'inputstream.arib.so')
    shutil.copy2(ROOT/'packaging/addon.xml', stage/'addon.xml')
    resources = ROOT/'source/inputstream.ffmpegdirect'
    for name in ['icon.png', 'fanart.jpg']:
        shutil.copy2(resources/name, stage/name)
    shutil.copytree(resources/'resources', stage/'resources')
    shutil.copytree(ROOT/'licenses', stage/'licenses')
    for name in ['README.md', 'README.zh-CN.md', 'README.en.md', 'NOTICE', 'LICENSE.md']:
        shutil.copy2(ROOT/name, stage/name)
    addon = dist/f'inputstream.arib-{version}-android-armv7.zip'
    with zipfile.ZipFile(addon, 'w', zipfile.ZIP_DEFLATED, compresslevel=9) as archive:
        for path in sorted(stage.rglob('*')):
            if path.is_file():
                archive.write(path, path.relative_to(stage.parent))
    with zipfile.ZipFile(addon) as archive:
        if archive.testzip() is not None or archive.read('inputstream.arib/inputstream.arib.so') != binary:
            raise RuntimeError('Invalid add-on archive')

    selection = dist/'service.arib.recordings-0.1.0.zip'
    with zipfile.ZipFile(selection, 'w', zipfile.ZIP_DEFLATED, compresslevel=9) as archive:
        archive.write(ROOT/'packaging/recording-service.xml', 'service.arib.recordings/addon.xml')
        for name in ['recording_service.py', 'recording_subtitles.py']:
            archive.write(ROOT/'resources'/name, 'service.arib.recordings/'+name)
        archive.write(ROOT/'LICENSE.md', 'service.arib.recordings/LICENSE.md')

    helper = dist/f'kodi-arib-playlist-{version}.tar.gz'
    with tarfile.open(helper, 'w:gz') as archive:
        for name in ['playlist_server.py', 'examples/playlist.env', 'packaging/kodi-arib-playlist.service',
                     'README.md', 'README.zh-CN.md', 'README.en.md', 'LICENSE.md', 'NOTICE']:
            archive.add(ROOT/name, arcname='kodi-arib-playlist/'+name)

    source = dist/f'kodi-inputstream-arib-{version}-sources.tar.gz'
    tracked = subprocess.check_output(['git', 'ls-files', '-z'], cwd=ROOT).decode().split('\0')
    def clean(info):
        info.uid = info.gid = 0
        info.uname = info.gname = ''
        return info
    with tarfile.open(source, 'w:gz') as archive:
        base = f'kodi-inputstream-arib-{version}'
        for name in tracked:
            if name:
                archive.add(ROOT/name, arcname=base+'/'+name, filter=clean)
        for name in ['ffmpeg', 'libaribcaption', 'freetype', 'kodi-sdk']:
            archive.add(ROOT/'deps'/name, arcname=base+'/deps/'+name, filter=clean)

    manifest = dict(json.loads((ROOT/'sources.lock.json').read_text()),
                    library_sha256=sha256(args.library),
                    project_revision=subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip())
    manifest_file = dist/'build-manifest.json'
    manifest_file.write_text(json.dumps(manifest, indent=2)+'\n')
    assets = [addon, selection, helper, source, manifest_file]
    (dist/'SHA256SUMS').write_text(''.join(sha256(path)+'  '+path.name+'\n' for path in assets))
    for path in assets:
        print(path.name, path.stat().st_size)


if __name__ == '__main__':
    main()
