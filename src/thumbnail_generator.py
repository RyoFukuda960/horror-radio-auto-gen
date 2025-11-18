#!/usr/bin/env python3
"""
YouTubeサムネイル生成モジュール
ホラーラジオ番組用のサムネイル画像を自動生成します
"""

import os
import re
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import random
from datetime import datetime

class ThumbnailGenerator:
    """YouTubeサムネイル生成クラス"""

    def __init__(self, config=None):
        """
        ThumbnailGeneratorの初期化

        Args:
            config: dict - 設定（オプション）
        """
        self.config = config or {}
        self.thumbnail_dir = self.config.get('thumbnail_dir', 'data/thumbnails')
        self.width = self.config.get('width', 1280)
        self.height = self.config.get('height', 720)

        # 背景画像の設定
        self.background_image_path = self.config.get('background_image', 'サムネイルと動画背景テンプレ.png')

        # フォント設定
        self.font_path = self._find_japanese_font()

        # ディレクトリを作成
        if not os.path.exists(self.thumbnail_dir):
            os.makedirs(self.thumbnail_dir)

    def _find_japanese_font(self):
        """
        システムから日本語フォントを探す

        Returns:
            str: フォントファイルのパス
        """
        font_candidates = [
            # macOSフォント
            '/System/Library/Fonts/ヒラギノ角ゴシック W6.ttc',  # 太字
            '/System/Library/Fonts/ヒラギノ角ゴシック W4.ttc',
            '/Library/Fonts/Arial Unicode.ttf',
            # Linuxフォント
            '/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc',
            '/usr/share/fonts/truetype/noto/NotoSansCJK-Bold.ttc',
        ]

        for font_path in font_candidates:
            if os.path.exists(font_path):
                return font_path

        return None

    def create_thumbnail(self, title, output_name=None):
        """
        サムネイル画像を生成

        Args:
            title: str - 動画タイトル
            output_name: str - 出力ファイル名（拡張子なし）

        Returns:
            str: 生成されたサムネイルのパス
        """
        # 背景画像を読み込む
        if os.path.exists(self.background_image_path):
            img = Image.open(self.background_image_path)
            img = img.resize((self.width, self.height), Image.LANCZOS)
            if img.mode != 'RGB':
                img = img.convert('RGB')
        else:
            # 背景画像がない場合は単色背景
            img = Image.new('RGB', (self.width, self.height), (20, 15, 35))

        # RGBA変換
        img = img.convert('RGBA')

        # オーバーレイを作成（暗くする）
        overlay = Image.new('RGBA', (self.width, self.height), (0, 0, 0, 120))
        img = Image.alpha_composite(img, overlay)

        draw = ImageDraw.Draw(img)

        # フォントを読み込む
        if self.font_path:
            try:
                title_font = ImageFont.truetype(self.font_path, 90)
                subtitle_font = ImageFont.truetype(self.font_path, 50)
            except:
                title_font = ImageFont.load_default()
                subtitle_font = ImageFont.load_default()
        else:
            title_font = ImageFont.load_default()
            subtitle_font = ImageFont.load_default()

        # Program name at the top
        program_name = "Midnight Horror Tales"

        # テキストサイズを取得（新しい方法）
        bbox = draw.textbbox((0, 0), program_name, font=subtitle_font)
        program_width = bbox[2] - bbox[0]

        # 上部に番組名を配置
        program_x = (self.width - program_width) // 2
        program_y = 50

        # 縁取り付きテキスト（番組名）
        outline_color = (0, 0, 0)
        text_color = (255, 200, 100)  # 暖色系

        for adj_x in range(-3, 4):
            for adj_y in range(-3, 4):
                draw.text((program_x + adj_x, program_y + adj_y), program_name,
                         font=subtitle_font, fill=outline_color)
        draw.text((program_x, program_y), program_name, font=subtitle_font, fill=text_color)

        # タイトルを複数行に分割
        max_chars_per_line = 15
        title_lines = []
        current_line = ""

        # 【】などの装飾を除去
        clean_title = re.sub(r'【.*?】', '', title).strip()
        clean_title = clean_title.replace('**', '').strip()

        for char in clean_title:
            current_line += char
            if len(current_line) >= max_chars_per_line:
                title_lines.append(current_line)
                current_line = ""

        if current_line:
            title_lines.append(current_line)

        # タイトルを中央に配置
        line_height = 110
        total_height = len(title_lines) * line_height
        start_y = (self.height - total_height) // 2 - 20

        # 各行を描画
        for i, line in enumerate(title_lines):
            bbox = draw.textbbox((0, 0), line, font=title_font)
            line_width = bbox[2] - bbox[0]

            text_x = (self.width - line_width) // 2
            text_y = start_y + (i * line_height)

            # 縁取り（太めの黒）
            for adj_x in range(-4, 5):
                for adj_y in range(-4, 5):
                    draw.text((text_x + adj_x, text_y + adj_y), line,
                             font=title_font, fill=(0, 0, 0))

            # 本文（白）
            draw.text((text_x, text_y), line, font=title_font, fill=(255, 255, 255))

        # Add horror warning marker
        warning_text = "⚠ LATE NIGHT HORROR ⚠"
        bbox = draw.textbbox((0, 0), warning_text, font=subtitle_font)
        warning_width = bbox[2] - bbox[0]

        warning_x = (self.width - warning_width) // 2
        warning_y = self.height - 100

        # 赤い縁取り
        for adj_x in range(-2, 3):
            for adj_y in range(-2, 3):
                draw.text((warning_x + adj_x, warning_y + adj_y), warning_text,
                         font=subtitle_font, fill=(150, 0, 0))
        draw.text((warning_x, warning_y), warning_text, font=subtitle_font, fill=(255, 100, 100))

        # RGB変換
        img = img.convert('RGB')

        # ファイル名を生成
        if output_name:
            filename = f"{output_name}.jpg"
        else:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"thumbnail_{timestamp}.jpg"

        output_path = os.path.join(self.thumbnail_dir, filename)

        # 保存（高品質）
        img.save(output_path, quality=95, optimize=True)

        print(f"✅ サムネイルを生成しました: {output_path}")
        return output_path


if __name__ == "__main__":
    # テスト実行
    generator = ThumbnailGenerator()

    test_title = "【怪談朗読】深夜2時のノック〜クローゼットの内側から〜"
    thumbnail_path = generator.create_thumbnail(test_title, "test_thumbnail")

    print(f"\nサムネイルを確認:")
    print(f"   open {thumbnail_path}")
