from pydantic import BaseModel, Field
from datetime import datetime
from typing import List, Dict, Any, Optional
from enum import Enum

class PipelineState(str, Enum):
    DISCOVERED = "DISCOVERED"
    ZIP_COPIED = "ZIP_COPIED"
    EXTRACTING = "EXTRACTING"
    QC_RUNNING = "QC_RUNNING"
    QC_PASSED = "QC_PASSED"
    QC_FAILED = "QC_FAILED"
    REPORT_GENERATED = "REPORT_GENERATED"
    CLEANUP_COMPLETED = "CLEANUP_COMPLETED"
    ERROR = "ERROR"

class FileInfo(BaseModel):
    rel_path: str
    size_bytes: int
    content_type: str  # video, metadata, sensor, unknown

class VideoQCResult(BaseModel):
    file_path: str
    resolution: Optional[str] = None
    fps: Optional[float] = None
    duration_sec: Optional[float] = None
    codec: Optional[str] = None
    black_frames_pct: float = 0.0
    blur_score: float = 0.0
    exposure_score: float = 0.0
    is_readable: bool = False
    is_valid_format: bool = False
    errors: List[str] = []

class SessionMetadata(BaseModel):
    session_uuid: str
    operator_id: Optional[str] = None
    timestamp: Optional[datetime] = None
    task_id: Optional[str] = None
    environment_id: Optional[str] = None

class QCReport(BaseModel):
    session_uuid: str
    state: PipelineState
    nas_zip_path: str
    started_at: datetime
    completed_at: Optional[datetime] = None
    video_results: List[VideoQCResult] = []
    metadata_valid: bool = False
    metadata_errors: List[str] = []
    sync_valid: bool = False
    overall_score: float = 0.0
    failure_reasons: List[str] = []
    processing_logs: List[Dict[str, Any]] = []

class SessionRecord(BaseModel):
    session_uuid: str
    nas_zip_path: str
    source: str = "NAS"
    state: PipelineState
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    error_message: Optional[str] = None
