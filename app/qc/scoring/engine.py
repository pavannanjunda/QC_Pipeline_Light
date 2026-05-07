from typing import List
from app.db.schemas import VideoQCResult, QCReport
from app.config.config import settings

class ScoringEngine:
    def calculate_overall_score(self, video_results: List[VideoQCResult], metadata_valid: bool, sync_valid: bool) -> float:
        if not video_results:
            return 0.0
            
        scores = []
        for v in video_results:
            if not v.is_readable or not v.is_valid_format:
                scores.append(0.0)
                continue
                
            # Basic scoring logic (can be refined)
            video_score = 100.0
            
            # Penalize black frames
            video_score -= (v.black_frames_pct * 10)
            
            # Penalize blur (if below threshold)
            if v.blur_score < settings.QC_BLUR_THRESHOLD:
                video_score -= 20.0
                
            # Penalize bad exposure
            if v.exposure_score < settings.QC_EXPOSURE_THRESHOLD_LOW or v.exposure_score > settings.QC_EXPOSURE_THRESHOLD_HIGH:
                video_score -= 15.0
                
            scores.append(max(0.0, video_score))
            
        avg_video_score = sum(scores) / len(scores)
        
        # Penalize if metadata or sync failed
        final_score = avg_video_score
        if not metadata_valid:
            final_score *= 0.8
        if not sync_valid:
            final_score *= 0.9
            
        return round(final_score, 2)

scoring_engine = ScoringEngine()
