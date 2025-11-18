import os
import json
import logging
import subprocess
import re
from datetime import datetime
from PIL import Image, ImageDraw, ImageFont
import wave

# ロガーの設定
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class VideoGenerator:
    """音声ファイルと台本から動画を生成するクラス"""

    def __init__(self, config=None):
        """
        VideoGeneratorの初期化

        Args:
            config: dict - 設定（オプション）
        """
        self.config = config or {}
        self.video_dir = self.config.get('video_dir', 'data/videos')
        self.frame_dir = self.config.get('frame_dir', 'data/frames')
        self.video_width = self.config.get('video_width', 1280)
        self.video_height = self.config.get('video_height', 720)
        self.fps = self.config.get('fps', 30)
        self.bg_color = self.config.get('bg_color', (30, 30, 40))
        self.text_color = self.config.get('text_color', (255, 255, 255))
        self.speaker_colors = self.config.get('speaker_colors', {
            'The Narrator': (200, 200, 255)  # Slightly blue-tinted white for horror atmosphere
        })

        # 背景画像の設定
        self.background_image_path = self.config.get('background_image', 'cloud/サムネイルと動画背景テンプレ.png')
        self.background_image = None
        self._load_background_image()

        # フォント設定（日本語対応）
        self.font_path = self._find_japanese_font()
        self.font_size = self.config.get('font_size', 48)
        self.speaker_font_size = self.config.get('speaker_font_size', 56)

        # ディレクトリを作成
        if not os.path.exists(self.video_dir):
            os.makedirs(self.video_dir)
            logger.info(f"Created directory: {self.video_dir}")

    def _load_background_image(self):
        """
        背景画像を読み込んでリサイズする
        """
        if os.path.exists(self.background_image_path):
            try:
                # 背景画像を読み込む
                bg_img = Image.open(self.background_image_path)

                # RGBAをRGBに変換（必要な場合）
                if bg_img.mode == 'RGBA':
                    # アルファチャンネルを持つ場合、白背景で合成
                    rgb_img = Image.new('RGB', bg_img.size, (255, 255, 255))
                    rgb_img.paste(bg_img, mask=bg_img.split()[3])  # アルファチャンネルをマスクとして使用
                    bg_img = rgb_img
                elif bg_img.mode != 'RGB':
                    bg_img = bg_img.convert('RGB')

                # 動画サイズにリサイズ
                self.background_image = bg_img.resize((self.video_width, self.video_height), Image.LANCZOS)
                logger.info(f"Loaded background image: {self.background_image_path}")
            except Exception as e:
                logger.warning(f"Failed to load background image: {e}, using solid color")
                self.background_image = None
        else:
            logger.warning(f"Background image not found: {self.background_image_path}, using solid color")
            self.background_image = None

    def _find_japanese_font(self):
        """
        システムから日本語フォントを探す

        Returns:
            str: フォントファイルのパス
        """
        # macOSとLinuxの日本語フォント候補
        font_candidates = [
            # macOSフォント
            '/System/Library/Fonts/ヒラギノ角ゴシック W4.ttc',
            '/System/Library/Fonts/ヒラギノ丸ゴ ProN W4.ttc',
            '/Library/Fonts/Arial Unicode.ttf',
            '/System/Library/Fonts/Supplemental/Arial Unicode.ttf',
            # Linuxフォント (fonts-noto-cjkパッケージ)
            '/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc',
            '/usr/share/fonts/opentype/noto/NotoSerifCJK-Regular.ttc',
            '/usr/share/fonts/truetype/noto/NotoSansCJK-Regular.ttc',
            '/usr/share/fonts/truetype/noto/NotoSerifCJK-Regular.ttc',
        ]

        for font_path in font_candidates:
            if os.path.exists(font_path):
                logger.info(f"Using font: {font_path}")
                return font_path

        logger.warning("Japanese font not found, using default font")
        return None

    def _remove_unsupported_chars(self, text):
        """
        フォントで表示できない文字（絵文字など）を除去

        Args:
            text: str - 元のテキスト

        Returns:
            str: 絵文字を除去したテキスト
        """
        # 絵文字パターン（より正確なUnicode範囲）
        emoji_pattern = re.compile(
            "[\U0001F600-\U0001F64F"  # 顔文字
            "\U0001F300-\U0001F5FF"   # 記号&ピクトグラム
            "\U0001F680-\U0001F6FF"   # 交通&地図記号
            "\U0001F700-\U0001F77F"   # 錬金術記号
            "\U0001F780-\U0001F7FF"   # 幾何学図形拡張
            "\U0001F800-\U0001F8FF"   # 補助矢印-C
            "\U0001F900-\U0001F9FF"   # 補助記号とピクトグラム
            "\U0001FA00-\U0001FA6F"   # チェス記号
            "\U0001FA70-\U0001FAFF"   # 記号と絵文字拡張-A
            "\U00002702-\U000027B0"   # 装飾記号
            "\U000024C2-\U0001F251]", # 囲み文字
            flags=re.UNICODE
        )
        return emoji_pattern.sub('', text)

    def get_audio_duration(self, audio_path):
        """
        Get audio file duration in seconds (supports WAV and MP3)

        Args:
            audio_path: str - Path to audio file

        Returns:
            float: Audio duration in seconds
        """
        try:
            # Try WAV format first
            if audio_path.endswith('.wav'):
                with wave.open(audio_path, 'r') as wav_file:
                    frames = wav_file.getnframes()
                    rate = wav_file.getframerate()
                    duration = frames / float(rate)
                    return duration
            else:
                # For MP3 and other formats, use ffprobe
                result = subprocess.run(
                    ['ffprobe', '-v', 'error', '-show_entries', 'format=duration',
                     '-of', 'default=noprint_wrappers=1:nokey=1', audio_path],
                    stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE,
                    text=True
                )
                duration = float(result.stdout.strip())
                return duration
        except Exception as e:
            logger.error(f"Error getting audio duration: {e}")
            return 0

    def _draw_rounded_rectangle(self, draw, coords, radius, fill):
        """
        角丸の矩形を描画（Pillowには標準で角丸機能がないため自作）

        Args:
            draw: ImageDraw object
            coords: [x1, y1, x2, y2]
            radius: 角の半径
            fill: 塗りつぶし色
        """
        x1, y1, x2, y2 = coords

        # 四角形の本体
        draw.rectangle([x1 + radius, y1, x2 - radius, y2], fill=fill)
        draw.rectangle([x1, y1 + radius, x2, y2 - radius], fill=fill)

        # 四隅の円
        draw.pieslice([x1, y1, x1 + radius * 2, y1 + radius * 2], 180, 270, fill=fill)
        draw.pieslice([x2 - radius * 2, y1, x2, y1 + radius * 2], 270, 360, fill=fill)
        draw.pieslice([x1, y2 - radius * 2, x1 + radius * 2, y2], 90, 180, fill=fill)
        draw.pieslice([x2 - radius * 2, y2 - radius * 2, x2, y2], 0, 90, fill=fill)

    def create_subtitle_frame(self, speaker, dialogue, frame_path):
        """
        字幕フレーム画像を生成（画面下部にオシャレなデザイン）

        Args:
            speaker: str - 話者名
            dialogue: str - セリフ
            frame_path: str - 保存先パス

        Returns:
            bool: 成功時True
        """
        try:
            # 背景画像を使用するか、単色背景を作成
            if self.background_image:
                img = self.background_image.copy()
            else:
                img = Image.new('RGB', (self.video_width, self.video_height), self.bg_color)

            # RGBA変換（透明度を使うため）
            img = img.convert('RGBA')
            overlay = Image.new('RGBA', (self.video_width, self.video_height), (0, 0, 0, 0))
            overlay_draw = ImageDraw.Draw(overlay)

            # フォントを読み込む
            if self.font_path:
                try:
                    speaker_font = ImageFont.truetype(self.font_path, 40)  # 話者名フォント
                    text_font = ImageFont.truetype(self.font_path, 44)     # 字幕フォント
                except Exception as e:
                    logger.warning(f"Failed to load font: {e}, using default")
                    speaker_font = ImageFont.load_default()
                    text_font = ImageFont.load_default()
            else:
                speaker_font = ImageFont.load_default()
                text_font = ImageFont.load_default()

            # 話者名の色を取得
            speaker_color = self.speaker_colors.get(speaker, self.text_color)

            # セリフを複数行に分割（1行あたりの文字数を調整）
            max_chars_per_line = 45
            lines = []
            current_line = ""

            for char in dialogue:
                current_line += char
                if len(current_line) >= max_chars_per_line:
                    lines.append(current_line)
                    current_line = ""

            if current_line:
                lines.append(current_line)

            # 字幕エリアの設定（画面下部）
            line_height = 56
            total_text_height = len(lines) * line_height
            speaker_height = 50
            padding_top = 25
            padding_bottom = 30
            padding_horizontal = 40

            # 字幕ボックスの高さを計算
            box_height = speaker_height + total_text_height + padding_top + padding_bottom

            # 字幕ボックスの位置（画面下部）
            box_y1 = self.video_height - box_height - 40
            box_y2 = self.video_height - 40

            # ボックスの横幅を画面幅の90%に設定
            box_width = int(self.video_width * 0.9)
            box_x1 = (self.video_width - box_width) // 2
            box_x2 = box_x1 + box_width

            # グラデーション効果のある背景を描画
            # 下部の方を濃く、上部を少し薄くするグラデーション
            gradient_steps = int(box_height)
            for i in range(gradient_steps):
                y = box_y1 + i
                # 透明度を調整（下に行くほど濃く）
                alpha = int(200 + (i / gradient_steps) * 40)  # 200-240
                alpha = min(alpha, 245)
                overlay_draw.line(
                    [(box_x1 + 15, y), (box_x2 - 15, y)],
                    fill=(0, 0, 0, alpha),
                    width=1
                )

            # 角丸の枠線を描画（オシャレな縁取り）
            self._draw_rounded_rectangle(
                overlay_draw,
                [box_x1, box_y1, box_x2, box_y2],
                radius=15,
                fill=(0, 0, 0, 220)
            )

            # 話者名の背景色は削除（ずれを防ぐため）
            # 話者名のサイズを測定
            speaker_bbox = overlay_draw.textbbox((0, 0), speaker, font=speaker_font)
            speaker_text_height = speaker_bbox[3] - speaker_bbox[1]

            # 背景を合成
            img = Image.alpha_composite(img, overlay)
            img = img.convert('RGB')
            draw = ImageDraw.Draw(img)

            # 話者名を描画（影付き）
            speaker_x = box_x1 + 30
            speaker_y = box_y1 + padding_top

            # 影
            shadow_offset = 2
            draw.text(
                (speaker_x + shadow_offset, speaker_y + shadow_offset),
                speaker,
                font=speaker_font,
                fill=(0, 0, 0)
            )
            # メインテキスト
            draw.text(
                (speaker_x, speaker_y),
                speaker,
                font=speaker_font,
                fill=(255, 255, 255)
            )

            # 字幕テキストを描画（影付き）
            text_start_y = speaker_y + speaker_text_height + 20

            for i, line in enumerate(lines):
                bbox = draw.textbbox((0, 0), line, font=text_font)
                text_width = bbox[2] - bbox[0]
                text_x = (self.video_width - text_width) // 2
                text_y = text_start_y + (i * line_height)

                # 影を描画（2重の影でより強調）
                shadow_offset = 3
                # 外側の影
                draw.text(
                    (text_x + shadow_offset, text_y + shadow_offset),
                    line,
                    font=text_font,
                    fill=(0, 0, 0)
                )
                # 内側の影（薄く）
                draw.text(
                    (text_x + 1, text_y + 1),
                    line,
                    font=text_font,
                    fill=(50, 50, 50)
                )
                # メインテキスト
                draw.text(
                    (text_x, text_y),
                    line,
                    font=text_font,
                    fill=(255, 255, 255)
                )

            # 画像を保存
            img.save(frame_path)
            logger.info(f"Created frame: {frame_path}")
            return True

        except Exception as e:
            logger.error(f"Error creating subtitle frame: {e}")
            return False

    def create_video_from_audio_files(self, audio_files, output_name=None):
        """
        音声ファイルリストから動画を生成

        Args:
            audio_files: list - 音声ファイル情報のリスト
                [{'speaker': str, 'dialogue': str, 'file_path': str}, ...]
            output_name: str - 出力ファイル名（拡張子なし）

        Returns:
            str: 生成された動画ファイルのパス、失敗時はNone
        """
        if not audio_files:
            logger.error("No audio files provided")
            return None

        logger.info(f"create_video_from_audio_files called with output_name: {output_name}")
        logger.info(f"Number of audio files: {len(audio_files)}")

        # 出力ファイル名を生成
        if output_name is None:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            output_name = f"video_{timestamp}"
            logger.info(f"Generated new output_name: {output_name}")
        else:
            logger.info(f"Using provided output_name: {output_name}")

        output_path = os.path.join(self.video_dir, f"{output_name}.mp4")
        logger.info(f"Full output_path: {output_path}")

        # 一時フレームディレクトリを作成
        temp_frame_dir = os.path.join(self.frame_dir, f"temp_{datetime.now().strftime('%Y%m%d_%H%M%S')}")
        if not os.path.exists(temp_frame_dir):
            os.makedirs(temp_frame_dir)
            logger.info(f"Created temporary frame directory: {temp_frame_dir}")

        try:
            # 各音声ファイルに対して字幕フレームを生成
            video_segments = []

            for i, audio_info in enumerate(audio_files):
                # デバッグ: audio_infoの構造を確認
                if i == 0:
                    logger.info(f"First audio_info keys: {list(audio_info.keys())}")
                    logger.info(f"First audio_info: {audio_info}")

                # 必須キーの検証
                try:
                    speaker = audio_info['speaker']
                    dialogue = audio_info['dialogue']
                    audio_path = audio_info['file_path']
                except KeyError as e:
                    logger.error(f"Missing key in audio_info at index {i}: {e}")
                    logger.error(f"Available keys: {list(audio_info.keys())}")
                    logger.error(f"audio_info content: {audio_info}")
                    # キーが不足している場合はスキップして続行
                    logger.warning(f"Skipping segment {i} due to missing keys")
                    continue

                # 音声ファイルが存在するか確認
                if not os.path.exists(audio_path):
                    logger.warning(f"Audio file not found: {audio_path}")
                    continue

                # 字幕フレームを生成
                frame_path = os.path.join(temp_frame_dir, f"frame_{i:03d}.png")
                if not self.create_subtitle_frame(speaker, dialogue, frame_path):
                    logger.warning(f"Failed to create frame for segment {i}")
                    continue

                # 音声の長さを取得
                duration = self.get_audio_duration(audio_path)
                if duration <= 0:
                    logger.warning(f"Invalid audio duration for {audio_path}")
                    continue

                # セグメント情報を保存
                video_segments.append({
                    'frame': frame_path,
                    'audio': audio_path,
                    'duration': duration
                })

            if not video_segments:
                logger.error("No valid video segments created")
                return None

            # FFmpegで動画を生成
            logger.info("Generating video with FFmpeg...")
            return self._generate_video_with_ffmpeg(video_segments, output_path)

        except Exception as e:
            logger.error(f"Error creating video: {e}")
            return None

    def _generate_video_with_ffmpeg(self, video_segments, output_path):
        """
        FFmpegを使用して動画を生成

        Args:
            video_segments: list - ビデオセグメント情報
            output_path: str - 出力パス

        Returns:
            str: 生成された動画ファイルのパス、失敗時はNone
        """
        logger.info(f"_generate_video_with_ffmpeg called with output_path: {output_path}")
        logger.info(f"Number of video segments: {len(video_segments)}")
        try:
            # 一時的な結合リストファイルを作成
            concat_file = os.path.join(self.frame_dir, f"concat_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt")
            temp_videos = []

            # 各セグメントを個別の動画に変換
            for i, segment in enumerate(video_segments):
                temp_video = os.path.join(self.frame_dir, f"temp_segment_{i:03d}.mp4")
                temp_videos.append(temp_video)

                # 音声の正確な長さを取得
                duration = segment['duration']

                # FFmpegコマンド: 静止画 + 音声 → 動画
                # -t オプションで動画の長さを音声に完全一致させる（-shortestの不正確さを回避）
                cmd = [
                    'ffmpeg',
                    '-loop', '1',  # 画像をループ
                    '-i', segment['frame'],  # 入力画像
                    '-i', segment['audio'],  # 入力音声
                    '-t', str(duration),  # 動画の長さを音声と完全に一致（重要）
                    '-c:v', 'libx264',  # ビデオコーデック
                    '-tune', 'stillimage',  # 静止画用の最適化
                    '-c:a', 'aac',  # オーディオコーデック
                    '-b:a', '192k',  # オーディオビットレート
                    '-pix_fmt', 'yuv420p',  # ピクセルフォーマット
                    '-y',  # 上書き
                    temp_video
                ]

                logger.info(f"Creating segment {i+1}/{len(video_segments)} (duration: {duration:.3f}s)")
                result = subprocess.run(cmd, capture_output=True, text=True)

                if result.returncode != 0:
                    logger.error(f"FFmpeg error: {result.stderr}")
                    return None

            # 結合用のリストファイルを作成
            with open(concat_file, 'w') as f:
                for temp_video in temp_videos:
                    f.write(f"file '{os.path.abspath(temp_video)}'\n")

            # すべてのセグメントを結合
            # 音声と字幕のズレを防ぐため、-c copyではなく再エンコードを使用
            concat_cmd = [
                'ffmpeg',
                '-f', 'concat',
                '-safe', '0',
                '-i', concat_file,
                '-c:v', 'libx264',  # 動画を再エンコード（タイムスタンプの精度を保証）
                '-preset', 'medium',  # エンコード速度と品質のバランス
                '-crf', '23',  # 品質設定（23は高品質）
                '-c:a', 'aac',  # 音声を再エンコード
                '-b:a', '192k',  # 音声ビットレート
                '-y',
                output_path
            ]

            logger.info("Concatenating video segments...")
            result = subprocess.run(concat_cmd, capture_output=True, text=True)

            if result.returncode != 0:
                logger.error(f"FFmpeg concat error: {result.stderr}")
                return None

            logger.info(f"Video created successfully: {output_path}")

            # 一時ファイルを削除（エラーが発生しても無視）
            try:
                for temp_video in temp_videos:
                    if os.path.exists(temp_video):
                        os.remove(temp_video)
                        logger.debug(f"Removed temp video: {temp_video}")

                if os.path.exists(concat_file):
                    os.remove(concat_file)
                    logger.debug(f"Removed concat file: {concat_file}")
            except Exception as cleanup_error:
                logger.warning(f"Failed to cleanup temp files: {cleanup_error}")
                # cleanup失敗は無視して処理を続行

            return output_path

        except Exception as e:
            import traceback
            logger.error(f"Error in FFmpeg processing: {e}")
            logger.error(f"Traceback: {traceback.format_exc()}")
            return None


if __name__ == "__main__":
    # テスト実行
    print("VideoGenerator test - checking dependencies...")

    # FFmpegの確認
    try:
        result = subprocess.run(['ffmpeg', '-version'], capture_output=True, text=True)
        print("✅ FFmpeg is installed")
    except FileNotFoundError:
        print("❌ FFmpeg is not installed. Please install it first.")
        print("   macOS: brew install ffmpeg")
