import asyncio
import time
from datetime import datetime
from app.config.config import settings
from app.ingestion.scanner import nas_scanner
from app.extraction.workspace import workspace_manager
from app.extraction.extractor import zip_extractor
from app.workers.manager import worker_manager
from app.qc.metadata.validator import metadata_validator
from app.qc.sync.validator import sync_validator
from app.qc.scoring.engine import scoring_engine
from app.db.schemas import PipelineState, QCReport
from app.api.client import api_client
from app.utils.logger import pipeline_logger

async def process_session(session):
    try:
        pipeline_logger.info(f"Starting processing for session {session.session_uuid}")
        
        # 1. Create Workspace
        workspace = workspace_manager.create_session_workspace(session.session_uuid)
        
        # 2. Local Copy (NAS or S3)
        local_zip = workspace_manager.copy_zip_locally(session, workspace)
        
        # 3. Extract
        files = zip_extractor.extract(local_zip, workspace / "extracted")
        
        # 4. Run QC
        # Video QC (Parallel)
        video_results = worker_manager.run_parallel_qc(files["videos"])
        
        # Metadata QC
        metadata_path = workspace / "extracted" / session.session_uuid / "metadata.json"
        metadata_valid, metadata_errors = metadata_validator.validate(metadata_path)
        
        # Sync QC
        sync_valid = sync_validator.validate(video_results)
        
        # 5. Generate Report & Score
        report = QCReport(
            session_uuid=session.session_uuid,
            state=PipelineState.QC_RUNNING,
            nas_zip_path=session.nas_zip_path,
            started_at=datetime.now()
        )
        report.video_results = video_results
        report.metadata_valid = metadata_valid
        report.metadata_errors = metadata_errors
        report.sync_valid = sync_valid
        
        report.overall_score = scoring_engine.calculate_overall_score(video_results, metadata_valid, sync_valid)
        report.state = PipelineState.QC_PASSED if report.overall_score > 70 else PipelineState.QC_FAILED
        report.completed_at = datetime.now()
        
        # Calculate technical metrics for API
        total_duration = sum(v.duration_sec for v in video_results if v.duration_sec)
        avg_fps = sum(v.fps for v in video_results if v.fps) / len([v for v in video_results if v.fps]) if any(v.fps for v in video_results) else 0
        
        # Sync back to production API
        qa_results = {
            "qa_status": "Pass" if report.state == PipelineState.QC_PASSED else "Fail",
            "qc_score": report.overall_score / 100.0, # Normalizing to 0-1 as per API example
            "video_duration": total_duration,
            "fps": avg_fps,
            "fail_reasons": report.failure_reasons if not metadata_valid else report.failure_reasons + metadata_errors
        }
        
        api_client.update_status(session.session_uuid, qa_results)
        
        # 6. Cleanup
        workspace_manager.cleanup_workspace(session.session_uuid)
        pipeline_logger.info(f"Finished processing session {session.session_uuid}. Score: {report.overall_score}")

    except Exception as e:
        pipeline_logger.error(f"Error processing session {session.session_uuid}: {str(e)}")
        # Update API with failure
        api_client.update_status(session.session_uuid, {
            "qa_status": "Fail",
            "qc_score": 0,
            "fail_reasons": [str(e)]
        })
        # Attempt cleanup anyway
        workspace_manager.cleanup_workspace(session.session_uuid)

async def main():
    pipeline_logger.info("Robotics QC Pipeline (API Edition) Started")
    
    while True:
        try:
            # Fetch a single job from the API
            session = nas_scanner.fetch_next_job()
            
            if session:
                await process_session(session)
            else:
                pipeline_logger.info(f"No new jobs found. Sleeping for {settings.SCAN_INTERVAL_SECONDS}s...")
                await asyncio.sleep(settings.SCAN_INTERVAL_SECONDS)
                
        except Exception as e:
            pipeline_logger.error(f"Error in main loop: {str(e)}")
            await asyncio.sleep(settings.SCAN_INTERVAL_SECONDS)

if __name__ == "__main__":
    asyncio.run(main())
