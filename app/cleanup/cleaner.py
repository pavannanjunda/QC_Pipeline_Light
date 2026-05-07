import shutil
from pathlib import Path
from app.utils.logger import pipeline_logger

class Cleaner:
    @staticmethod
    def cleanup_directory(path: Path):
        if path.exists() and path.is_dir():
            pipeline_logger.info(f"Deleting directory: {path}")
            shutil.rmtree(path)
        elif path.exists() and path.is_file():
            pipeline_logger.info(f"Deleting file: {path}")
            path.unlink()

cleaner = Cleaner()
