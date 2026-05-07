import zipfile
from pathlib import Path
from typing import List, Dict
from app.utils.logger import pipeline_logger

class ZipExtractor:
    def extract(self, zip_path: Path, extract_to: Path) -> Dict[str, List[Path]]:
        pipeline_logger.info(f"Extracting {zip_path} to {extract_to}")
        
        extracted_files = {
            "videos": [],
            "metadata": [],
            "other": []
        }
        
        try:
            with zipfile.ZipFile(zip_path, 'r') as zip_ref:
                # Check integrity
                bad_file = zip_ref.testzip()
                if bad_file:
                    raise Exception(f"Corrupted ZIP: {bad_file}")
                
                zip_ref.extractall(extract_to)
                
                for root, _, files in os.walk(extract_to):
                    for file in files:
                        file_path = Path(root) / file
                        if file.lower().endswith((".mov", ".mp4")):
                            extracted_files["videos"].append(file_path)
                        elif file.lower().endswith(".json"):
                            extracted_files["metadata"].append(file_path)
                        else:
                            extracted_files["other"].append(file_path)
                            
        except Exception as e:
            pipeline_logger.error(f"Extraction failed for {zip_path}: {str(e)}")
            raise
            
        return extracted_files

import os # Missing import in snippet, adding here
zip_extractor = ZipExtractor()
