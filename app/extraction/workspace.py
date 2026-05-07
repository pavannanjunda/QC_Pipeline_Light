import shutil
from pathlib import Path
from app.config.config import settings
from app.utils.logger import pipeline_logger
from app.db.schemas import SessionRecord, PipelineState

class WorkspaceManager:
    def __init__(self, base_temp_path: Path):
        self.base_temp_path = base_temp_path

    def create_session_workspace(self, session_uuid: str) -> Path:
        workspace = self.base_temp_path / session_uuid
        dirs = ["zip", "extracted", "qc", "previews", "logs", "metadata"]
        
        for d in dirs:
            (workspace / d).mkdir(parents=True, exist_ok=True)
            
        pipeline_logger.info(f"Created workspace for session {session_uuid} at {workspace}")
        return workspace

    def download_from_s3(self, s3_path: str, local_dest: Path):
        """Helper to download file from S3"""
        pipeline_logger.info(f"Downloading from S3: {s3_path} to {local_dest}")
        # Placeholder for S3 download logic (e.g. using boto3)
        # For now, we'll assume the path might be a URL or a bucket key
        import requests
        try:
            response = requests.get(s3_path, stream=True, timeout=300)
            response.raise_for_status()
            with open(local_dest, 'wb') as f:
                for chunk in response.iter_content(chunk_size=8192):
                    f.write(chunk)
        except Exception as e:
            pipeline_logger.error(f"S3 download failed: {str(e)}")
            raise

    def copy_zip_locally(self, session: SessionRecord, workspace: Path) -> Path:
        local_zip = workspace / "zip" / Path(session.nas_zip_path).name
        
        if session.source == "S3":
            self.download_from_s3(session.nas_zip_path, local_zip)
        else:
            pipeline_logger.info(f"Copying NAS file {session.nas_zip_path} to {local_zip}")
            import subprocess
            result = subprocess.run(['cp', session.nas_zip_path, str(local_zip)], capture_output=True, text=True)
            if result.returncode != 0:
                raise Exception(f"Copy failed: {result.stderr}")
            
        return local_zip

    def cleanup_workspace(self, session_uuid: str):
        workspace = self.base_temp_path / session_uuid
        if workspace.exists():
            pipeline_logger.info(f"Cleaning up workspace {workspace}")
            shutil.rmtree(workspace)

workspace_manager = WorkspaceManager(settings.TEMP_PROCESSING_PATH)
