#!/usr/bin/env python3
"""
ホラーラジオ台本生成モジュール
ホラー話からラジオ番組形式の台本を生成します
"""

import os
import re
import yaml
import csv
from anthropic import Anthropic
from dotenv import load_dotenv
from datetime import datetime

load_dotenv()


class ScriptGenerator:
    def __init__(self, config_path="config/horror_sources.yaml"):
        """台本生成クラスの初期化"""
        api_key = os.getenv("ANTHROPIC_API_KEY")
        if not api_key:
            raise ValueError("ANTHROPIC_API_KEY が設定されていません")

        self.client = Anthropic(api_key=api_key)

        # 設定ファイルから番組設定を読み込む
        self.radio_settings = self._load_radio_settings(config_path)

    def _load_radio_settings(self, config_path):
        """設定ファイルからラジオ番組設定を読み込む"""
        try:
            with open(config_path, 'r', encoding='utf-8') as f:
                config = yaml.safe_load(f)
                return config.get('radio_settings', {
                    'program_name': '深夜の怖い話ラジオ',
                    'host_name': 'ミサキ',
                    'guest_name': 'タケシ'
                })
        except Exception as e:
            print(f"設定ファイル読み込みエラー: {e}")
            return {
                'program_name': '深夜の怖い話ラジオ',
                'host_name': 'ミサキ',
                'guest_name': 'タケシ'
            }

    def generate_continuation_story(self, horror_story, story_number):
        """Generate a continuation story for multi-story episodes (without opening/closing)"""

        program_name = self.radio_settings['program_name']
        narrator_name = self.radio_settings.get('narrator_name', 'The Narrator')

        prompt = f"""
        You are a scriptwriter for a late-night horror narration show called "{program_name}".
        This is story #{story_number} in a MULTI-STORY episode. Create a script where {narrator_name} transitions from the previous story and narrates a new horror story.

        【Horror Story Content】
        {horror_story}

        **IMPORTANT**: If the source material is in Japanese, you must:
        - Translate it naturally into English while preserving the horror atmosphere
        - Adapt Japanese cultural elements for English-speaking audiences
        - Keep Japanese horror aesthetics (subtlety, psychological dread, cultural context)
        - Mention the Japanese origin if relevant
        - Preserve unique Japanese horror elements with brief explanations

        【Show Tone】
        - Atmosphere of a late-night radio show - calm, deep, and haunting
        - Narrated in a low, steady male voice
        - Immersive presence and building tension
        - Eerie yet refined delivery

        【Narrator Character - {narrator_name}】
        - Deep, calm male voice
        - Objective narration with atmospheric delivery
        - Cool, intellectual personality

        【Script Requirements】
        1. Transition (2-3 sentences): Brief transition from previous story
           - Examples: "And now, for our next tale..." / "But that's not all for tonight..."
           - Keep it minimal and atmospheric
        2. Story Introduction (2-3 sentences): Introduce this specific story
        3. Main Story: Narrate the story in a reading format
           - Follow chronological order with immersive detail
           - Elaborate on key moments to heighten tension
           - Use phrases like "it's said that..." or "according to the account..."
           - Include pauses and silences (use "...")
        4. Brief Reflection (2-3 sentences): Short thoughts after the story
           - DO NOT use closing phrases like "thank you for listening" or "goodbye"
           - Keep listeners engaged for the next story
        5. Total length: 7-10 minutes (40-60 sentences, each max 80 characters)
        6. **Important**: Keep each line concise, around 60-80 characters per line
        7. DO NOT include opening greetings or final closing remarks

        【Output Format】
        You must output in this format:

        【Transition】
        {narrator_name}: (transition narration)

        【Story Introduction】
        {narrator_name}: (introduction)
        {narrator_name}: (introduction)

        【Main Story】
        {narrator_name}: (narration)
        {narrator_name}: (narration)
        ...

        【Reflection】
        {narrator_name}: (reflection)
        {narrator_name}: (reflection)

        """

        try:
            print(f"🎙️ Story #{story_number} 台本を生成中...")

            response = self.client.messages.create(
                model="claude-sonnet-4-5",
                max_tokens=8000,
                messages=[
                    {"role": "user", "content": prompt}
                ]
            )

            # レスポンスからテキストコンテンツを抽出
            script_content = ""
            for block in response.content:
                if block.type == "text":
                    script_content += block.text + "\n"

            script_content = script_content.strip()
            print(f"✅ Story #{story_number} 台本生成完了")

            return script_content

        except Exception as e:
            print(f"❌ Story #{story_number} 台本生成エラー: {e}")
            import traceback
            traceback.print_exc()
            return None

    def generate_script(self, horror_story):
        """Generate radio script from horror story"""

        program_name = self.radio_settings['program_name']
        narrator_name = self.radio_settings.get('narrator_name', 'The Narrator')
        narration_style = self.radio_settings.get('narration_style', 'single')

        prompt = f"""
        You are a scriptwriter for a late-night horror narration show called "{program_name}".
        Create a script where {narrator_name} narrates a horror story alone.

        【Horror Story Content】
        {horror_story}

        **IMPORTANT**: If the source material is in Japanese, you must:
        - Translate it naturally into English while preserving the horror atmosphere
        - Adapt Japanese cultural elements for English-speaking audiences (e.g., explain what a "kotatsu" is if needed)
        - Keep Japanese horror aesthetics (subtlety, psychological dread, cultural context)
        - Mention the Japanese origin: "This tale comes from Japan..." or "A story from the Japanese internet..."
        - Preserve unique Japanese horror elements (yokai, onryo, etc.) with brief explanations

        【Show Tone】
        - Atmosphere of a late-night radio show - calm, deep, and haunting
        - Narrated in a low, steady male voice
        - Immersive presence and building tension
        - Eerie yet refined delivery
        - If the story is Japanese, add an exotic, cross-cultural mystery element

        【Narrator Character】

        ◆ {narrator_name}
        - Deep, calm male voice
        - Perspective: Objective narration (no first-person)
        - Tone: Composed and articulate, mixing formal and conversational styles
        - Personality: Cool, intellectual. Delivers horror objectively yet with atmosphere
        - Speaking style:
          - Slow, deliberate pacing to build atmosphere
          - Strategic pauses at key moments
          - Understated emotion - letting the story speak for itself enhances the fear
          - Occasional direct address to listeners
          - When presenting Japanese stories, acts as a cultural bridge
        - Example phrases:
          - "Good evening. Welcome to {program_name}."
          - "Tonight's tale comes from Japan... a story shared on the Japanese internet."
          - "Have you ever experienced something like this...?"
          - "Let's explore what happened that night."

        【Script Requirements】
        1. Opening: Greeting and introduction to tonight's story (3-5 sentences)
        2. Main Story: Narrate the story in a reading format
           - Follow chronological order with immersive detail
           - Elaborate on key moments to heighten tension
           - Use phrases like "it's said that..." or "according to the account..."
           - Include pauses and silences (use "...")
           - Occasionally address the listeners directly
        3. Reflection: Brief analysis or thoughts after the story (3-5 sentences)
        4. Closing: Final words and message to listeners (2-3 sentences)
        5. Total length: 8-12 minutes (50-70 sentences, each max 80 characters)
        6. Break into paragraphs for readability
        7. **Important**: Keep each line concise, around 60-80 characters per line

        【Output Format】
        You must output in this format:

        【Opening】
        {narrator_name}: (narration)
        {narrator_name}: (narration)
        ...

        【Main Story】
        {narrator_name}: (narration)
        {narrator_name}: (narration)
        ...

        【Reflection】
        {narrator_name}: (narration)
        {narrator_name}: (narration)
        ...

        【Closing】
        {narrator_name}: (narration)
        {narrator_name}: (narration)

        """

        try:
            print("🎙️ Claude Sonnet 4.5で台本を生成中...")

            response = self.client.messages.create(
                model="claude-sonnet-4-5",
                max_tokens=8000,
                messages=[
                    {"role": "user", "content": prompt}
                ]
            )

            # レスポンスからテキストコンテンツを抽出
            script_content = ""
            for block in response.content:
                if block.type == "text":
                    script_content += block.text + "\n"

            script_content = script_content.strip()
            print("✅ 台本生成完了")

            return script_content

        except Exception as e:
            print(f"❌ 台本生成エラー: {e}")
            import traceback
            traceback.print_exc()
            return None

    def generate_youtube_metadata(self, script_content):
        """Generate compelling YouTube metadata based on the script content"""

        # Check if this is a multi-story compilation
        is_compilation = "【Story 2】" in script_content or "【Story 3】" in script_content

        if is_compilation:
            prompt = f"""
            You are a YouTube marketing expert specializing in horror content.

            Based on the following horror narration script CONTAINING MULTIPLE STORIES, create compelling YouTube metadata that will attract viewers and maximize clicks.

            【Script Content】
            {script_content[:4000]}...

            【Task】
            Analyze the script (which contains MULTIPLE horror stories) and create:

            1. **Title** (60-70 characters max):
               - Indicate this is a COMPILATION of multiple stories
               - Use format like: "3 True Horror Stories | [Main Theme]"
               - Or: "[Number] Chilling Tales - Japanese Horror Compilation"
               - Or: "True Horror Stories Vol. [X] - [Theme]"
               - Make it clear viewers get MULTIPLE stories for longer viewing
               - Use words: Collection, Compilation, Stories (plural), Tales

            2. **Description** (200-300 characters):
               - Mention this contains MULTIPLE horror stories (~30 minutes)
               - Tease 1-2 story hooks without spoiling
               - Format: "Tonight's episode features [number] chilling tales: [brief tease of stories]. Each story more terrifying than the last..."
               - End with: "Welcome to Midnight Horror Tales - your source for chilling true stories and urban legends."

            3. **Tags** (10-12 tags, comma-separated):
               - Include: horror stories compilation, multiple horror stories, horror story collection
               - Add general tags: horror story, scary story, true horror, horror narration, creepypasta
               - Add story-specific tags based on content themes
               - Include: midnight horror tales, late night horror, long horror video
               - Add emotional tags: disturbing, unsettling, terrifying

            【Output Format】
            Title: [Your compelling title here]
            Description: [Your hook description here]
            Tags: [tag1, tag2, tag3, ...]

            Be creative and emphasize the VALUE of multiple stories!
            """
        else:
            prompt = f"""
            You are a YouTube marketing expert specializing in horror content.

            Based on the following horror narration script, create compelling YouTube metadata that will attract viewers and maximize clicks.

            【Script Content】
            {script_content[:3000]}...

            【Task】
            Analyze the script and create:

            1. **Title** (60-70 characters max):
               - Identify the core horror element/hook from the story
               - Use powerful, attention-grabbing words: "Terrifying", "True", "Unexplained", "Chilling", "Real"
               - Make viewers curious about what happened
               - Format examples:
                 * "True Horror: [Main Hook] | Real Story"
                 * "The [Creepy Object/Event] - Japanese Horror Story"
                 * "[Intriguing Question]? - Chilling True Tale"
               - DO NOT use generic titles like "Horror Story Episode"

            2. **Description** (150-250 characters):
               - Start with an intriguing question or shocking statement from the story
               - Tease the plot without revealing the ending
               - Create suspense and curiosity
               - End with: "Welcome to Midnight Horror Tales - your source for chilling true stories and urban legends."
               - If it's from Japan/Reddit, mention that

            3. **Tags** (8-10 tags, comma-separated):
               - Include general tags: horror story, scary story, true horror, horror narration, creepypasta
               - Add story-specific tags based on content (e.g., japanese horror, stalker, paranormal, urban legend)
               - Include: midnight horror tales, late night horror
               - Add emotional tags: disturbing, unsettling, terrifying

            【Output Format】
            Title: [Your compelling title here]
            Description: [Your hook description here]
            Tags: [tag1, tag2, tag3, ...]

            Be creative and make it irresistible to horror fans!
            """

        try:
            print("📝 台本内容からYouTubeメタデータを生成中...")

            response = self.client.messages.create(
                model="claude-sonnet-4-5",
                max_tokens=1000,
                messages=[
                    {"role": "user", "content": prompt}
                ]
            )

            # Extract metadata from response
            metadata_text = ""
            for block in response.content:
                if block.type == "text":
                    metadata_text += block.text

            # Parse the generated metadata
            title_match = re.search(r'Title:\s*(.+?)(?:\n|$)', metadata_text, re.MULTILINE)
            description_match = re.search(r'Description:\s*(.+?)(?:\n|$)', metadata_text, re.MULTILINE | re.DOTALL)
            tags_match = re.search(r'Tags:\s*(.+?)(?:\n|$)', metadata_text, re.MULTILINE)

            youtube_title = title_match.group(1).strip() if title_match else None
            youtube_description = description_match.group(1).strip() if description_match else None
            youtube_tags = tags_match.group(1).strip() if tags_match else None

            print(f"✅ メタデータ生成完了")
            print(f"   タイトル: {youtube_title}")

            return {
                'title': youtube_title,
                'description': youtube_description,
                'tags': youtube_tags
            }

        except Exception as e:
            print(f"⚠️  メタデータ生成エラー: {e}")
            return None

    def save_to_file(self, script_content, horror_story):
        """台本をファイルとCSVに保存"""
        try:
            # タイムスタンプ生成
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            script_filename = f"data/scripts/horror_script_{timestamp}.txt"
            full_script_filename = f"data/scripts/horror_script_{timestamp}_full.txt"

            # ディレクトリ作成
            os.makedirs(os.path.dirname(script_filename), exist_ok=True)

            # 完全な台本も保存（バックアップ用）
            with open(full_script_filename, "w", encoding="utf-8") as f:
                f.write(script_content)

            # 台本から音声化する部分だけを抽出（YouTubeメタデータを除外）
            script_for_audio = self._extract_narration_only(script_content)

            # 台本をテキストファイルに保存（音声化する内容のみ）
            with open(script_filename, "w", encoding="utf-8") as f:
                f.write(script_for_audio)

            print(f"✅ 台本を {script_filename} に保存しました")
            print(f"✅ 完全な台本を {full_script_filename} に保存しました")

            # YouTubeメタデータをCSVに保存
            self._save_youtube_metadata(script_content, horror_story, timestamp)

            return script_filename

        except Exception as e:
            print(f"❌ ファイル保存エラー: {e}")
            import traceback
            traceback.print_exc()
            return None

    def _extract_narration_only(self, script_content):
        """台本から音声化する部分だけを抽出（メタデータとセクション見出しを除外）"""
        # "---" 以降のYouTubeメタデータ部分を削除
        if "---" in script_content:
            script_content = script_content.split("---")[0].strip()

        # セクション見出し（【〜】）を削除
        lines = script_content.split("\n")
        narration_lines = []

        for line in lines:
            # セクション見出しをスキップ
            if line.strip().startswith("【") and line.strip().endswith("】"):
                continue
            # 空行を保持（間を表現するため）
            if line.strip() == "":
                narration_lines.append("")
            # ナレーション行を保持
            elif ":" in line:
                narration_lines.append(line)

        return "\n".join(narration_lines).strip()

    def _save_youtube_metadata(self, script_content, horror_story, timestamp):
        """YouTubeメタデータをCSVに保存"""
        try:
            csv_filename = "data/youtube_content.csv"
            os.makedirs(os.path.dirname(csv_filename), exist_ok=True)

            # CSVファイルが存在しない場合、ヘッダーを書き込む
            file_exists = os.path.exists(csv_filename)

            # Generate YouTube metadata based on script content
            metadata = self.generate_youtube_metadata(script_content)

            if metadata and metadata['title']:
                youtube_title = metadata['title']
                youtube_description = metadata['description']
                youtube_tags = metadata['tags']
            else:
                # Fallback to defaults if generation fails
                youtube_title = f"Midnight Horror Tales - Episode {timestamp}"
                youtube_description = "Welcome to Midnight Horror Tales - your source for chilling true stories and urban legends from around the world. Tonight's story will keep you up at night..."
                youtube_tags = "horror story, scary story, true horror, creepypasta, horror narration, midnight horror tales, late night horror, real horror"

            # ホラー話のタイトルも抽出
            horror_title_match = re.search(r'タイトル:\s*(.+)', horror_story)
            horror_title = horror_title_match.group(1).strip() if horror_title_match else "不明"

            # CSVに書き込み
            with open(csv_filename, 'a', newline='', encoding='utf-8') as f:
                writer = csv.writer(f)

                # ヘッダーを書き込む（ファイルが新規の場合）
                if not file_exists:
                    writer.writerow(['timestamp', 'youtube_title', 'youtube_description', 'youtube_tags', 'horror_title'])

                # データを書き込む
                writer.writerow([timestamp, youtube_title, youtube_description, youtube_tags, horror_title])

            print(f"✅ YouTubeメタデータを {csv_filename} に保存しました")

        except Exception as e:
            print(f"⚠️  YouTubeメタデータの保存に失敗: {e}")


if __name__ == "__main__":
    # テスト実行
    test_story = """
    【ホラー話】
    タイトル: 深夜の電話
    カテゴリ: 心霊体験
    本文:
    それは夏の深夜のことだった。
    私は一人暮らしのアパートで眠れずにいた。
    突然、電話が鳴り響いた...
    """

    generator = ScriptGenerator()
    script = generator.generate_script(test_story)

    if script:
        print("\n" + "="*80)
        print("生成した台本:")
        print("="*80)
        print(script)
        generator.save_to_file(script, test_story)
    else:
        print("台本の生成に失敗しました")
