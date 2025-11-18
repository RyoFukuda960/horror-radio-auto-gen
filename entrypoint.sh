#!/bin/bash
set -e

echo "🔐 Secretsをコピー中..."

# Copy secrets from mounted volumes to app directory
if [ -f /secrets/client/data ]; then
    cp /secrets/client/data /app/client_secrets.json
    echo "✅ client_secrets.json をコピーしました"
fi

if [ -f /secrets/token/data ]; then
    cp /secrets/token/data /app/token.pickle
    echo "✅ token.pickle をコピーしました"
fi

echo "🚀 アプリケーションを起動中..."

# Run the main application
exec python3 main.py
