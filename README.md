# ARIB Caption Bridge for Kodi

[日本語](README.md) | [简体中文](README.zh-CN.md) | [English](README.en.md)

日本のデジタル放送の **ARIB STD-B24 字幕**を、Android 版 Kodi で選択可能なビットマップ字幕として表示する実験的な InputStream アドオンです。ID は `inputstream.arib` です。

Kodi 本体の APK を作り直さず、アドオン ZIP を追加します。端末上で ARIB → DVB 字幕変換を行い、元の映像・音声は再エンコードしません。

## 対応環境

| 項目 | 検証済み |
| --- | --- |
| Kodi | **21.2 Omega / InputStream API 3.3.0** |
| 配布 ZIP | **Android ARMv7 / armeabi-v7a（32 bit）** |
| 実機 | Xiaomi TV、Android 14、32 bit Kodi |
| 入力 | ARIB 字幕を保持した Mirakurun の MPEG-TS |
| 描画 | Android の日本語フォント、libaribcaption / FreeType |

**ARM64 版 Kodi、Windows、Linux、他の Kodi バージョン向け ZIP ではありません。** テレビの CPU が64 bit でも、Kodi アプリが32 bit なら対象になります。日本語フォントは同梱しません。

## インストールと再生

1. [Releases](https://github.com/Melatonin-Capsule/kodi-inputstream-arib/releases) から `inputstream.arib-0.1.2-android-armv7.zip` を取得します。
2. Kodi の設定で必要に応じて「不明なソース」を許可し、「アドオン → ZIP ファイルからインストール」で追加します。
3. 「マイアドオン → VideoPlayer InputStream」で **ARIB Caption Bridge** を有効にします。
4. IPTV Simple Client の M3U に次のプロパティを追加します。ホスト名とサービス ID は自分の環境に置き換えてください。

```m3u
#EXTM3U
#EXTINF:-1,NHK BS (example)
#KODIPROP:inputstream=inputstream.arib
#KODIPROP:inputstream.arib.open_mode=curl
#KODIPROP:inputstream.arib.is_realtime_stream=true
#KODIPROP:inputstream.arib.program_number=101
http://mirakurun.local:40772/api/services/400101/stream
```

`program_number` は放送の `serviceId`、URL は Mirakurun の複合 `id` を使います。この例ではそれぞれ `101` と `400101` です。ID は地域・サービスによって異なります。Kodi から Mirakurun の URL へ接続できる必要があります。

チャンネルを開き直し、字幕を有効にして **Japanese ARIB captions (bitmap)** を選択します。字幕のある番組で確認してください。ストリームから既に ARIB が除去されている場合は利用できません。字幕を除去する中継経路ではなく、ARIB を保持した TS を入力してください。

## 録画の ARIB 字幕（0.1.2 以降）

`.ts` / `.m2ts` / `.mts` を直接開く場合にも本アドオンを使用します。字幕メニューから **Japanese ARIB captions (bitmap)** を選択できます。

自動選択する場合は、同じリリースの `service.arib.recordings-0.1.0.zip` もインストールし、**ARIB Recording Subtitles** を有効にしてください。NFS、SMB、ローカルファイルの開始時に放送字幕を一度選びます。同じフォルダーに既定の SRT / ASS があっても、放送字幕を優先します。その後の手動選択は上書きしません。

録画の一時停止・シークを有効にし、元ファイルと外部字幕は変更しません。ARIB のない録画に字幕を生成する機能ではありません。HTTP ライブの字幕選択はこの補助サービスの対象外です。MP4 / MKV などは拡張子の自動適用対象ではありません。

## 任意：M3U 自動生成ヘルパー

`playlist_server.py` は Mirakurun の既存 M3U に上記プロパティを追加します。映像 URL、チャンネル情報、ロゴ、XMLTV URL を保持し、チューナーやメディアデータは開きません。Python 標準ライブラリーだけで動作します。

```bash
MIRAKURUN_URL=http://127.0.0.1:40772 \
MIRAKURUN_PUBLIC_URL=http://mirakurun.local:40772 \
ARIB_PLAYLIST_BIND=0.0.0.0 \
python3 playlist_server.py
```

IPTV Simple Client の M3U を `http://<helper-host>:40776/playlist.m3u` に設定します。`MIRAKURUN_PUBLIC_URL` は Kodi から到達できる HTTP オリジンを指定します。既定の待受は `127.0.0.1:40776` です。ヘルスチェックは `/health`。30秒キャッシュし、上流障害時は最後に成功した M3U を返します。

常駐用の設定例は [examples/playlist.env](examples/playlist.env) と [systemd unit](packaging/kodi-arib-playlist.service) にあります。サービスを使う場合はスクリプトを `/opt/kodi-arib-playlist/`、環境設定を `/etc/kodi-arib-playlist.env` へ配置し、待受アドレスを設定してください。ヘルパーは認証機能を持たないため、家庭内ネットワーク内で使用してください。

## 字幕の同期と制限

- ARIB の文字、DRCS、色、消去をビットマップとして扱います。字幕のない番組に字幕は生成しません。音声認識機能はありません。
- **NHK などの生番組は、放送局で字幕を制作する時間により音声より遅れる場合があります。** [NHK の解説](https://note.com/nhk_pr/n/na10556991639)も参照してください。収録番組では正常な場合があるため、局全体へ固定の字幕補正を適用することは推奨しません。
- NHK 総合・BS の短時間サンプルでは、変換処理の平均は約58 / 68 ms、最大は約141 / 110 msでした。測定した字幕イベントでは PTS の変更はありませんでした。これは変換処理の測定であり、発話と表示の全経路の同期を保証するものではありません。
- 実機で民放番組と NHK BS の映像・音声・字幕を確認しました。全チャンネル・全番組の動作保証ではありません。
- DVB の表示期間は秒単位です。終了時刻のない字幕は置換・消去または最大255秒まで保持します。
- 字幕キャンバスは1920×1080固定です。SD・4:3・ワンセグの配置は十分に検証していません。
- FFmpeg は MPEG-TS 向け最小構成です。上流 `inputstream.ffmpegdirect` の全形式、HLS / DASH、タイムシフト機能の互換性は保証しません。

元の M3U に戻して新しくチャンネルを開くと、従来の再生経路に戻せます。不要なら本アドオンを無効化できます。

## ソースからビルド

Linux x86_64、Python 3.12+、CMake 3.28+、Ninja、Make、Git、`patch`、`pkg-config` と **Android NDK r21e（21.4.7075529）** が必要です。

```bash
python3 tools/build.py --ndk /path/to/android-ndk-r21e --jobs 2
python3 tools/package_release.py
python3 -m unittest discover -s tests -v
```

依存アーカイブの SHA-256 と Kodi SDK のコミットを検証します。固定バージョンは [sources.lock.json](sources.lock.json)、実際の手順は [tools/build.py](tools/build.py) と [tools/fetch_deps.py](tools/fetch_deps.py) にあります。成果物は `build/addon/inputstream.arib.so` と `dist/` へ出力します。リリースのソースアーカイブには、パッチ適用済み FFmpeg、libaribcaption、FreeType、Kodi SDK ヘッダーも含みます。NDK は別途取得してください。

## ライセンス・謝辞

[inputstream.ffmpegdirect](https://github.com/xbmc/inputstream.ffmpegdirect) の Omega ブランチを基にしています。Team Kodi、Ross Nicholson と貢献者の著作権表示を保持しています。本プロジェクトは Kodi の公式アドオンではありません。

アドオンは **GPL-2.0-or-later**、FFmpeg は本構成で LGPL-2.1-or-later、libaribcaption は MIT、FreeType は FTL です。[NOTICE](NOTICE)、[LICENSE.md](LICENSE.md)、[licenses/](licenses/) を参照してください。
