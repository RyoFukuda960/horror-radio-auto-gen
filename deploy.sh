#!/bin/bash

# このスクリプトは非推奨です
# 新しいデプロイスクリプトは cloud/ ディレクトリにあります

echo "========================================="
echo "⚠️  このスクリプトは非推奨です"
echo "========================================="
echo ""
echo "新しいデプロイスクリプトを使用してください:"
echo ""
echo "  cd cloud"
echo "  ./deploy.sh"
echo ""
echo "詳細は cloud/README.md を参照してください"
echo ""
echo "========================================="
echo ""
echo "新しいスクリプトに切り替えますか？ (y/N)"
read -r response

if [[ "$response" =~ ^([yY][eE][sS]|[yY])$ ]]; then
    cd cloud
    exec ./deploy.sh
else
    echo "終了します"
    exit 1
fi
