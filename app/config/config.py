from pydantic_settings import BaseSettings
from pathlib import Path
from typing import Optional

class Settings(BaseSettings):
    # API Settings
    BACKEND_BASE_URL: str
    INTERNAL_SECRET: str
    
    # Paths
    TEMP_PROCESSING_PATH: Path
    VIDEO_BASE_DIR: Path
    STAGING_BASE_DIR: Path
    REPORTS_PATH: Path
    LOGS_PATH: Path
    
    # Timing
    SCAN_INTERVAL_SECONDS: int = 30
    TIMEOUT_PER_SESSION_SECONDS: int = 3600
    
    # Workers
    MAX_PARALLEL_WORKERS: int = 4
    
    # QC Thresholds
    QC_BLUR_THRESHOLD: float = 100.0
    QC_EXPOSURE_THRESHOLD_LOW: int = 50
    QC_EXPOSURE_THRESHOLD_HIGH: int = 200
    QC_BLACK_FRAME_THRESHOLD: float = 0.01

    class Config:
        env_file = ".env"

settings = Settings()
