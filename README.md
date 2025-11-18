# ホラーラジオ自動生成システム

深夜の怖い話ラジオ - AI自動生成プログラム

ミサキとタケシによるホラー話解説ラジオ動画を完全自動で生成するシステムです。

## 特徴

- ホラー話を複数のソースから自動取得
- Claude Sonnet 4.5でラジオ台本を自動生成
- AivisSpeech TTSで2人の声を自動生成
- FFmpegで動画を自動生成
- 定期実行スケジューラー機能

## クイックスタート

```bash
# 1. 依存パッケージのインストール
pip install -r requirements.txt

# 2. 環境変数の設定
cp config/.env.example .env
# .envファイルを編集してAPIキーを設定

# 3. システム実行
python main.py
```

## ディレクトリ構成

```
ホラーラジオ自動生成/
├── main.py                    # メイン実行ファイル
├── scheduler.py               # 定期実行スケジューラー
├── requirements.txt           # 依存パッケージ
├── .env                       # 環境変数（要作成）
│
├── src/                       # コアモジュール
│   ├── horror_fetcher.py          # ホラー話取得
│   ├── script_generator.py        # 台本生成
│   ├── audio_generator.py         # 音声生成
│   └── video_generator.py         # 動画生成
│
├── config/                    # 設定ファイル
│   ├── horror_sources.yaml        # ホラー話ソースURL管理
│   └── .env.example               # 環境変数テンプレート
│
├── data/                      # データ出力先
│   ├── scripts/                   # 生成された台本
│   ├── audio_files/               # 生成された音声
│   ├── videos/                    # 生成された動画
│   ├── horror_output.txt          # 取得したホラー話
│   ├── horror_history.csv         # ホラー話履歴
│   └── youtube_content.csv        # YouTubeメタデータ
│
└── assets/                    # 画像・フォントなど
```

## 主要機能

### 1. ホラー話自動取得

`src/horror_fetcher.py`

- `config/horror_sources.yaml`に設定されたURLからランダムに選択
- Claude Web Searchでホラー話を取得
- 取得した話を履歴として保存（重複防止）

設定可能なソース：
- 不思議.net
- カラパイア
- 哲学ニュースnwk
- Reddit /r/nosleep
- Reddit /r/LetsNotMeet
- など、自由に追加可能

### 2. ラジオ台本自動生成

`src/script_generator.py`

- Claude Sonnet 4.5で会話形式の台本を生成
- ミサキ（ホスト）とタケシ（ゲスト）の自然な会話
- オープニング・本編・エンディングの3部構成
- YouTubeメタデータも自動生成

### 3. 音声自動生成

`src/audio_generator.py`

- AivisSpeech TTSで2種類の声で音声化
- ミサキ: 花音（女性声）
- タケシ: 阿井田 茂（男性声）

### 4. 動画自動生成

`src/video_generator.py`

- Pillowで字幕フレームを生成
- FFmpegで音声と合成
- MP4形式で出力

### 5. 定期実行スケジューラー

`scheduler.py`

- 毎日23:00に自動実行（深夜ラジオらしく）
- 手動実行も可能

## 使い方

### 手動で1回実行

```bash
python main.py
```

### スケジューラーで定期実行

```bash
# 毎日23:00に自動実行
python scheduler.py

# 今すぐ実行（テスト用）
python scheduler.py --now
```

### ホラー話のソースURLを追加・編集

`config/horror_sources.yaml`を編集してください：

```yaml
horror_sources:
  - url: "https://example.com/horror"
    name: "サイト名"
    category: "カテゴリ"
```

### ラジオ番組設定を変更

`config/horror_sources.yaml`の`radio_settings`セクションを編集：

```yaml
radio_settings:
  program_name: "深夜の怖い話ラジオ"
  host_name: "ミサキ"
  guest_name: "タケシ"
```

## 必須要件

- Python 3.9以上
- FFmpeg
- AivisSpeech TTSサーバー（音声生成用）
- Anthropic APIキー

### AivisSpeech TTSサーバーのセットアップ

音声生成には、別途AivisSpeech TTSサーバーを起動する必要があります。

1. AivisSpeech Engine Ultraをダウンロード
2. サーバーを起動（デフォルト: http://127.0.0.1:10101）
3. 本プロジェクトのmain.pyを実行

詳細は[AivisSpeech公式ドキュメント](https://github.com/Aivis-Project/AivisSpeech)を参照してください。

## 出力ファイル

### 台本

`data/scripts/horror_script_YYYYMMDD_HHMMSS.txt`

会話形式の台本テキストファイル

### 音声

`data/audio_files/`

各セリフごとのWAVファイル

### 動画

`data/videos/horror_script_YYYYMMDD_HHMMSS.mp4`

完成した動画ファイル（字幕付き）

### 履歴

- `data/horror_history.csv` - 取得したホラー話の履歴
- `data/youtube_content.csv` - YouTubeメタデータ

## トラブルシューティング

### AivisSpeechサーバーに接続できない

```
⚠️  AivisSpeechサーバーが起動していません
```

- AivisSpeech Engine Ultraが起動しているか確認
- `config/horror_sources.yaml`の`api_url`が正しいか確認

### Claude APIエラー

```
❌ 設定エラー: ANTHROPIC_API_KEY が設定されていません
```

- `.env`ファイルに`ANTHROPIC_API_KEY`を設定
- APIキーが有効か確認

### FFmpegが見つからない

```
❌ 動画生成エラー: FFmpeg not found
```

- FFmpegをインストール
  - macOS: `brew install ffmpeg`
  - Ubuntu: `sudo apt install ffmpeg`
  - Windows: [FFmpeg公式サイト](https://ffmpeg.org/)からダウンロード

## 今後の実装予定

- [ ] YouTube自動アップロード機能
- [ ] サムネイル自動生成
- [ ] BGM追加機能
- [ ] 効果音追加機能
- [ ] Google Cloud Run対応（クラウドで完全自動化）
- [ ] 複数の声のバリエーション
- [ ] ホラー話の自動要約・編集機能

## ライセンス

MIT License

## 参考プロジェクト

本プロジェクトは「政治ニュース解説自動作成」プロジェクトをベースに、ホラーラジオ用にカスタマイズしたものです。
