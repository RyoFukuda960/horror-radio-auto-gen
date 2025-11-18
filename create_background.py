#!/usr/bin/env python3
"""
ホラーラジオ用の背景画像を生成するスクリプト
"""

from PIL import Image, ImageDraw, ImageFilter
import random

def create_horror_background(width=1280, height=720, output_path="assets/背景用.png"):
    """
    ホラーラジオ用のダークな背景画像を生成

    Args:
        width: 画像の幅
        height: 画像の高さ
        output_path: 保存先パス
    """
    # グラデーション背景を作成
    img = Image.new('RGB', (width, height), (0, 0, 0))
    draw = ImageDraw.Draw(img)

    # 暗いグラデーション（上から下へ）
    for y in range(height):
        # 深い青紫から黒へのグラデーション
        ratio = y / height
        r = int(20 * (1 - ratio))
        g = int(15 * (1 - ratio))
        b = int(35 * (1 - ratio))
        draw.line([(0, y), (width, y)], fill=(r, g, b))

    # 中央にビネット効果（周辺を暗くする）
    overlay = Image.new('RGBA', (width, height), (0, 0, 0, 0))
    draw_overlay = ImageDraw.Draw(overlay)

    # 楕円形のビネット
    center_x, center_y = width // 2, height // 2
    vignette_width = int(width * 0.9)
    vignette_height = int(height * 0.9)

    # 外側から内側へグラデーション
    for i in range(50):
        alpha = int(150 * (i / 50))
        scale = 1.0 + (i * 0.02)
        w = int(vignette_width * scale)
        h = int(vignette_height * scale)

        x1 = center_x - w // 2
        y1 = center_y - h // 2
        x2 = center_x + w // 2
        y2 = center_y + h // 2

        draw_overlay.ellipse([x1, y1, x2, y2], fill=(0, 0, 0, alpha))

    # ビネットを適用
    img = Image.alpha_composite(img.convert('RGBA'), overlay).convert('RGB')

    # 微細なノイズを追加（フィルムグレイン風）
    pixels = img.load()
    for y in range(0, height, 2):
        for x in range(0, width, 2):
            if random.random() > 0.7:
                r, g, b = pixels[x, y]
                noise = random.randint(-10, 10)
                pixels[x, y] = (
                    max(0, min(255, r + noise)),
                    max(0, min(255, g + noise)),
                    max(0, min(255, b + noise))
                )

    # 軽くぼかして滑らかにする
    img = img.filter(ImageFilter.GaussianBlur(radius=0.5))

    # ディレクトリを作成
    import os
    os.makedirs(os.path.dirname(output_path), exist_ok=True)

    # 保存
    img.save(output_path)
    print(f"✅ 背景画像を生成しました: {output_path}")
    print(f"   サイズ: {width}x{height}")

    return output_path

if __name__ == "__main__":
    create_horror_background()
    print("\n背景画像を確認:")
    print("   open assets/背景用.png")
