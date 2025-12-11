import os
import re
from pathlib import Path
from dataclasses import dataclass
from typing import List, Optional

import logging

@dataclass
class FamilyMatch:
    family_name: str
    old_path: str
    new_path: str
    category: str
    file_size: str
    match_type: str  # 'Exact', 'Ambiguous', 'Duplicate Source'
    comments: str = ""

class FileScanner:
    def __init__(self, old_dirs: List[str], new_dirs: List[str]):
        self.old_dirs = [Path(d) for d in old_dirs]
        self.new_dirs = [Path(d) for d in new_dirs]
        self.new_files_map = {} # Map filename -> list of full paths
        self.logger = logging.getLogger("bim_metrics")

    def _is_backup_file(self, filename: str) -> bool:
        """Checks if the file is a Revit backup file (ends in .0001.rfa, etc)."""
        # Check if stem ends in .####
        stem = Path(filename).stem
        return bool(re.search(r'\.\d{4}$', stem))

    def _index_new_files(self):
        """Indexes all .rfa files in new directories for quick lookup."""
        self.logger.info("Indexing new location files...")
        for root_dir in self.new_dirs:
            if not root_dir.exists():
                self.logger.warning(f"Warning: New directory not found: {root_dir}")
                continue
                
            for path in root_dir.rglob('*.rfa'):
                filename = path.name
                
                # Skip backup files
                if self._is_backup_file(filename):
                    continue

                if filename not in self.new_files_map:
                    self.new_files_map[filename] = []
                self.new_files_map[filename].append(path)
        self.logger.info(f"Indexed {sum(len(v) for v in self.new_files_map.values())} files in new locations.")

    def scan_and_match(self) -> List[FamilyMatch]:
        """Scans old directories and matches against indexed new files."""
        if not self.new_files_map:
            self._index_new_files()

        matches = []
        self.logger.info("Scanning old location files...")
        
        for root_dir in self.old_dirs:
            if not root_dir.exists():
                self.logger.warning(f"Warning: Old directory not found: {root_dir}")
                continue

            for old_path in root_dir.rglob('*.rfa'):
                filename = old_path.name
                
                # Skip backup files
                if self._is_backup_file(filename):
                    continue

                file_size = f"{old_path.stat().st_size / 1024:.1f} KB"
                
                if filename in self.new_files_map:
                    new_paths = self.new_files_map[filename]
                    
                    # Case 1: One Old -> One New (Ideal)
                    if len(new_paths) == 1:
                        new_path = new_paths[0]
                        matches.append(FamilyMatch(
                            family_name=old_path.stem,
                            old_path=str(old_path),
                            new_path=str(new_path),
                            category=new_path.parent.name,
                            file_size=file_size,
                            match_type="Exact"
                        ))
                    
                    # Case 2: One Old -> Multiple New (Ambiguous)
                    else:
                        for i, new_path in enumerate(new_paths):
                            matches.append(FamilyMatch(
                                family_name=old_path.stem,
                                old_path=str(old_path),
                                new_path=str(new_path),
                                category=new_path.parent.name,
                                file_size=file_size,
                                match_type="Ambiguous",
                                comments=f"Ambiguous Match: Found {len(new_paths)} copies in new locations."
                            ))
        
        self.logger.info(f"Found {len(matches)} matches to process.")
        return matches
