# ARIB Caption Bridge for Kodi

[日本語](README.md) | [简体中文](README.zh-CN.md) | [English](README.en.md)

An experimental Android Kodi InputStream add-on that turns **ARIB STD-B24 broadcast captions** into selectable bitmap subtitles. Add-on ID: `inputstream.arib`.

Install an add-on ZIP without rebuilding the Kodi APK. ARIB → DVB subtitle conversion runs on the playback device; original video and audio are not re-encoded.

## Requirements

| Component | Tested configuration |
| --- | --- |
| Kodi | **21.2 Omega / InputStream API 3.3.0** |
| Published ZIP | **Android ARMv7 / armeabi-v7a, 32-bit** |
| Device | Xiaomi TV, Android 14, 32-bit Kodi |
| Input | Mirakurun MPEG-TS retaining ARIB captions |
| Rendering | Android Japanese fonts, libaribcaption / FreeType |

**This ZIP is not for ARM64 Kodi, Windows, Linux or other Kodi versions.** A 64-bit TV CPU can still run a 32-bit Kodi application; the application architecture is what matters. Japanese fonts are not bundled.

## Installation and playback

1. Download `inputstream.arib-0.1.2-android-armv7.zip` from [Releases](https://github.com/Melatonin-Capsule/kodi-inputstream-arib/releases).
2. Allow unknown sources in Kodi if needed, then use Add-ons → Install from ZIP file.
3. Enable **ARIB Caption Bridge** under My add-ons → VideoPlayer InputStream.
4. Add these properties to the M3U used by IPTV Simple Client. Replace the hostname and service IDs with your own.

```m3u
#EXTM3U
#EXTINF:-1,NHK BS (example)
#KODIPROP:inputstream=inputstream.arib
#KODIPROP:inputstream.arib.open_mode=curl
#KODIPROP:inputstream.arib.is_realtime_stream=true
#KODIPROP:inputstream.arib.program_number=101
http://mirakurun.local:40772/api/services/400101/stream
```

`program_number` is the broadcast `serviceId`; the URL uses Mirakurun's composite `id`. Here they are `101` and `400101`. Actual IDs vary by region and service. The URL must be reachable from Kodi.

Reopen the channel, enable subtitles and select **Japanese ARIB captions (bitmap)**. Test with a captioned programme. The input must retain ARIB data; captions removed by an intermediate service cannot be recovered.

## Recording captions (0.1.2 and later)

The add-on also handles files opened directly with `.ts`, `.m2ts` or `.mts` extensions. Select **Japanese ARIB captions (bitmap)** from the subtitle menu.

For automatic selection, also install `service.arib.recordings-0.1.0.zip` from the same release and enable **ARIB Recording Subtitles**. This helper selects broadcast captions once when an NFS, SMB or local recording starts, even when a default SRT / ASS sidecar exists. Later manual subtitle choices are left alone.

Recording mode enables pausing and seeking. Original media and sidecars are unchanged. Recordings without ARIB do not acquire broadcast captions. The selection helper leaves HTTP live streams alone; MP4 / MKV are not automatically routed by extension.

## Optional M3U helper

`playlist_server.py` adds the InputStream properties to Mirakurun's existing M3U. It preserves media URLs, channel metadata, logos and the XMLTV URL. It does not open a tuner or process media and only needs the Python standard library.

```bash
MIRAKURUN_URL=http://127.0.0.1:40772 \
MIRAKURUN_PUBLIC_URL=http://mirakurun.local:40772 \
ARIB_PLAYLIST_BIND=0.0.0.0 \
python3 playlist_server.py
```

Set IPTV Simple Client's M3U URL to `http://<helper-host>:40776/playlist.m3u`. `MIRAKURUN_PUBLIC_URL` must be an HTTP origin reachable from Kodi. The default listen address is `127.0.0.1:40776`; `/health` provides a health check. Playlists are cached for 30 seconds, with the last good playlist returned during upstream failures.

See [examples/playlist.env](examples/playlist.env) and the [systemd unit](packaging/kodi-arib-playlist.service) for a persistent service. The unit expects the script in `/opt/kodi-arib-playlist/` and environment settings in `/etc/kodi-arib-playlist.env`; configure the listen address appropriately. The helper has no authentication and is intended for a home network.

## Timing and limitations

- Text, DRCS custom glyphs, color and clear commands are handled as bitmaps. Programmes without broadcast captions have no subtitles. There is no speech recognition.
- **NHK and other live programmes can carry captions later than the spoken audio because of broadcaster caption-production time.** See [NHK's explanation](https://note.com/nhk_pr/n/na10556991639). Prerecorded programmes may already be synchronized, so a fixed channel-wide subtitle offset is not recommended.
- Short NHK General / BS samples measured average conversion times of about 58 / 68 ms and maxima of about 141 / 110 ms, with no PTS changes for the sampled caption events. This measures conversion processing, not end-to-end alignment of speech and display.
- Video, audio and captions were confirmed on a television with commercial broadcasts and NHK BS. This is not a guarantee for every programme or channel.
- DVB display durations have second-level precision. Indefinite captions remain until replacement, clearing or a maximum 255-second timeout.
- The subtitle canvas is fixed at 1920×1080. SD, 4:3 and One-Seg positioning has not been sufficiently tested.
- FFmpeg is a minimal MPEG-TS build. Full upstream `inputstream.ffmpegdirect` format support, HLS / DASH and timeshifting are not guaranteed.

Restore the original M3U and reopen a channel to return to the previous playback path. Disable the add-on when no longer needed.

## Building from source

Requires Linux x86_64, Python 3.12+, CMake 3.28+, Ninja, Make, Git, `patch`, `pkg-config` and **Android NDK r21e (21.4.7075529)**.

```bash
python3 tools/build.py --ndk /path/to/android-ndk-r21e --jobs 2
python3 tools/package_release.py
python3 -m unittest discover -s tests -v
```

Dependency archives are verified with SHA-256 and the Kodi SDK commit is checked. See [sources.lock.json](sources.lock.json), [tools/build.py](tools/build.py) and [tools/fetch_deps.py](tools/fetch_deps.py) for pinned versions and build commands. Outputs are `build/addon/inputstream.arib.so` and packages in `dist/`. Release source archives include patched FFmpeg, libaribcaption, FreeType and Kodi SDK headers. Obtain the NDK separately.

## License and acknowledgments

Based on the Omega branch of [inputstream.ffmpegdirect](https://github.com/xbmc/inputstream.ffmpegdirect), retaining copyright notices for Team Kodi, Ross Nicholson and other contributors. This is not an official Kodi add-on.

The add-on is **GPL-2.0-or-later**. FFmpeg is LGPL-2.1-or-later in this build, libaribcaption is MIT, and FreeType is FTL. See [NOTICE](NOTICE), [LICENSE.md](LICENSE.md) and [licenses/](licenses/).
