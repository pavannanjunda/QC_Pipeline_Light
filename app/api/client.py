import requests
from typing import Optional, Dict, Any
from app.config.config import settings
from app.utils.logger import pipeline_logger

class APIClient:
    def __init__(self):
        self.base_url = settings.BACKEND_BASE_URL
        self.headers = {
            "x-internal-secret": settings.INTERNAL_SECRET,
            "Content-Type": "application/json"
        }

    def fetch_job(self) -> Optional[Dict[str, Any]]:
        """Fetch a single pending QA job from the backend"""
        try:
            url = f"{self.base_url}/pipeline/qa-pending"
            response = requests.get(url, headers=self.headers, timeout=30)
            
            if response.status_code == 200:
                data = response.json()
                return data.get("session")
            elif response.status_code == 404:
                return None
            else:
                pipeline_logger.error(f"Failed to fetch job: {response.status_code} - {response.text}")
                return None
                
        except Exception as e:
            pipeline_logger.error(f"Error fetching job: {str(e)}")
            return None

    def update_status(self, session_id: str, results: Dict[str, Any]):
        """Send QA results back to the backend"""
        try:
            url = f"{self.base_url}/pipeline/status"
            
            # Construct the mandatory body format
            payload = {
                "session_id": session_id,
                "qa_status": results.get("qa_status"),
                "qc_score": results.get("qc_score"),
                "video_duration": int(results.get("video_duration", 0)),
                "fps": int(results.get("fps", 0)),
                "qc_detail": {
                    "final_score": results.get("qc_score"),
                    "status": "FAIL" if results.get("qa_status") == "Fail" else "PASS",
                    "fail_reasons": results.get("fail_reasons", [])
                }
            }
            
            response = requests.put(url, headers=self.headers, json=payload, timeout=30)
            
            if response.status_code in [200, 204]:
                pipeline_logger.info(f"Successfully updated status for session {session_id}")
            else:
                pipeline_logger.error(f"Failed to update status for {session_id}: {response.status_code} - {response.text}")
                
        except Exception as e:
            pipeline_logger.error(f"Error updating status for {session_id}: {str(e)}")

api_client = APIClient()
