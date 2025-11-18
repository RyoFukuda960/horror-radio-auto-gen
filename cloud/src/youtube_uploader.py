#!/usr/bin/env python3
"""
YouTube Upload Module
Automatically uploads videos to YouTube using YouTube Data API v3
"""

import os
import pickle
import logging
from pathlib import Path

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload
from googleapiclient.errors import HttpError

# Logger setup
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# YouTube API scopes
SCOPES = ['https://www.googleapis.com/auth/youtube.force-ssl']


class YouTubeUploader:
    """YouTube video uploader class"""

    def __init__(self, client_secrets_file='client_secrets.json', credentials_file='token.pickle'):
        """
        Initialize YouTube Uploader

        Args:
            client_secrets_file: Path to client_secrets.json from Google Cloud Console
            credentials_file: Path to save/load credentials
        """
        self.client_secrets_file = client_secrets_file
        self.credentials_file = credentials_file
        self.youtube = None

        # Check if client_secrets.json exists
        if not os.path.exists(self.client_secrets_file):
            raise FileNotFoundError(
                f"\n❌ {self.client_secrets_file} not found!\n\n"
                f"To use YouTube upload, you need to:\n"
                f"1. Go to https://console.cloud.google.com/\n"
                f"2. Enable YouTube Data API v3\n"
                f"3. Create OAuth 2.0 Client ID (Desktop app)\n"
                f"4. Download JSON and save as {self.client_secrets_file}\n"
            )

    def authenticate(self):
        """
        Authenticate with YouTube API using OAuth 2.0

        Returns:
            bool: True if authentication successful
        """
        creds = None

        # Load existing credentials if available
        if os.path.exists(self.credentials_file):
            with open(self.credentials_file, 'rb') as token:
                creds = pickle.load(token)

        # If no valid credentials, get new ones
        if not creds or not creds.valid:
            if creds and creds.expired and creds.refresh_token:
                logger.info("Refreshing access token...")
                creds.refresh(Request())
            else:
                logger.info("Starting OAuth flow...")
                flow = InstalledAppFlow.from_client_secrets_file(
                    self.client_secrets_file, SCOPES
                )
                creds = flow.run_local_server(port=0)

            # Save credentials for next time
            with open(self.credentials_file, 'wb') as token:
                pickle.dump(creds, token)
            logger.info("✅ Credentials saved")

        # Build YouTube service
        try:
            self.youtube = build('youtube', 'v3', credentials=creds)
            logger.info("✅ YouTube API authenticated")
            return True
        except Exception as e:
            logger.error(f"❌ Authentication failed: {e}")
            return False

    def upload_video(self, video_path, title, description, tags=None, category_id='24',
                     privacy_status='public', thumbnail_path=None):
        """
        Upload video to YouTube

        Args:
            video_path: Path to video file
            title: Video title
            description: Video description
            tags: List of tags
            category_id: YouTube category ID (24 = Entertainment)
            privacy_status: 'public', 'private', or 'unlisted'
            thumbnail_path: Optional path to thumbnail image

        Returns:
            str: Video ID if successful, None otherwise
        """
        if not self.youtube:
            logger.error("❌ Not authenticated. Call authenticate() first.")
            return None

        if not os.path.exists(video_path):
            logger.error(f"❌ Video file not found: {video_path}")
            return None

        # Prepare video metadata
        body = {
            'snippet': {
                'title': title,
                'description': description,
                'tags': tags or [],
                'categoryId': category_id
            },
            'status': {
                'privacyStatus': privacy_status,
                'selfDeclaredMadeForKids': False
            }
        }

        # Create media upload
        media = MediaFileUpload(
            video_path,
            chunksize=-1,
            resumable=True,
            mimetype='video/*'
        )

        try:
            logger.info(f"📤 Uploading video: {title}")
            logger.info(f"   File: {video_path}")
            logger.info(f"   Size: {os.path.getsize(video_path) / (1024*1024):.2f} MB")

            # Execute upload
            request = self.youtube.videos().insert(
                part='snippet,status',
                body=body,
                media_body=media
            )

            response = None
            while response is None:
                status, response = request.next_chunk()
                if status:
                    logger.info(f"   Uploaded {int(status.progress() * 100)}%")

            video_id = response['id']
            video_url = f"https://www.youtube.com/watch?v={video_id}"

            logger.info(f"✅ Video uploaded successfully!")
            logger.info(f"   Video ID: {video_id}")
            logger.info(f"   URL: {video_url}")

            # Upload thumbnail if provided
            if thumbnail_path and os.path.exists(thumbnail_path):
                self._upload_thumbnail(video_id, thumbnail_path)

            return video_id

        except HttpError as e:
            logger.error(f"❌ Upload failed: {e}")
            return None
        except Exception as e:
            logger.error(f"❌ Unexpected error: {e}")
            return None

    def _upload_thumbnail(self, video_id, thumbnail_path):
        """
        Upload custom thumbnail for video

        Args:
            video_id: YouTube video ID
            thumbnail_path: Path to thumbnail image
        """
        try:
            logger.info(f"📸 Uploading thumbnail...")
            self.youtube.thumbnails().set(
                videoId=video_id,
                media_body=MediaFileUpload(thumbnail_path)
            ).execute()
            logger.info(f"✅ Thumbnail uploaded")
        except HttpError as e:
            logger.error(f"❌ Thumbnail upload failed: {e}")

    def get_channel_info(self):
        """
        Get authenticated channel information

        Returns:
            dict: Channel information
        """
        if not self.youtube:
            logger.error("❌ Not authenticated")
            return None

        try:
            request = self.youtube.channels().list(
                part='snippet,contentDetails,statistics',
                mine=True
            )
            response = request.execute()

            if 'items' in response and len(response['items']) > 0:
                channel = response['items'][0]
                return {
                    'id': channel['id'],
                    'title': channel['snippet']['title'],
                    'subscribers': channel['statistics'].get('subscriberCount', 'Hidden'),
                    'video_count': channel['statistics']['videoCount']
                }
            else:
                logger.error("❌ No channel found for this account")
                return None

        except HttpError as e:
            logger.error(f"❌ Failed to get channel info: {e}")
            return None


if __name__ == "__main__":
    # Test script
    print("=" * 60)
    print("YouTube Uploader Test")
    print("=" * 60)

    try:
        uploader = YouTubeUploader()

        # Authenticate
        if uploader.authenticate():
            # Get channel info
            channel_info = uploader.get_channel_info()
            if channel_info:
                print("\n✅ Connected to YouTube channel:")
                print(f"   Channel: {channel_info['title']}")
                print(f"   Channel ID: {channel_info['id']}")
                print(f"   Subscribers: {channel_info['subscribers']}")
                print(f"   Videos: {channel_info['video_count']}")
                print("\n✅ YouTube uploader is ready!")
            else:
                print("\n⚠️  No YouTube channel found.")
                print("   Please create a YouTube channel first.")
        else:
            print("\n❌ Authentication failed")

    except FileNotFoundError as e:
        print(str(e))
