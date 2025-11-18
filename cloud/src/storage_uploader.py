"""
Cloud Storage Uploader
生成されたファイルをGoogle Cloud Storageにアップロード
"""

import os
from datetime import datetime
from google.cloud import storage
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class StorageUploader:
    """Cloud Storageへのファイルアップロードを管理"""

    def __init__(self, bucket_name='horror-radio-storage'):
        """
        Args:
            bucket_name: Cloud Storageバケット名
        """
        self.bucket_name = bucket_name
        self.client = storage.Client()
        self.bucket = self.client.bucket(bucket_name)

    def upload_file(self, local_path, storage_path=None):
        """
        ファイルをCloud Storageにアップロード

        Args:
            local_path: ローカルファイルパス
            storage_path: Storage上のパス（Noneの場合は自動生成）

        Returns:
            str: アップロードされたファイルのGCS URL
        """
        if not os.path.exists(local_path):
            logger.warning(f"⚠️  ファイルが見つかりません: {local_path}")
            return None

        # Storage上のパスを生成
        if storage_path is None:
            # local_pathから相対パスを抽出
            # 例: data/videos/file.mp4 → videos/file.mp4
            if local_path.startswith('data/'):
                storage_path = local_path.replace('data/', '')
            else:
                storage_path = os.path.basename(local_path)

        try:
            blob = self.bucket.blob(storage_path)
            blob.upload_from_filename(local_path)

            gcs_url = f"gs://{self.bucket_name}/{storage_path}"
            logger.info(f"✅ アップロード完了: {gcs_url}")

            return gcs_url

        except Exception as e:
            logger.error(f"❌ アップロード失敗: {local_path}")
            logger.error(f"   エラー: {str(e)}")
            return None

    def upload_directory(self, local_dir, storage_prefix=''):
        """
        ディレクトリ内のすべてのファイルをアップロード

        Args:
            local_dir: ローカルディレクトリパス
            storage_prefix: Storage上のプレフィックス

        Returns:
            list: アップロードされたファイルのGCS URLリスト
        """
        uploaded_files = []

        if not os.path.exists(local_dir):
            logger.warning(f"⚠️  ディレクトリが見つかりません: {local_dir}")
            return uploaded_files

        for root, dirs, files in os.walk(local_dir):
            for file in files:
                local_path = os.path.join(root, file)

                # 相対パスを計算
                rel_path = os.path.relpath(local_path, local_dir)
                storage_path = os.path.join(storage_prefix, rel_path)

                gcs_url = self.upload_file(local_path, storage_path)
                if gcs_url:
                    uploaded_files.append(gcs_url)

        return uploaded_files

    def upload_generated_files(self, timestamp):
        """
        生成されたすべてのファイルをアップロード

        Args:
            timestamp: タイムスタンプ（ファイル名に含まれる）

        Returns:
            dict: カテゴリごとのアップロード結果
        """
        results = {
            'scripts': [],
            'audio': [],
            'videos': [],
            'thumbnails': [],
            'metadata': []
        }

        logger.info("📤 Cloud Storageにファイルをアップロード中...")

        # 台本ファイル
        script_files = [
            f'data/scripts/horror_script_{timestamp}.txt',
            f'data/scripts/horror_script_{timestamp}_full.txt'
        ]
        for file_path in script_files:
            if os.path.exists(file_path):
                gcs_url = self.upload_file(file_path)
                if gcs_url:
                    results['scripts'].append(gcs_url)

        # 音声ファイル
        audio_file = f'data/audio_files/horror_script_{timestamp}.mp3'
        if os.path.exists(audio_file):
            gcs_url = self.upload_file(audio_file)
            if gcs_url:
                results['audio'].append(gcs_url)

        # 動画ファイル
        video_file = f'data/videos/horror_script_{timestamp}.mp4'
        if os.path.exists(video_file):
            gcs_url = self.upload_file(video_file)
            if gcs_url:
                results['videos'].append(gcs_url)

        # サムネイル
        thumbnail_file = f'data/thumbnails/thumbnail_{timestamp}.jpg'
        if os.path.exists(thumbnail_file):
            gcs_url = self.upload_file(thumbnail_file)
            if gcs_url:
                results['thumbnails'].append(gcs_url)

        # メタデータCSV
        if os.path.exists('data/youtube_content.csv'):
            gcs_url = self.upload_file(
                'data/youtube_content.csv',
                f'metadata/youtube_content_{timestamp}.csv'
            )
            if gcs_url:
                results['metadata'].append(gcs_url)

        # ホラー話原文
        if os.path.exists('data/horror_output.txt'):
            gcs_url = self.upload_file(
                'data/horror_output.txt',
                f'metadata/horror_output_{timestamp}.txt'
            )
            if gcs_url:
                results['metadata'].append(gcs_url)

        # 結果サマリー
        total_files = sum(len(files) for files in results.values())
        logger.info(f"✅ {total_files}個のファイルをアップロードしました")

        for category, files in results.items():
            if files:
                logger.info(f"  📁 {category}: {len(files)}個")

        return results
