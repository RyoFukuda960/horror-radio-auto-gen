# Google Cloud Run デプロイガイド

ホラーラジオ自動生成システムをGoogle Cloud Runにデプロイし、毎日自動実行する方法を説明します。

## 📋 前提条件

1. **Google Cloud プロジェクト**が作成済み
2. **Google Cloud SDK (gcloud CLI)**がインストール済み
3. **YouTube API認証情報**が準備済み
   - `client_secrets.json`
   - `token.pickle`
4. **API キー**が準備済み
   - Anthropic API Key
   - ElevenLabs API Key

---

## 🚀 デプロイ手順

### ステップ 1: 環境変数を設定

```bash
export GCP_PROJECT_ID="your-project-id"
export GCP_REGION="us-central1"  # オプション（デフォルト: us-central1）
```

### ステップ 2: Google Cloudにログイン

```bash
gcloud auth login
gcloud config set project $GCP_PROJECT_ID
```

### ステップ 3: Cloud Run Jobをデプロイ

```bash
cd cloud
./deploy.sh
```

このスクリプトは以下を実行します:
- 必要なAPIの有効化（Cloud Build, Cloud Run, Cloud Scheduler, Secret Manager）
- Dockerイメージのビルド（Cloud Build使用）
- Cloud Run Jobの作成/更新

### ステップ 4: Secretsを設定

```bash
./set-secrets.sh
```

このスクリプトは以下を対話的に設定します:
- Anthropic API Key
- ElevenLabs API Key
- YouTube client_secrets.json
- YouTube token.pickle

### ステップ 5: Cloud Schedulerを設定

```bash
./setup-scheduler.sh
```

このスクリプトは以下を設定します:
- サービスアカウントの作成
- 毎日23:00（JST）の自動実行スケジュール
- Cloud Run Jobのトリガー設定

---

## 🧪 テスト実行

### 手動でジョブを実行

```bash
gcloud run jobs execute horror-radio-job --region us-central1
```

### 実行状況の確認

```bash
# 実行履歴を確認
gcloud run jobs executions list --job=horror-radio-job --region=us-central1

# ログを確認
gcloud logging read "resource.type=cloud_run_job AND resource.labels.job_name=horror-radio-job" \
  --limit 100 \
  --format json
```

---

## 📊 モニタリング

### Google Cloudコンソールで確認

- **Cloud Run Jobs**: https://console.cloud.google.com/run/jobs
- **Cloud Scheduler**: https://console.cloud.google.com/cloudscheduler
- **Logs Explorer**: https://console.cloud.google.com/logs
- **Secret Manager**: https://console.cloud.google.com/security/secret-manager

### CLIでログを確認

```bash
# 最新の実行ログを表示
gcloud logging read "resource.type=cloud_run_job" \
  --limit 50 \
  --format "table(timestamp,textPayload)"
```

---

## 💰 コスト見積もり

**Cloud Run（毎日1回実行、1回30分の場合）:**
- CPU: 1 vCPU × 0.5時間 × 30日 = 約 $0.90/月
- メモリ: 2 GiB × 0.5時間 × 30日 = 約 $0.20/月
- リクエスト: 30回/月 = 無料

**Cloud Scheduler:**
- $0.10/ジョブ/月

**Cloud Build:**
- 120分/日の無料枠（十分）

**合計: 約 $1.20/月**（外部API費用は別途）

---

## 🔧 トラブルシューティング

### エラー: "Secret not found"

Secretが正しく作成されているか確認:
```bash
gcloud secrets list
```

再度set-secrets.shを実行:
```bash
./set-secrets.sh
```

### エラー: "Permission denied"

サービスアカウントに権限を付与:
```bash
gcloud projects add-iam-policy-binding $GCP_PROJECT_ID \
  --member="serviceAccount:horror-radio-job@${GCP_PROJECT_ID}.iam.gserviceaccount.com" \
  --role="roles/secretmanager.secretAccessor"
```

### タイムアウトエラー

処理時間が長い場合、`--timeout`を増やす:
```bash
gcloud run jobs update horror-radio-job \
  --timeout=3600 \
  --region=us-central1
```

### ビルドエラー

Cloud Buildのログを確認:
```bash
gcloud builds list --limit=5
gcloud builds log [BUILD_ID]
```

---

## 🔄 更新デプロイ

コードを更新した場合:

```bash
cd cloud
./deploy.sh
```

これだけでOKです！新しいイメージがビルドされ、Cloud Run Jobが更新されます。

---

## 🎛️ スケジュール管理

### スケジュールの変更

```bash
# 環境変数で時刻を指定（UTC）
export GCP_SCHEDULE="0 5 * * *"  # 毎日5:00 UTC (14:00 JST)
./setup-scheduler.sh
```

### スケジューラーの一時停止

```bash
gcloud scheduler jobs pause daily-horror-radio --location=us-central1
```

### スケジューラーの再開

```bash
gcloud scheduler jobs resume daily-horror-radio --location=us-central1
```

### スケジューラーの削除

```bash
gcloud scheduler jobs delete daily-horror-radio --location=us-central1
```

---

## 🗑️ クリーンアップ

すべてのリソースを削除する場合:

```bash
# Cloud Run Job削除
gcloud run jobs delete horror-radio-job --region=us-central1

# Cloud Scheduler削除
gcloud scheduler jobs delete daily-horror-radio --location=us-central1

# Secrets削除
gcloud secrets delete anthropic-api-key
gcloud secrets delete elevenlabs-api-key
gcloud secrets delete youtube-client-secrets
gcloud secrets delete youtube-token

# Dockerイメージ削除
gcloud container images delete gcr.io/$GCP_PROJECT_ID/horror-radio:latest
```

---

## 📝 環境変数リファレンス

| 環境変数 | デフォルト値 | 説明 |
|---------|-------------|------|
| `GCP_PROJECT_ID` | （必須） | Google CloudプロジェクトID |
| `GCP_REGION` | `us-central1` | デプロイするリージョン |
| `GCP_SERVICE_NAME` | `horror-radio-job` | Cloud Run Job名 |
| `GCP_IMAGE_NAME` | `horror-radio` | Dockerイメージ名 |
| `GCP_SCHEDULER_NAME` | `daily-horror-radio` | Cloud Schedulerジョブ名 |
| `GCP_SCHEDULE` | `0 14 * * *` | Cronスケジュール（UTC） |

---

## 🎉 完了！

これで、毎日23:00（日本時間）に自動でホラーラジオ動画が生成され、YouTubeにアップロードされます！
