#!/usr/bin/env python3
"""
ホラーラジオ自動生成スケジューラー
定期的にホラーラジオ動画を生成します
"""

import schedule
import time
import logging
from datetime import datetime
from main import main

# ログ設定
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('scheduler.log'),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger(__name__)


def run_horror_radio_generation():
    """ホラーラジオ生成を実行"""
    try:
        logger.info("=" * 60)
        logger.info("ホラーラジオ自動生成を開始します")
        logger.info(f"実行時刻: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        logger.info("=" * 60)

        main()

        logger.info("=" * 60)
        logger.info("ホラーラジオ自動生成が完了しました")
        logger.info("=" * 60)

    except Exception as e:
        logger.error(f"エラーが発生しました: {e}")
        import traceback
        logger.error(traceback.format_exc())


def main_scheduler():
    """スケジューラーのメイン関数"""
    print("=" * 60)
    print("ホラーラジオ自動生成スケジューラー")
    print("=" * 60)
    print("\n設定された実行スケジュール:")
    print("  - 毎日 23:00 に実行（深夜ラジオらしく）")
    print("  - 手動実行: scheduler.pyを実行")
    print("\nスケジューラーを開始しました...")
    print("停止するには Ctrl+C を押してください")
    print("=" * 60 + "\n")

    # 毎日23:00に実行
    schedule.every().day.at("23:00").do(run_horror_radio_generation)

    # スケジューラーを無限ループで実行
    try:
        while True:
            schedule.run_pending()
            time.sleep(60)  # 1分ごとにチェック
    except KeyboardInterrupt:
        print("\n\nスケジューラーを停止しました")
        logger.info("スケジューラーが手動で停止されました")


if __name__ == "__main__":
    # コマンドライン引数で即時実行をサポート
    import sys

    if len(sys.argv) > 1 and sys.argv[1] == "--now":
        # 即時実行
        print("即時実行モード: ホラーラジオ生成を今すぐ実行します\n")
        run_horror_radio_generation()
    else:
        # スケジューラーモード
        main_scheduler()
