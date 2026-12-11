# ARIB Caption Bridge 0.1.2 — 録画字幕対応

[日本語](https://github.com/Melatonin-Capsule/kodi-inputstream-arib/blob/main/README.md) | [简体中文](https://github.com/Melatonin-Capsule/kodi-inputstream-arib/blob/main/README.zh-CN.md) | [English](https://github.com/Melatonin-Capsule/kodi-inputstream-arib/blob/main/README.en.md)

TS 録画を直接開いても、放送の ARIB 字幕をビットマップ字幕として表示できるようにしました。外部 SRT / ASS への変換で失われる字形・装飾の問題を避け、ライブと同じ字幕変換を利用します。

- **対象：Android ARMv7（32 bit）Kodi 21.2 / InputStream API 3.3.0。**
- `.ts` / `.m2ts` / `.mts` の自動ルーティングを追加。録画の一時停止・シークを有効にするため、リアルタイムフラグの既定値を明示しました。
- 任意の **ARIB Recording Subtitles** 補助アドオンは、NFS・SMB・ローカル録画の開始時に放送字幕を選択します。SRT / ASS は削除せず、後から手動で切り替えられます。
- 実機の NFS 録画で、元の1920×1080映像、再開位置、字幕表示を確認しました。
- ライブの M3U 設定は従来どおりです。HTTP ライブの字幕選択は録画用補助アドオンの対象外です。

## 配布物

- `inputstream.arib-0.1.2-android-armv7.zip`：本体。
- `service.arib.recordings-0.1.0.zip`：録画の字幕を自動選択する場合に追加インストール。
- `kodi-arib-playlist-0.1.2.tar.gz`：任意のライブ M3U ヘルパー。
- `kodi-inputstream-arib-0.1.2-sources.tar.gz`：本体・補助サービスと対応する依存ソース。
- `SHA256SUMS` / `build-manifest.json`：チェックサムとビルド情報。

既知の制限：元の ARIB が除去されたファイルから字幕は復元できません。字幕キャンバスは1920×1080固定です。生放送の字幕制作遅延は解消しません。
