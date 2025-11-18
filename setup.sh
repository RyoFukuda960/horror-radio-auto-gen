#!/bin/bash
# ホラーラジオ自動生成システム - セットアップスクリプト

echo "======================================================"
echo "ホラーラジオ自動生成システム - セットアップ"
echo "======================================================"
echo ""

# Python バージョンチェック
echo "1. Python バージョンをチェック中..."
python3 --version
if [ $? -ne 0 ]; then
    echo "❌ Python 3 がインストールされていません"
    echo "   Python 3.9以上をインストールしてください"
    exit 1
fi
echo "✅ Python 3 が見つかりました"
echo ""

# 依存パッケージのインストール
echo "2. 依存パッケージをインストール中..."
pip3 install -r requirements.txt
if [ $? -ne 0 ]; then
    echo "❌ パッケージのインストールに失敗しました"
    exit 1
fi
echo "✅ パッケージのインストール完了"
echo ""

# .envファイルの作成
echo "3. 環境変数ファイルを設定中..."
if [ ! -f .env ]; then
    cp config/.env.example .env
    echo "✅ .env ファイルを作成しました"
    echo ""
    echo "⚠️  重要: .env ファイルを編集して ANTHROPIC_API_KEY を設定してください"
    echo "   編集方法: nano .env または vi .env"
else
    echo "✅ .env ファイルは既に存在します"
fi
echo ""

# FFmpeg チェック
echo "4. FFmpeg をチェック中..."
ffmpeg -version > /dev/null 2>&1
if [ $? -ne 0 ]; then
    echo "⚠️  FFmpeg が見つかりません"
    echo "   動画生成にはFFmpegが必要です"
    echo ""
    echo "   インストール方法:"
    echo "   - macOS: brew install ffmpeg"
    echo "   - Ubuntu: sudo apt install ffmpeg"
else
    echo "✅ FFmpeg が見つかりました"
fi
echo ""

# ディレクトリ作成
echo "5. データディレクトリを作成中..."
mkdir -p data/scripts data/audio_files data/videos data/thumbnails data/frames
echo "✅ ディレクトリ作成完了"
echo ""

echo "======================================================"
echo "セットアップ完了"
echo "======================================================"
echo ""
echo "次のステップ:"
echo "1. .env ファイルを編集して ANTHROPIC_API_KEY を設定"
echo "   nano .env"
echo ""
echo "2. AivisSpeech Engine Ultra を起動（音声生成用）"
echo "   詳細: https://github.com/Aivis-Project/AivisSpeech"
echo ""
echo "3. システムを実行"
echo "   python3 main.py"
echo ""
echo "または定期実行（毎日23:00）を開始"
echo "   python3 scheduler.py"
echo ""
