# Google Cloud デプロイメントガイド

ホラーラジオ自動生成システムをGoogle Cloud Runにデプロイする手順です。

## 📂 ファイル構成

```
ホラーラジオ自動生成/
├── cloud/                    # クラウドデプロイメント用スクリプト
│   ├── deploy.sh            # メインデプロイスクリプト
│   ├── set-secrets.sh       # Secret Manager設定
│   ├── setup-scheduler.sh   # Cloud Scheduler設定
│   └── README.md           # 詳細なデプロイガイド
├── Dockerfile               # Dockerイメージ定義
├── cloudbuild.yaml          # Cloud Build設定
├── entrypoint.sh           # コンテナ起動スクリプト
└── main.py                 # メインアプリケーション
```

## 🚀 クイックスタート

### 1. 環境変数を設定

```bash
export GCP_PROJECT_ID="your-project-id"
```

### 2. デプロイスクリプトを実行

```bash
cd cloud
./deploy.sh
```

### 3. Secretsを設定

```bash
./set-secrets.sh
```

必要な情報:
- Anthropic API Key
- ElevenLabs API Key
- YouTube client_secrets.json
- YouTube token.pickle

### 4. スケジューラーを設定

```bash
./setup-scheduler.sh
```

これで毎日23:00（日本時間）に自動実行されます！

---

## 📖 詳細ドキュメント

詳細な手順、トラブルシューティング、コスト見積もりなどは以下を参照してください:

**[cloud/README.md](cloud/README.md)**

---

## 🔧 カスタマイズ

### 実行スケジュールの変更

```bash
# 例: 毎日14:00 JST (5:00 UTC) に実行
export GCP_SCHEDULE="0 5 * * *"
./setup-scheduler.sh
```

### リージョンの変更

```bash
export GCP_REGION="asia-northeast1"  # 東京リージョン
./deploy.sh
```

### メモリ/CPUの調整

`cloud/deploy.sh`の84-85行目を編集:

```bash
--memory 4Gi \   # メモリを増やす
--cpu 2 \        # CPUを増やす
```

---

## 💡 ヒント

- **初回デプロイ**: 15-20分程度かかります
- **更新デプロイ**: 5-10分程度で完了します
- **コスト**: 月額約$1-2（外部API費用は別途）
- **ログ確認**: Google Cloud Consoleで確認できます

---

## 🆘 サポート

問題が発生した場合:

1. **[MAINTENANCE.md](MAINTENANCE.md)** - メンテナンス・トラブルシューティングガイド
   - 背景画像の問題
   - プロジェクトクリーンアップ
   - デバッグ方法
2. **[cloud/README.md](cloud/README.md)** - 詳細なデプロイガイド
3. **Cloud Runログ**: https://console.cloud.google.com/run/jobs
4. **Cloud Buildログ**: https://console.cloud.google.com/cloud-build

---

## 📚 関連ドキュメント

- **MAINTENANCE.md** - プロジェクトメンテナンスガイド（背景画像修正履歴、クリーンアップ、デバッグ）
- **cloud/README.md** - 詳細なデプロイ手順とトラブルシューティング

---

**Happy Deploying! 🎃👻**

**最終更新**: 2025-11-18
