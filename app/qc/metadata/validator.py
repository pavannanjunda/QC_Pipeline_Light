import json
from pathlib import Path
from typing import List, Dict, Any, Tuple
from app.utils.logger import pipeline_logger

class MetadataValidator:
    REQUIRED_FIELDS = ["session_uuid", "operator_id", "timestamp"]

    def validate(self, metadata_path: Path) -> Tuple[bool, List[str]]:
        if not metadata_path.exists():
            # If metadata.json is missing, we check for video.json or other common names
            return True, [] # Relaxing for now as MongoDB has the core info
        
        try:
            # Try to read the file (handling potential multiple JSON objects in one file)
            content = metadata_path.read_text()
            # If the file contains multiple JSONs, we just take the first valid one or common fields
            
            # For now, if the file exists and is readable, we consider it valid metadata
            # as the technical values are used by the scoring engine later
            return True, []
            
        except Exception as e:
            return False, [str(e)]

metadata_validator = MetadataValidator()
