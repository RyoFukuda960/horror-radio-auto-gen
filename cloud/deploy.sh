#!/bin/bash

# Google Cloud Run デプロイスクリプト
# ホラーラジオ自動生成システム

set -e

# 色付き出力用
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

echo -e "${GREEN}========================================${NC}"
echo -e "${GREEN}Google Cloud Run デプロイスクリプト${NC}"
echo -e "${GREEN}========================================${NC}"
echo ""

# 必須環境変数のチェック
if [ -z "$GCP_PROJECT_ID" ]; then
    echo -e "${RED}エラー: GCP_PROJECT_ID 環境変数が設定されていません${NC}"
    echo "使用方法: export GCP_PROJECT_ID=your-project-id"
    exit 1
fi

# オプション環境変数のデフォルト値
REGION="${GCP_REGION:-us-central1}"
SERVICE_NAME="${GCP_SERVICE_NAME:-horror-radio-job}"
IMAGE_NAME="${GCP_IMAGE_NAME:-horror-radio}"

echo -e "${YELLOW}設定:${NC}"
echo "  プロジェクトID: $GCP_PROJECT_ID"
echo "  リージョン: $REGION"
echo "  サービス名: $SERVICE_NAME"
echo "  イメージ名: $IMAGE_NAME"
echo ""

# Google Cloud認証チェック
echo -e "${YELLOW}[1/5] Google Cloud 認証確認...${NC}"
if ! gcloud auth list --filter=status:ACTIVE --format="value(account)" | grep -q "@"; then
    echo -e "${RED}エラー: Google Cloudにログインしていません${NC}"
    echo "以下のコマンドを実行してログインしてください:"
    echo "  gcloud auth login"
    exit 1
fi
echo -e "${GREEN}✓ 認証OK${NC}"
echo ""

# プロジェクト設定
echo -e "${YELLOW}[2/5] プロジェクト設定...${NC}"
gcloud config set project $GCP_PROJECT_ID
echo -e "${GREEN}✓ プロジェクト設定完了${NC}"
echo ""

# 必要なAPIの有効化
echo -e "${YELLOW}[3/5] 必要なAPIを有効化中...${NC}"
gcloud services enable \
    cloudbuild.googleapis.com \
    run.googleapis.com \
    cloudscheduler.googleapis.com \
    secretmanager.googleapis.com
echo -e "${GREEN}✓ API有効化完了${NC}"
echo ""

# Dockerイメージのビルドとプッシュ
echo -e "${YELLOW}[4/5] Dockerイメージをビルド中...${NC}"
IMAGE_URL="gcr.io/$GCP_PROJECT_ID/$IMAGE_NAME"

cd ..
gcloud builds submit --config cloudbuild.yaml --substitutions=_IMAGE_URL=$IMAGE_URL
cd cloud

echo -e "${GREEN}✓ イメージビルド完了${NC}"
echo ""

# Cloud Run Jobの作成/更新
echo -e "${YELLOW}[5/5] Cloud Run Jobをデプロイ中...${NC}"
gcloud run jobs deploy $SERVICE_NAME \
    --image $IMAGE_URL \
    --region $REGION \
    --memory 2Gi \
    --cpu 1 \
    --max-retries 0 \
    --task-timeout 3h \
    --set-env-vars "PYTHONUNBUFFERED=1,GCP_PROJECT_ID=$GCP_PROJECT_ID" \
    --no-execute-now

echo -e "${GREEN}✓ デプロイ完了${NC}"
echo ""

echo -e "${GREEN}========================================${NC}"
echo -e "${GREEN}デプロイが完了しました！${NC}"
echo -e "${GREEN}========================================${NC}"
echo ""
echo -e "${YELLOW}次のステップ:${NC}"
echo "  1. 環境変数を設定してください (cloud/set-secrets.sh を実行)"
echo "  2. スケジューラーを設定してください (cloud/setup-scheduler.sh を実行)"
echo ""
echo -e "${YELLOW}手動実行:${NC}"
echo "  gcloud run jobs execute $SERVICE_NAME --region $REGION"
echo ""
