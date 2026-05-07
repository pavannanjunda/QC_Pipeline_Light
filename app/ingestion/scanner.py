from typing import Optional, List
from app.db.schemas import SessionRecord, PipelineState
from app.api.client import api_client
from app.config.config import settings
from app.utils.logger import pipeline_logger
from pathlib import Path

class NASScanner:
    def fetch_next_job(self) -> Optional[SessionRecord]:
        """Fetch the next job from the API and prepare a SessionRecord"""
        job = api_client.fetch_job()
        if not job:
            return None
            
        session_id = job.get("session_id")
        file_path = job.get("file_path")
        source = job.get("source", "NAS")
        
        # Determine the full local path for NAS sources
        if source == "NAS":
            # If the path is absolute, use it; otherwise prepend VIDEO_BASE_DIR
            if file_path.startswith("/mnt/storage/xp-capture-stagging/"):
                full_path = file_path.replace("/mnt/storage/xp-capture-stagging/", str(settings.STAGING_BASE_DIR) + "/")
            elif file_path.startswith("/mnt/nas/xp-capture/"):
                full_path = file_path.replace("/mnt/nas/xp-capture/", str(settings.VIDEO_BASE_DIR) + "/")
            else:
                # Fallback to direct mapping or prepending if it's relative
                if file_path.startswith("/"):
                    full_path = file_path
                else:
                    full_path = str(settings.VIDEO_BASE_DIR / file_path)
        else:
            # For S3, we use the file_path as is (it will be downloaded later)
            full_path = file_path
            
        pipeline_logger.info(f"Fetched job {session_id} from {source}: {full_path}")
        
        return SessionRecord(
            session_uuid=session_id,
            nas_zip_path=full_path,
            state=PipelineState.DISCOVERED,
            source=source # We'll add this to the schema
        )

nas_scanner = NASScanner()
