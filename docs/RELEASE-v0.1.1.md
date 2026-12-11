# ARIB Caption Bridge 0.1.1 — Android ARMv7 / Kodi 21.2

[日本語](https://github.com/Melatonin-Capsule/kodi-inputstream-arib/blob/main/README.md) | [简体中文](https://github.com/Melatonin-Capsule/kodi-inputstream-arib/blob/main/README.zh-CN.md) | [English](https://github.com/Melatonin-Capsule/kodi-inputstream-arib/blob/main/README.en.md)

ARIB STD-B24 字幕を端末上で DVB ビットマップ字幕に変換する、実験的な InputStream アドオンの初回公開です。映像・音声は再エンコードしません。Kodi APK の入れ替えは不要です。

- **対象：Android ARMv7（32 bit）Kodi 21.2 Omega / InputStream API 3.3.0。** ARM64 版 Kodi 用ではありません。
- 実機で検証した 0.1.1 のライブラリーを収録しています。公開用に設定例、ライセンス、日中英の説明を整理しました。
- `inputstream.arib-0.1.1-android-armv7.zip`：Kodi にインストールする ZIP。
- `kodi-arib-playlist-0.1.1.tar.gz`：任意の M3U プロパティ追加ヘルパー。メディアは中継しません。
- `kodi-inputstream-arib-0.1.1-sources.tar.gz`：本体と対応する FFmpeg / libaribcaption / FreeType / Kodi SDK ソース。
- `SHA256SUMS` / `build-manifest.json`：配布物のハッシュ、固定バージョン、ソースコミット。

**インストールだけでは既存の IPTV チャンネルへ自動適用されません。** README の M3U プロパティ設定が必要です。ARIB 字幕を保持した TS ソースを使用してください。

生番組の字幕制作遅延は解消しません。字幕キャンバスは1920×1080固定で、SD・4:3・ワンセグの配置は十分に検証していません。既知の制限とビルド手順は各言語の README を参照してください。
