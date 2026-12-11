# ARIB Caption Bridge for Kodi

[日本語](README.md) | [简体中文](README.zh-CN.md) | [English](README.en.md)

实验性 Android Kodi InputStream 插件，将日本数字广播中的 **ARIB STD-B24 字幕**转为可选择、可关闭的位图字幕。插件 ID 为 `inputstream.arib`。

通过安装插件 ZIP 使用，无需重新编译 Kodi APK。ARIB → DVB 字幕转换在播放设备上完成，原始音视频不重新编码。

## 支持环境

| 项目 | 已验证配置 |
| --- | --- |
| Kodi | **21.2 Omega / InputStream API 3.3.0** |
| 发布安装包 | **Android ARMv7 / armeabi-v7a，32 位** |
| 实机 | 小米电视，Android 14，32 位 Kodi |
| 输入源 | Mirakurun 输出且保留 ARIB 字幕的 MPEG-TS |
| 日文渲染 | Android 日文字体、libaribcaption / FreeType |

**安装包不适用于 ARM64 Kodi、Windows、Linux 或其他 Kodi 版本。** 即使电视 CPU 为 64 位，只要 Kodi 应用是 32 位，也属于目标架构。安装包不包含日文字体。

## 安装与播放

1. 从 [Releases](https://github.com/Melatonin-Capsule/kodi-inputstream-arib/releases) 下载 `inputstream.arib-0.1.2-android-armv7.zip`。
2. 必要时在 Kodi 中允许“未知来源”，通过“插件 → 从 ZIP 文件安装”安装。
3. 在“我的插件 → VideoPlayer InputStream”启用 **ARIB Caption Bridge**。
4. 给 IPTV Simple Client 使用的 M3U 添加以下属性。请替换主机名和服务 ID。

```m3u
#EXTM3U
#EXTINF:-1,NHK BS (example)
#KODIPROP:inputstream=inputstream.arib
#KODIPROP:inputstream.arib.open_mode=curl
#KODIPROP:inputstream.arib.is_realtime_stream=true
#KODIPROP:inputstream.arib.program_number=101
http://mirakurun.local:40772/api/services/400101/stream
```

`program_number` 使用广播的 `serviceId`，URL 使用 Mirakurun 复合 `id`；示例中分别为 `101` 和 `400101`。实际 ID 随地区和频道而异。Kodi 必须能够直接访问该 Mirakurun 地址。

重新打开频道，启用字幕并选择 **Japanese ARIB captions (bitmap)**。请用带字幕的节目测试。输入必须保留 ARIB；如果中间服务已经去除了广播字幕，本插件无法恢复。

## 录像 ARIB 字幕（0.1.2 起）

直接打开 `.ts` / `.m2ts` / `.mts` 时，也会使用本插件，可在字幕菜单选择 **Japanese ARIB captions (bitmap)**。

若希望自动选中，请同时安装该发行版本中的 `service.arib.recordings-0.1.0.zip`，并启用 **ARIB Recording Subtitles**。它在 NFS、SMB 或本地录像开始时选择一次广播字幕，即使同目录存在默认 SRT / ASS 也优先选择 ARIB。之后手动切换字幕不会被覆盖。

录像模式支持暂停和跳转，原始录像和外部字幕均不修改。没有 ARIB 的录像不会生成广播字幕。该字幕选轨辅助服务不干预 HTTP 直播；MP4 / MKV 等不属于扩展名自动应用范围。

## 可选：自动生成 M3U 属性

`playlist_server.py` 在 Mirakurun 原有 M3U 中添加插件属性，保留媒体 URL、频道资料、台标和 XMLTV URL。它只处理播放列表，不打开调谐器，也不处理音视频。仅依赖 Python 标准库。

```bash
MIRAKURUN_URL=http://127.0.0.1:40772 \
MIRAKURUN_PUBLIC_URL=http://mirakurun.local:40772 \
ARIB_PLAYLIST_BIND=0.0.0.0 \
python3 playlist_server.py
```

将 IPTV Simple Client 的 M3U 地址设置为 `http://<helper-host>:40776/playlist.m3u`。`MIRAKURUN_PUBLIC_URL` 必须是 Kodi 能够访问的 HTTP 源地址。默认监听 `127.0.0.1:40776`，健康检查为 `/health`。播放列表缓存 30 秒，上游暂时失败时返回上一次成功的列表。

常驻服务示例见 [examples/playlist.env](examples/playlist.env) 和 [systemd unit](packaging/kodi-arib-playlist.service)。使用该单元时将脚本放到 `/opt/kodi-arib-playlist/`，环境设置放到 `/etc/kodi-arib-playlist.env`，并配置监听地址。服务没有认证功能，请仅在家庭网络中使用。

## 字幕同步与限制

- 文字、DRCS 自定义字形、颜色和清屏指令通过位图处理。没有广播字幕的节目不会生成字幕；不包含语音识别。
- **NHK 等直播节目可能因为电视台制作字幕而晚于声音出现。** 可参考 [NHK 的说明](https://note.com/nhk_pr/n/na10556991639)。录播节目可能同步正常，因此不建议对整台频道设置固定字幕偏移。
- NHK 综合 / BS 的短样本中，转换耗时平均约 58 / 68 毫秒、最大约 141 / 110 毫秒，测到的字幕事件没有改变 PTS。这仅衡量转换处理，不能证明从对白到屏幕显示的完整同步。
- 已在电视实机确认民放节目和 NHK BS 的画面、声音、字幕；不保证所有频道的所有节目。
- DVB 字幕显示时长只有秒级精度。没有结束时间的字幕保留到替换、清除或最长 255 秒超时。
- 字幕画布固定为 1920×1080；SD、4:3 和 One-Seg 的位置尚未充分验证。
- FFmpeg 为 MPEG-TS 最小构建，不能保证上游 `inputstream.ffmpegdirect` 的全部格式、HLS / DASH 或时移功能。

恢复原始 M3U 后重新打开频道即可回到原播放路径；不再需要时可禁用本插件。

## 从源码构建

需要 Linux x86_64、Python 3.12+、CMake 3.28+、Ninja、Make、Git、`patch`、`pkg-config` 和 **Android NDK r21e（21.4.7075529）**。

```bash
python3 tools/build.py --ndk /path/to/android-ndk-r21e --jobs 2
python3 tools/package_release.py
python3 -m unittest discover -s tests -v
```

下载时校验依赖包 SHA-256 和 Kodi SDK 提交。固定版本见 [sources.lock.json](sources.lock.json)，具体构建步骤见 [tools/build.py](tools/build.py) 和 [tools/fetch_deps.py](tools/fetch_deps.py)。产物为 `build/addon/inputstream.arib.so` 和 `dist/` 下的发行包。源码发行包包含修改后的 FFmpeg、libaribcaption、FreeType 和 Kodi SDK 头文件；NDK 需自行安装。

## 许可证与致谢

基于 [inputstream.ffmpegdirect](https://github.com/xbmc/inputstream.ffmpegdirect) 的 Omega 分支，保留 Team Kodi、Ross Nicholson 和其他贡献者的版权声明。这不是 Kodi 官方插件。

插件为 **GPL-2.0-or-later**，本构建的 FFmpeg 为 LGPL-2.1-or-later，libaribcaption 为 MIT，FreeType 为 FTL。详见 [NOTICE](NOTICE)、[LICENSE.md](LICENSE.md) 和 [licenses/](licenses/)。
