import cv2
import ffmpeg
import numpy as np
from pathlib import Path
from typing import Optional
from app.db.schemas import VideoQCResult
from app.config.config import settings
from app.utils.logger import pipeline_logger

class VideoValidator:
    def validate(self, video_path: Path) -> VideoQCResult:
        pipeline_logger.info(f"Running QC on {video_path}")
        result = VideoQCResult(file_path=str(video_path))
        
        try:
            # 1. FFprobe Metadata
            probe = ffmpeg.probe(str(video_path))
            video_stream = next((stream for stream in probe['streams'] if stream['codec_type'] == 'video'), None)
            
            if video_stream:
                result.resolution = f"{video_stream['width']}x{video_stream['height']}"
                result.codec = video_stream['codec_name']
                result.fps = eval(video_stream['r_frame_rate'])
                result.duration_sec = float(probe['format']['duration'])
                result.is_valid_format = True
                result.is_readable = True
            
            # 2. OpenCV Analysis
            cap = cv2.VideoCapture(str(video_path))
            if not cap.isOpened():
                result.is_readable = False
                result.errors.append("OpenCV could not open video")
                return result

            frame_count = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
            black_frames = 0
            blur_scores = []
            exposure_scores = []
            
            # Sample frames (every 30th frame or max 100 frames)
            sample_rate = max(1, frame_count // 100)
            
            current_frame = 0
            while True:
                ret, frame = cap.read()
                if not ret:
                    break
                
                if current_frame % sample_rate == 0:
                    # Black frame detection
                    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
                    if np.mean(gray) < settings.QC_BLACK_FRAME_THRESHOLD * 255:
                        black_frames += 1
                    
                    # Blur detection (Laplacian variance)
                    blur_score = cv2.Laplacian(gray, cv2.CV_64F).var()
                    blur_scores.append(blur_score)
                    
                    # Exposure detection
                    exposure_scores.append(np.mean(gray))
                
                current_frame += 1
                if current_frame > frame_count: # Safety
                    break

            cap.release()
            
            total_sampled = len(blur_scores)
            if total_sampled > 0:
                result.black_frames_pct = (black_frames / total_sampled) * 100
                result.blur_score = np.mean(blur_scores)
                result.exposure_score = np.mean(exposure_scores)
                
        except Exception as e:
            pipeline_logger.error(f"QC failed for {video_path}: {str(e)}")
            result.errors.append(str(e))
            
        return result

video_validator = VideoValidator()
