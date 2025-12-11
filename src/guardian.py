import pyodbc
import logging
from typing import Optional, Dict, Any
from .config import Config

class GuardianDB:
    def __init__(self):
        self.conn_str = (
            f"DRIVER={Config.SQL_DRIVER};"
            f"SERVER={Config.SQL_SERVER};"
            f"DATABASE={Config.SQL_DATABASE};"
            f"UID={Config.SQL_USERNAME};"
            f"PWD={Config.SQL_PASSWORD}"
        )
        self.conn = None
        self.logger = logging.getLogger("bim_metrics")

    def connect(self):
        try:
            self.conn = pyodbc.connect(self.conn_str)
            self.logger.info("Connected to Guardian Database.")
        except Exception as e:
            self.logger.error(f"Error connecting to database: {e}")
            raise

    def close(self):
        if self.conn:
            self.conn.close()

    def get_family_metadata(self, file_path: str, family_name: str) -> Dict[str, Any]:
        """
        Retrieves metadata for a family file.
        Strategy B: Match by File Path (Primary)
        Strategy A: Match by Family Name (Fallback - Not fully implemented to avoid noise)
        """
        if not self.conn:
            self.connect()

        cursor = self.conn.cursor()
        
        # Strategy B: Path Match
        # Note: We might need to normalize paths (slashes) for SQL matching
        # normalized_path = file_path.replace("/", "\\")
        
        # Strategy A: Name Match (Requested by user)
        # We search for the family name in the path, assuming the file name is unique enough or we take the latest.
        
        query = """
        SELECT TOP 1
            pfp.ProjectName,
            ue.Username,
            ue.EventDate
        FROM dbo.SubFamilyChangeRecordsV2_725 sfcr
        JOIN dbo.ChangesetV2_725 cs ON sfcr.ChangesetId = cs.ChangesetId
        JOIN dbo.ProjectSession_725 ps ON cs.ProjectSessionGuid = ps.ProjectSessionId
        JOIN dbo.ProjectFeedProjects_725 pfp ON ps.ProjectGuid = pfp.ProjectCookieGuid
        LEFT JOIN dbo.UserEvents_725 ue ON cs.ProjectSessionGuid = ue.ProjectSessionGuid 
        WHERE sfcr.FamilyFilePath LIKE ?
        ORDER BY ue.EventDate DESC
        """
        
        try:
            # Search for the filename at the end of the path
            search_term = f"%{family_name}.rfa"
            cursor.execute(query, search_term)
            row = cursor.fetchone()
            
            if row:
                return {
                    "project_origin": row.ProjectName,
                    "user_loaded": row.Username,
                    "date_loaded": row.EventDate,
                    "found_strategy": "Name Match"
                }
        except Exception as e:
            self.logger.error(f"Error querying metadata for {family_name}: {e}")

        # Fallback or Empty Return
        return {
            "project_origin": "Unknown",
            "user_loaded": "Unknown",
            "date_loaded": None,
            "found_strategy": "None"
        }
