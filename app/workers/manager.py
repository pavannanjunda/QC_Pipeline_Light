import multiprocessing
from concurrent.futures import ProcessPoolExecutor
from typing import List
from pathlib import Path
from app.db.schemas import VideoQCResult
from app.qc.video.validator import video_validator
from app.utils.logger import pipeline_logger

def run_video_qc_task(video_path: str) -> VideoQCResult:
    """Wrapper for multiprocessing"""
    return video_validator.validate(Path(video_path))

class WorkerManager:
    def __init__(self, max_workers: int = 4):
        self.max_workers = max_workers

    def run_parallel_qc(self, video_paths: List[Path]) -> List[VideoQCResult]:
        pipeline_logger.info(f"Spawning {len(video_paths)} QC tasks across {self.max_workers} workers")
        
        results = []
        # Use str for video paths to ensure picklability
        paths_str = [str(p) for p in video_paths]
        
        with ProcessPoolExecutor(max_workers=self.max_workers) as executor:
            results = list(executor.map(run_video_qc_task, paths_str))
            
        return results

worker_manager = WorkerManager()
