#!/usr/bin/env python3
"""
ホラー話取得モジュール
設定ファイルからURLを読み込み、ホラー話を取得します
"""

import os
import random
import yaml
from anthropic import Anthropic
from dotenv import load_dotenv
from datetime import datetime

load_dotenv()


class HorrorFetcher:
    def __init__(self, config_path="config/horror_sources.yaml"):
        """ホラー話取得クラスの初期化"""
        api_key = os.getenv("ANTHROPIC_API_KEY")
        if not api_key:
            raise ValueError("ANTHROPIC_API_KEY が設定されていません")

        self.client = Anthropic(api_key=api_key)
        self.config_path = config_path
        self.sources = self._load_sources()
        self.history_file = "data/horror_history.csv"

        # 履歴ファイルの初期化
        self._init_history_file()

    def _load_sources(self):
        """YAMLファイルからホラー話のソースURLを読み込む"""
        try:
            with open(self.config_path, 'r', encoding='utf-8') as f:
                config = yaml.safe_load(f)
                return config.get('horror_sources', [])
        except Exception as e:
            print(f"設定ファイル読み込みエラー: {e}")
            return []

    def _init_history_file(self):
        """履歴CSVファイルを初期化"""
        if not os.path.exists(self.history_file):
            os.makedirs(os.path.dirname(self.history_file), exist_ok=True)
            with open(self.history_file, 'w', encoding='utf-8') as f:
                f.write("timestamp,title,source_name,source_url,category\n")

    def _save_to_history(self, title, source_name, source_url, category):
        """取得した話を履歴に保存"""
        try:
            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            with open(self.history_file, 'a', encoding='utf-8') as f:
                # CSVエスケープ処理
                title_escaped = title.replace('"', '""')
                f.write(f'"{timestamp}","{title_escaped}","{source_name}","{source_url}","{category}"\n')
        except Exception as e:
            print(f"履歴保存エラー: {e}")

    def fetch_horror_story(self):
        """ランダムなソースからホラー話を1つ取得"""
        if not self.sources:
            print("❌ ホラー話のソースが設定されていません")
            return None

        # ランダムにソースを選択
        source = random.choice(self.sources)
        print(f"📖 ソース選択: {source['name']} ({source['category']})")
        print(f"   URL: {source['url']}")

        prompt = f"""
        以下のURLにアクセスして、怖い話・ホラー体験談を1つ取得してください：

        URL: {source['url']}

        以下の条件で選んでください：
        - ラジオで紹介するのに適した長さ（3-5分程度で読める）
        - 完結した話（連載途中でないもの）
        - 実話風・体験談風のもの
        - グロテスクすぎない、放送可能なレベルのもの

        以下の形式で返してください：

        【ホラー話】
        タイトル: [話のタイトル]
        カテゴリ: [都市伝説/心霊体験/不可解な体験/など]
        本文:
        [話の内容をそのまま、または要約して記載。
        ラジオで読み上げるのに適した文章にしてください。
        段落分けや句読点を適切に配置してください。]

        ソース: {source['name']}
        """

        try:
            print("🔍 Claude Web Searchで話を取得中...")

            # Claude APIでウェブ検索
            response = self.client.messages.create(
                model="claude-sonnet-4-5",
                max_tokens=8000,
                tools=[{
                    "type": "web_search_20250305",
                    "name": "web_search",
                    "max_uses": 5
                }],
                messages=[
                    {"role": "user", "content": prompt}
                ]
            )

            # レスポンスからテキストコンテンツを抽出
            story_content = ""
            for block in response.content:
                if block.type == "text":
                    story_content += block.text + "\n"

            story_content = story_content.strip()

            if story_content:
                # タイトルを抽出して履歴に保存
                import re
                title_match = re.search(r'タイトル:\s*(.+)', story_content)
                title = title_match.group(1).strip() if title_match else "無題"

                self._save_to_history(
                    title=title,
                    source_name=source['name'],
                    source_url=source['url'],
                    category=source['category']
                )

            print("✅ ホラー話の取得完了")
            return story_content

        except Exception as e:
            print(f"❌ ホラー話取得エラー: {e}")
            import traceback
            traceback.print_exc()
            return None

    def save_to_file(self, content, filename="data/horror_output.txt"):
        """取得したホラー話をファイルに保存"""
        try:
            os.makedirs(os.path.dirname(filename), exist_ok=True)
            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

            # 既存のファイルがあれば読み込む
            existing_content = ""
            if os.path.exists(filename):
                with open(filename, "r", encoding="utf-8") as f:
                    existing_content = f.read()

            # 新しい話を追記
            with open(filename, "w", encoding="utf-8") as f:
                if existing_content:
                    f.write(existing_content)
                    f.write("\n\n" + "="*80 + "\n\n")
                f.write(f"【取得日時: {timestamp}】\n\n")
                f.write(content)

            print(f"✅ ホラー話を {filename} に保存しました")
            return filename
        except Exception as e:
            print(f"❌ ファイル保存エラー: {e}")
            return None


if __name__ == "__main__":
    # テスト実行
    fetcher = HorrorFetcher()
    story = fetcher.fetch_horror_story()

    if story:
        print("\n" + "="*80)
        print("取得したホラー話:")
        print("="*80)
        print(story)
        fetcher.save_to_file(story)
    else:
        print("ホラー話の取得に失敗しました")
