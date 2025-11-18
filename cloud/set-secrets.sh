#!/bin/bash

# Google Cloud Secret Manager セットアップスクリプト
# 環境変数を安全に管理

set -e

# 色付き出力用
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

echo -e "${GREEN}========================================${NC}"
echo -e "${GREEN}Secret Manager セットアップ${NC}"
echo -e "${GREEN}========================================${NC}"
echo ""

# 必須環境変数のチェック
if [ -z "$GCP_PROJECT_ID" ]; then
    echo -e "${RED}エラー: GCP_PROJECT_ID 環境変数が設定されていません${NC}"
    echo "使用方法: export GCP_PROJECT_ID=your-project-id"
    exit 1
fi

REGION="${GCP_REGION:-us-central1}"
SERVICE_NAME="${GCP_SERVICE_NAME:-horror-radio-job}"

# プロジェクト設定
gcloud config set project $GCP_PROJECT_ID

echo -e "${YELLOW}このスクリプトは環境変数をGoogle Cloud Secret Managerに保存します${NC}"
echo ""

# Secret Managerの有効化
echo -e "${YELLOW}[1/5] Secret Manager APIを有効化中...${NC}"
gcloud services enable secretmanager.googleapis.com
echo -e "${GREEN}✓ API有効化完了${NC}"
echo ""

# シークレットを作成する関数
create_secret() {
    local secret_name=$1
    local secret_value=$2

    # 既存のシークレットを削除（存在する場合）
    if gcloud secrets describe $secret_name &>/dev/null; then
        echo "  既存のシークレット '$secret_name' を更新中..."
        echo -n "$secret_value" | gcloud secrets versions add $secret_name --data-file=-
    else
        echo "  シークレット '$secret_name' を作成中..."
        echo -n "$secret_value" | gcloud secrets create $secret_name --data-file=-
    fi
}

# ファイルベースのシークレットを作成する関数
create_secret_from_file() {
    local secret_name=$1
    local file_path=$2

    if [ ! -f "$file_path" ]; then
        echo -e "${RED}エラー: ファイル '$file_path' が見つかりません${NC}"
        return 1
    fi

    if gcloud secrets describe $secret_name &>/dev/null; then
        echo "  既存のシークレット '$secret_name' を更新中..."
        gcloud secrets versions add $secret_name --data-file="$file_path"
    else
        echo "  シークレット '$secret_name' を作成中..."
        gcloud secrets create $secret_name --data-file="$file_path"
    fi
}

# Anthropic APIキー
echo -e "${YELLOW}[2/5] Anthropic APIキーを設定${NC}"
echo -n "Anthropic APIキーを入力してください: "
read -s ANTHROPIC_API_KEY
echo ""
if [ -n "$ANTHROPIC_API_KEY" ]; then
    create_secret "anthropic-api-key" "$ANTHROPIC_API_KEY"
    echo -e "${GREEN}✓ Anthropic APIキー設定完了${NC}"
else
    echo -e "${YELLOW}⚠ スキップしました${NC}"
fi
echo ""

# ElevenLabs APIキー
echo -e "${YELLOW}[3/5] ElevenLabs APIキーを設定${NC}"
echo -n "ElevenLabs APIキーを入力してください: "
read -s ELEVENLABS_API_KEY
echo ""
if [ -n "$ELEVENLABS_API_KEY" ]; then
    create_secret "elevenlabs-api-key" "$ELEVENLABS_API_KEY"
    echo -e "${GREEN}✓ ElevenLabs APIキー設定完了${NC}"
else
    echo -e "${YELLOW}⚠ スキップしました${NC}"
fi
echo ""

# YouTube client_secrets.json
echo -e "${YELLOW}[4/5] YouTube client_secrets.jsonを設定${NC}"
CLIENT_SECRETS_FILE="../client_secrets.json"
if [ -f "$CLIENT_SECRETS_FILE" ]; then
    echo "client_secrets.json が見つかりました: $CLIENT_SECRETS_FILE"
    create_secret_from_file "youtube-client-secrets" "$CLIENT_SECRETS_FILE"
    echo -e "${GREEN}✓ YouTube client_secrets設定完了${NC}"
else
    echo -e "${RED}エラー: client_secrets.json が見つかりません${NC}"
    echo "ファイルパスを指定してください（空でスキップ）:"
    read -r CUSTOM_PATH
    if [ -n "$CUSTOM_PATH" ] && [ -f "$CUSTOM_PATH" ]; then
        create_secret_from_file "youtube-client-secrets" "$CUSTOM_PATH"
        echo -e "${GREEN}✓ YouTube client_secrets設定完了${NC}"
    else
        echo -e "${YELLOW}⚠ スキップしました${NC}"
    fi
fi
echo ""

# YouTube token.pickle
echo -e "${YELLOW}[5/5] YouTube token.pickleを設定${NC}"
TOKEN_FILE="../token.pickle"
if [ -f "$TOKEN_FILE" ]; then
    echo "token.pickle が見つかりました: $TOKEN_FILE"
    create_secret_from_file "youtube-token" "$TOKEN_FILE"
    echo -e "${GREEN}✓ YouTube token設定完了${NC}"
else
    echo -e "${RED}エラー: token.pickle が見つかりません${NC}"
    echo "ファイルパスを指定してください（空でスキップ）:"
    read -r CUSTOM_PATH
    if [ -n "$CUSTOM_PATH" ] && [ -f "$CUSTOM_PATH" ]; then
        create_secret_from_file "youtube-token" "$CUSTOM_PATH"
        echo -e "${GREEN}✓ YouTube token設定完了${NC}"
    else
        echo -e "${YELLOW}⚠ スキップしました${NC}"
    fi
fi
echo ""

# Cloud Run Jobに環境変数を設定
echo -e "${YELLOW}Cloud Run Jobに環境変数を設定中...${NC}"

# シークレットをCloud Run Jobに関連付け
gcloud run jobs update $SERVICE_NAME \
    --region $REGION \
    --set-secrets="ANTHROPIC_API_KEY=anthropic-api-key:latest,ELEVENLABS_API_KEY=elevenlabs-api-key:latest" \
    --update-secrets /app/client_secrets.json=youtube-client-secrets:latest \
    --update-secrets /app/token.pickle=youtube-token:latest \
    --update-env-vars="PYTHONUNBUFFERED=1"

echo -e "${GREEN}✓ 環境変数設定完了${NC}"
echo ""

echo -e "${GREEN}========================================${NC}"
echo -e "${GREEN}セットアップ完了！${NC}"
echo -e "${GREEN}========================================${NC}"
echo ""
echo -e "${YELLOW}設定されたシークレット:${NC}"
gcloud secrets list --filter="name:anthropic OR name:elevenlabs OR name:youtube"
echo ""
echo -e "${YELLOW}次のステップ:${NC}"
echo "  1. デプロイスクリプトを実行: ./cloud/deploy.sh"
echo "  2. スケジューラーを設定: ./cloud/setup-scheduler.sh"
echo ""
