"""
Configuration file for Fire Detection API
"""
import os
from datetime import timedelta

# Server Configuration
HOST = '0.0.0.0'
PORT = 5001  # Changed from 5000 (macOS AirPlay conflict)
DEBUG = True

# Base Directory
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# Database Configuration
SQLALCHEMY_DATABASE_URI = os.getenv(
    'DATABASE_URL',
    'postgresql://localhost/bool_fire_detection'  # 로컬 개발용
)
SQLALCHEMY_TRACK_MODIFICATIONS = False
SQLALCHEMY_ECHO = DEBUG  # SQL 쿼리 로깅 (개발 중에만)

# JWT Configuration
JWT_SECRET_KEY = os.getenv('JWT_SECRET_KEY', 'your-secret-key-change-in-production')
JWT_ACCESS_TOKEN_EXPIRES = timedelta(days=7)  # 7일간 유효
JWT_REFRESH_TOKEN_EXPIRES = timedelta(days=30)  # 30일간 유효

# Model Paths
YOLO_MODEL_PATH = os.path.join(BASE_DIR, "models", "best_2.pt")
CLIP_MODEL_NAME = "openai/clip-vit-base-patch32"

# Detection Parameters
CONF_FIRE = 0.50        # Fire detection confidence threshold (0-1)
CONF_SMOKE = 0.45       # Smoke detection confidence threshold (0-1)
MIN_BOX_AREA_RATIO = 0.005  # Minimum box area ratio to image size

# ROI Extraction Parameters
ROI_SCALE = 1.6         # ROI expansion scale factor
ROI_DOWN_EXTRA = 0.6    # Downward extension ratio (for ground context)

# CLIP Classification Texts
CLIP_TEXTS = [
    "wildfire burning in forest with trees and vegetation",
    "fire in urban area with buildings roads and vehicles",
    "smoke from factory or industrial area"
]

# Image Processing
MAX_IMAGE_SIZE = 1920   # Maximum image dimension (width or height)
JPEG_QUALITY = 90       # JPEG compression quality for output

# Image Storage
UPLOAD_FOLDER = os.path.join(BASE_DIR, "uploads")
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg'}

# API Settings
ENABLE_CORS = True      # Enable CORS for React Native
MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # Max upload size: 16MB

# Rank Points System (위험도 기반)
# 위험도가 높을수록 더 많은 점수
RANK_POINTS_BASE = 10  # 기본 점수
RANK_POINTS_MULTIPLIER = {
    'low': 1.0,      # 위험도 < 50%
    'medium': 1.5,   # 위험도 50-70%
    'high': 2.0,     # 위험도 70-85%
    'critical': 3.0  # 위험도 > 85%
}

# Weather API (Optional)
WEATHER_API_KEY = os.getenv('WEATHER_API_KEY', '')

# Pagination
DEFAULT_PAGE_SIZE = 20
MAX_PAGE_SIZE = 100
