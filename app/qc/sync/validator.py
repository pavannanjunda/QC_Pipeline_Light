from typing import List
from app.db.schemas import VideoQCResult
from app.utils.logger import pipeline_logger

class SyncValidator:
    def validate(self, video_results: List[VideoQCResult]) -> (bool, List[str]):
        pipeline_logger.info("Running inter-camera sync validation")
        errors = []
        
        if len(video_results) < 2:
            return True, [] # Nothing to sync if single camera
            
        durations = [r.duration_sec for r in video_results if r.duration_sec]
        if not durations:
            return False, ["Could not determine durations for sync check"]
            
        max_diff = max(durations) - min(durations)
        
        # 1. Duration check (threshold: 1 second)
        if max_diff > 1.0:
            errors.append(f"Camera stream duration mismatch: {max_diff:.2f}s difference")
            
        # 2. FPS check
        fps_values = set(r.fps for r in video_results if r.fps)
        if len(fps_values) > 1:
            errors.append(f"Camera stream FPS mismatch: {fps_values}")
            
        if not errors:
            return True, []
        else:
            return False, errors

sync_validator = SyncValidator()
