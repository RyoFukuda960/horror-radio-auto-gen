#!/usr/bin/env python3
"""
ホラーラジオ自動生成システム
ホラー話を取得し、台本を生成して、動画化し、YouTubeに投稿します
"""

import logging
import os
import csv
from datetime import datetime
from src.horror_fetcher import HorrorFetcher
from src.script_generator import ScriptGenerator
from src.audio_generator import AudioGenerator
from src.video_generator import VideoGenerator
from src.youtube_uploader import YouTubeUploader
from src.thumbnail_generator import ThumbnailGenerator
from src.storage_uploader import StorageUploader
from dotenv import load_dotenv

logger = logging.getLogger(__name__)


def main():
    """メイン実行関数"""
    print("=" * 60)
    print("ホラーラジオ自動生成システム")
    print("深夜の怖い話ラジオ - 自動生成プログラム（30分版）")
    print("=" * 60)

    # 環境変数を読み込む
    load_dotenv()

    # 複数話生成の設定
    MIN_TOTAL_CHARACTERS = 50000  # 最低5万文字（約30分の動画）

    try:
        fetcher = HorrorFetcher()
        generator = ScriptGenerator()

        all_horror_stories = []
        all_scripts = []
        combined_script = ""
        story_num = 0

        # 5万文字に達するまで無制限に話を生成
        while len(combined_script) < MIN_TOTAL_CHARACTERS:
            story_num += 1
            print("\n" + "=" * 60)
            print(f"📖 Story {story_num} を生成中...")
            print(f"   現在の文字数: {len(combined_script):,} / {MIN_TOTAL_CHARACTERS:,} 文字")
            print("=" * 60)

            # ホラー話取得
            print(f"\n[Story {story_num}] ホラー話を取得中...")
            horror_story = fetcher.fetch_horror_story()

            if not horror_story:
                print(f"❌ Story {story_num} の取得に失敗しました。スキップします。")
                continue

            print(f"✅ Story {story_num} の取得が完了しました")
            print("\n" + "-" * 60)
            print(f"取得したホラー話 #{story_num}:")
            print("-" * 60)
            print(horror_story[:300] + "..." if len(horror_story) > 300 else horror_story)
            print("-" * 60)

            # ローカルファイルに保存
            fetcher.save_to_file(horror_story)
            all_horror_stories.append(horror_story)

            # 台本生成
            print(f"\n[Story {story_num}] ラジオ台本を生成中...")

            # 最初の話の場合はオープニング付き、それ以降は継続用の台本を生成
            if story_num == 1:
                script_content = generator.generate_script(horror_story)
            else:
                # 2話目以降は継続用のメソッドを使用
                script_content = generator.generate_continuation_story(horror_story, story_num)

            if not script_content:
                print(f"❌ Story {story_num} の台本生成に失敗しました。スキップします。")
                continue

            print(f"✅ Story {story_num} の台本生成が完了しました")
            all_scripts.append(script_content)

            # 台本を結合（話の間に区切りを追加）
            if story_num > 1:
                # 次の話への移行ナレーションを追加
                transition = f"\n\n【Story {story_num}】\n"
                combined_script += transition

            combined_script += script_content

        if not all_scripts:
            print("❌ すべての台本生成に失敗しました")
            return

        # エンディングを追加
        narrator_name = generator.radio_settings.get('narrator_name', 'The Narrator')
        ending = f"""

【Closing】
{narrator_name}: And with that, we've reached the end of tonight's tales.
{narrator_name}: I hope these stories have sent a chill down your spine.
{narrator_name}: Until next time... stay safe in the dark.
{narrator_name}: This has been Midnight Horror Tales. Good night.
"""
        combined_script += ending

        print("\n" + "=" * 60)
        print(f"✅ {len(all_scripts)}話の台本を生成しました")
        print(f"📊 最終文字数: {len(combined_script):,} 文字")
        print(f"✅ 目標文字数 ({MIN_TOTAL_CHARACTERS:,}文字) を達成しました！")
        print("=" * 60)
        print("結合した台本（抜粋）:")
        print("=" * 60)
        print(combined_script[:1000] + "..." if len(combined_script) > 1000 else combined_script)
        print("=" * 60)

        # 結合した台本を保存
        saved_file = generator.save_to_file(combined_script, "\n\n---STORY BREAK---\n\n".join(all_horror_stories))

        # 音声ファイル生成
        print("\n[3/5] 音声ファイルを生成中...")
        audio_files = None
        try:
            audio_gen = AudioGenerator()

            # ElevenLabs APIの可用性を確認
            if audio_gen.check_server_availability():
                print("✅ ElevenLabs APIに接続しました")

                # 結合した台本から音声ファイルを生成
                audio_files = audio_gen.parse_script_and_generate_audio(combined_script)

                if audio_files:
                    print(f"✅ {len(audio_files)}個の音声ファイルを生成しました")
                    print("\n生成された音声ファイル:")
                    for i, audio in enumerate(audio_files[:5], 1):
                        print(f"  {i}. {audio['speaker']}: {audio['file_path']}")
                    if len(audio_files) > 5:
                        print(f"  ... 他 {len(audio_files) - 5}個")
                else:
                    print("⚠️  音声ファイルの生成に失敗しました")
            else:
                print("⚠️  AivisSpeechサーバーが起動していません")
                print("    音声ファイルの生成をスキップします")
                print("    ※ AivisSpeechサーバーを起動してから再度実行してください")
        except Exception as e:
            print(f"⚠️  音声生成エラー: {e}")
            print("    音声ファイルの生成をスキップします")

        # 動画生成
        print("\n[4/5] 動画ファイルを生成中...")
        video_path = None
        try:
            if audio_files:
                video_gen = VideoGenerator()

                # 台本ファイル名から動画名を生成
                if saved_file:
                    video_name = os.path.splitext(os.path.basename(saved_file))[0]
                else:
                    video_name = None

                print(f"  → 字幕フレームを生成中...")
                print(f"  → 動画名: {video_name}")
                print(f"  → 音声ファイル数: {len(audio_files)}")

                video_path = video_gen.create_video_from_audio_files(audio_files, video_name)

                if video_path:
                    print(f"✅ 動画ファイルを生成しました: {video_path}")
                else:
                    print("⚠️  動画ファイルの生成に失敗しました")
            else:
                print("⚠️  音声ファイルが生成されていないため、動画生成をスキップします")
        except Exception as e:
            import traceback
            print(f"⚠️  動画生成エラー: {e}")
            print(f"    詳細: {traceback.format_exc()}")
            print("    動画ファイルの生成をスキップします")

        # YouTubeアップロード
        print("\n[5/5] YouTubeアップロード...")
        youtube_url = None

        if video_path and os.path.exists(video_path):
            try:
                # Check if client_secrets.json exists
                if not os.path.exists('client_secrets.json'):
                    print("⚠️  client_secrets.json が見つかりません")
                    print("    YouTube自動アップロードを使用するには:")
                    print("    1. https://console.cloud.google.com/ でプロジェクトを作成")
                    print("    2. YouTube Data API v3 を有効化")
                    print("    3. OAuth 2.0 認証情報を作成（デスクトップアプリ）")
                    print("    4. JSONをダウンロードして client_secrets.json として保存")
                    print(f"\n    生成された動画: {video_path}")
                    print("    手動でアップロードしてください")
                else:
                    # Read YouTube metadata from CSV
                    youtube_metadata = None
                    csv_path = 'data/youtube_content.csv'

                    if os.path.exists(csv_path):
                        with open(csv_path, 'r', encoding='utf-8') as f:
                            reader = csv.DictReader(f)
                            rows = list(reader)
                            if rows:
                                youtube_metadata = rows[-1]  # Get the latest entry

                    if youtube_metadata:
                        # Generate thumbnail
                        print("  → サムネイル生成中...")
                        thumbnail_gen = ThumbnailGenerator()
                        timestamp = os.path.basename(video_path).replace('horror_script_', '').replace('.mp4', '')
                        thumbnail_path = thumbnail_gen.create_thumbnail(
                            youtube_metadata['youtube_title'],
                            f"thumbnail_{timestamp}"
                        )

                        # Upload to YouTube
                        print("  → YouTube API認証中...")
                        uploader = YouTubeUploader()

                        if uploader.authenticate():
                            # Get channel info
                            channel_info = uploader.get_channel_info()
                            if channel_info:
                                print(f"  → チャンネル: {channel_info['title']}")

                            # Parse tags
                            tags = [tag.strip() for tag in youtube_metadata['youtube_tags'].split(',')]

                            # Upload video
                            video_id = uploader.upload_video(
                                video_path=video_path,
                                title=youtube_metadata['youtube_title'],
                                description=youtube_metadata['youtube_description'],
                                tags=tags,
                                category_id='24',  # Entertainment
                                privacy_status='public',  # or 'unlisted' or 'private'
                                thumbnail_path=thumbnail_path
                            )

                            if video_id:
                                youtube_url = f"https://www.youtube.com/watch?v={video_id}"
                                print(f"✅ YouTubeアップロード完了!")
                                print(f"   URL: {youtube_url}")
                            else:
                                print("❌ YouTubeアップロードに失敗しました")
                        else:
                            print("❌ YouTube認証に失敗しました")
                    else:
                        print("⚠️  YouTubeメタデータが見つかりません")
                        print(f"    生成された動画: {video_path}")

            except Exception as e:
                print(f"⚠️  YouTubeアップロードエラー: {e}")
                import traceback
                traceback.print_exc()
                print(f"    生成された動画: {video_path}")
                print("    手動でアップロードしてください")
        else:
            print("⚠️  動画ファイルが生成されていないため、アップロードをスキップします")

        print("\n" + "=" * 60)
        print("全ての処理が完了しました")
        print("=" * 60)

        # 生成されたファイルの一覧を表示
        print("\n生成されたファイル:")
        print(f"  - 台本: {saved_file}")
        if video_path:
            print(f"  - 動画: {video_path}")
        if audio_files:
            print(f"  - 音声: {len(audio_files)}個のファイル")
        if youtube_url:
            print(f"\n📺 YouTube:")
            print(f"  - URL: {youtube_url}")

        # Cloud Storageにアップロード
        try:
            print("\n📤 Cloud Storageにファイルをアップロード中...")
            storage = StorageUploader()

            # Extract timestamp from video filename
            if video_path:
                timestamp = os.path.basename(video_path).replace('horror_script_', '').replace('.mp4', '')
            else:
                timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')

            results = storage.upload_generated_files(timestamp)

            total_uploaded = sum(len(files) for files in results.values())
            print(f"✅ {total_uploaded}個のファイルをCloud Storageにアップロードしました")

            for category, files in results.items():
                if files:
                    print(f"  📁 {category}: {len(files)}個")
                    for file_url in files[:2]:  # Show first 2 files per category
                        print(f"     - {file_url}")
                    if len(files) > 2:
                        print(f"     ... 他 {len(files) - 2}個")
        except Exception as e:
            print(f"⚠️  Cloud Storageアップロードエラー: {e}")
            import traceback
            traceback.print_exc()

    except ValueError as e:
        print(f"❌ 設定エラー: {e}")
        print("\n.env ファイルを確認してください。")

    except Exception as e:
        print(f"❌ エラーが発生しました: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
