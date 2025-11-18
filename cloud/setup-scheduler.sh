#!/bin/bash

# Google Cloud Scheduler セットアップスクリプト
# 毎日定時にCloud Run Jobを実行

set -e

# 色付き出力用
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

echo -e "${GREEN}========================================${NC}"
echo -e "${GREEN}Cloud Scheduler セットアップ${NC}"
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
SCHEDULER_NAME="${GCP_SCHEDULER_NAME:-daily-horror-radio}"
SCHEDULE="${GCP_SCHEDULE:-0 14 * * *}"  # デフォルト: 毎日14:00 UTC (JST 23:00)

echo -e "${YELLOW}設定:${NC}"
echo "  プロジェクトID: $GCP_PROJECT_ID"
echo "  リージョン: $REGION"
echo "  ジョブ名: $SERVICE_NAME"
echo "  スケジューラー名: $SCHEDULER_NAME"
echo "  スケジュール: $SCHEDULE (UTC)"
echo "  ※ JST 23:00 = UTC 14:00"
echo ""

# プロジェクト設定
gcloud config set project $GCP_PROJECT_ID

# サービスアカウントの作成（存在しない場合）
echo -e "${YELLOW}[1/3] サービスアカウントの確認...${NC}"
SA_NAME="cloud-scheduler-sa"
SA_EMAIL="${SA_NAME}@${GCP_PROJECT_ID}.iam.gserviceaccount.com"

if gcloud iam service-accounts describe $SA_EMAIL &>/dev/null; then
    echo -e "${GREEN}✓ サービスアカウント既存${NC}"
else
    echo "サービスアカウントを作成中..."
    gcloud iam service-accounts create $SA_NAME \
        --display-name "Cloud Scheduler Service Account"

    # Cloud Run Jobsを実行する権限を付与
    gcloud projects add-iam-policy-binding $GCP_PROJECT_ID \
        --member "serviceAccount:${SA_EMAIL}" \
        --role "roles/run.invoker"

    echo -e "${GREEN}✓ サービスアカウント作成完了${NC}"
fi
echo ""

# Cloud Schedulerジョブの作成/更新
echo -e "${YELLOW}[2/3] Cloud Schedulerジョブを作成中...${NC}"

# 既存のジョブを削除（存在する場合）
if gcloud scheduler jobs describe $SCHEDULER_NAME --location=$REGION &>/dev/null; then
    echo "既存のスケジューラーを削除中..."
    gcloud scheduler jobs delete $SCHEDULER_NAME --location=$REGION --quiet
fi

# スケジューラージョブを作成
gcloud scheduler jobs create http $SCHEDULER_NAME \
    --location=$REGION \
    --schedule="$SCHEDULE" \
    --time-zone="UTC" \
    --uri="https://${REGION}-run.googleapis.com/apis/run.googleapis.com/v1/namespaces/${GCP_PROJECT_ID}/jobs/${SERVICE_NAME}:run" \
    --http-method=POST \
    --oauth-service-account-email=$SA_EMAIL

echo -e "${GREEN}✓ スケジューラー作成完了${NC}"
echo ""

# スケジューラーのテスト実行（オプション）
echo -e "${YELLOW}[3/3] スケジューラーをテストしますか？ (y/N)${NC}"
read -r response
if [[ "$response" =~ ^([yY][eE][sS]|[yY])$ ]]; then
    echo "スケジューラーを手動実行中..."
    gcloud scheduler jobs run $SCHEDULER_NAME --location=$REGION
    echo -e "${GREEN}✓ テスト実行開始${NC}"
    echo ""
    echo "ジョブの状態を確認:"
    echo "  gcloud run jobs executions list --job=$SERVICE_NAME --region=$REGION"
else
    echo "スキップしました"
fi
echo ""

echo -e "${GREEN}========================================${NC}"
echo -e "${GREEN}セットアップ完了！${NC}"
echo -e "${GREEN}========================================${NC}"
echo ""
echo -e "${YELLOW}設定内容:${NC}"
echo "  スケジュール: $SCHEDULE (UTC)"
echo "  日本時間: 毎日23:00 JST"
echo ""
echo -e "${YELLOW}便利なコマンド:${NC}"
echo "  # スケジューラーの状態確認"
echo "  gcloud scheduler jobs describe $SCHEDULER_NAME --location=$REGION"
echo ""
echo "  # スケジューラーの一時停止"
echo "  gcloud scheduler jobs pause $SCHEDULER_NAME --location=$REGION"
echo ""
echo "  # スケジューラーの再開"
echo "  gcloud scheduler jobs resume $SCHEDULER_NAME --location=$REGION"
echo ""
echo "  # 実行履歴の確認"
echo "  gcloud run jobs executions list --job=$SERVICE_NAME --region=$REGION"
echo ""
