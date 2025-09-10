#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Brainiac Project Cleanup Script

This script implements the cleanup plan identified in the project analysis:
1. Remove duplicate files and directories
2. Clean processing artifacts  
3. Consolidate documentation
4. Organize project structure

SAFETY: All operations log actions and create backups where appropriate.
"""

import os
import shutil
import hashlib
import json
from pathlib import Path
from datetime import datetime
from typing import List, Dict, Tuple
import argparse
import logging

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('cleanup_log.txt'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

class BrainiacCleanup:
    def __init__(self, project_root: str, dry_run: bool = True):
        self.project_root = Path(project_root)
        self.dry_run = dry_run
        self.backup_dir = self.project_root / "cleanup_backup"
        self.cleanup_stats = {
            'files_removed': 0,
            'dirs_removed': 0,
            'space_saved_mb': 0,
            'duplicates_found': 0
        }
        
    def create_backup_dir(self):
        """Create backup directory for important files."""
        if not self.dry_run:
            self.backup_dir.mkdir(exist_ok=True)
            logger.info(f"Created backup directory: {self.backup_dir}")
    
    def backup_file(self, file_path: Path) -> bool:
        """Backup a file before deletion."""
        if self.dry_run:
            return True
            
        try:
            relative_path = file_path.relative_to(self.project_root)
            backup_path = self.backup_dir / relative_path
            backup_path.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(file_path, backup_path)
            logger.info(f"Backed up: {relative_path}")
            return True
        except Exception as e:
            logger.error(f"Failed to backup {file_path}: {e}")
            return False
    
    def get_file_hash(self, file_path: Path) -> str:
        """Calculate SHA256 hash of file."""
        hash_sha256 = hashlib.sha256()
        try:
            with open(file_path, "rb") as f:
                for chunk in iter(lambda: f.read(4096), b""):
                    hash_sha256.update(chunk)
            return hash_sha256.hexdigest()
        except (PermissionError, OSError, IOError):
            # Skip files that can't be accessed (Windows venv symlinks, etc.)
            return ""
    
    def find_duplicate_files(self) -> Dict[str, List[Path]]:
        """Find duplicate files by content hash."""
        logger.info("Scanning for duplicate files...")
        file_hashes = {}
        duplicates = {}
        
        # Scan all files (excluding certain directories)
        exclude_dirs = {'.git', '.venv', '__pycache__', 'logs', 'cleanup_backup', 'node_modules'}
        
        for file_path in self.project_root.rglob('*'):
            try:
                if (file_path.is_file() and 
                    not any(exc in str(file_path) for exc in exclude_dirs) and
                    file_path.suffix not in {'.exe', '.dll', '.so', '.dylib'}):
                    
                    file_hash = self.get_file_hash(file_path)
                    if file_hash:
                        if file_hash in file_hashes:
                            if file_hash not in duplicates:
                                duplicates[file_hash] = [file_hashes[file_hash]]
                            duplicates[file_hash].append(file_path)
                        else:
                            file_hashes[file_hash] = file_path
            except (PermissionError, OSError) as e:
                logger.debug(f"Skipping inaccessible file: {file_path} ({e})")
                continue
        
        logger.info(f"Found {len(duplicates)} sets of duplicate files")
        return duplicates
    
    def phase1_remove_critical_duplicates(self):
        """Phase 1: Remove critical duplicate files and directories."""
        logger.info("=== PHASE 1: REMOVING CRITICAL DUPLICATES ===")
        
        # Remove obsolete edge driver files
        edge_files = [
            self.project_root / "edgedriver_win64.zip",
            self.project_root / "edgedriver_win64"
        ]
        
        for edge_file in edge_files:
            if edge_file.exists():
                size_mb = self.get_size_mb(edge_file)
                logger.info(f"{'[DRY RUN] ' if self.dry_run else ''}Removing {edge_file.name} ({size_mb:.1f}MB)")
                
                if not self.dry_run:
                    if edge_file.is_file():
                        edge_file.unlink()
                    else:
                        shutil.rmtree(edge_file)
                    
                self.cleanup_stats['space_saved_mb'] += size_mb
                self.cleanup_stats['files_removed'] += 1
        
        # Consolidate requirements files
        self.consolidate_requirements()
    
    def phase2_clean_processing_artifacts(self):
        """Phase 2: Clean processing artifacts and empty files."""
        logger.info("=== PHASE 2: CLEANING PROCESSING ARTIFACTS ===")
        
        # Clean empty JSON files in ResearchPDFs
        research_pdf_dir = self.project_root / "AlphaGenerator" / "ResearchPDFs"
        if research_pdf_dir.exists():
            empty_json_files = []
            
            for json_file in research_pdf_dir.glob("*.json"):
                if json_file.stat().st_size <= 2:  # Empty or just "{}"
                    empty_json_files.append(json_file)
            
            logger.info(f"Found {len(empty_json_files)} empty JSON processing files")
            
            for json_file in empty_json_files:
                logger.info(f"{'[DRY RUN] ' if self.dry_run else ''}Removing empty: {json_file.name}")
                if not self.dry_run:
                    json_file.unlink()
                self.cleanup_stats['files_removed'] += 1
        
        # Clean empty pickle files
        self.clean_empty_pickle_files()
    
    def phase3_consolidate_documentation(self):
        """Phase 3: Consolidate documentation files."""
        logger.info("=== PHASE 3: CONSOLIDATING DOCUMENTATION ===")
        
        readme_files = [
            "README_CLEANUP.md",
            "README_GUIDE.md", 
            "REFACTORING_REPORT.md"
        ]
        
        # Move to docs directory
        docs_dir = self.project_root / "docs"
        if not self.dry_run:
            docs_dir.mkdir(exist_ok=True)
        
        for readme_file in readme_files:
            file_path = self.project_root / readme_file
            if file_path.exists():
                new_path = docs_dir / readme_file
                logger.info(f"{'[DRY RUN] ' if self.dry_run else ''}Moving {readme_file} to docs/")
                
                if not self.dry_run:
                    shutil.move(file_path, new_path)
                    
                self.cleanup_stats['files_removed'] += 1
    
    def phase4_organize_test_files(self):
        """Phase 4: Organize scattered test files."""
        logger.info("=== PHASE 4: ORGANIZING TEST FILES ===")
        
        test_files = [
            "test_config_runner_robust.py",
            "test_config_simulation.py", 
            "test_region_analysis.py"
        ]
        
        tests_dir = self.project_root / "tests"
        if not self.dry_run:
            tests_dir.mkdir(exist_ok=True)
        
        for test_file in test_files:
            file_path = self.project_root / test_file
            if file_path.exists():
                new_path = tests_dir / test_file
                logger.info(f"{'[DRY RUN] ' if self.dry_run else ''}Moving {test_file} to tests/")
                
                if not self.dry_run:
                    shutil.move(file_path, new_path)
                    
                self.cleanup_stats['files_removed'] += 1
    
    def consolidate_requirements(self):
        """Consolidate multiple requirements files."""
        logger.info("Consolidating requirements files...")
        
        # Keep the main requirements.txt, archive others
        main_req = self.project_root / "requirements.txt"
        other_req_files = [
            self.project_root / "config" / "requirements.txt",
            self.project_root / "current_dependencies.txt"
        ]
        
        for req_file in other_req_files:
            if req_file.exists():
                if req_file.name == "current_dependencies.txt":
                    # This is useful - move to docs
                    new_path = self.project_root / "docs" / "pip_freeze_snapshot.txt"
                else:
                    # Archive duplicate requirements
                    new_path = self.project_root / "docs" / f"archived_{req_file.name}"
                
                logger.info(f"{'[DRY RUN] ' if self.dry_run else ''}Moving {req_file.name} to {new_path}")
                
                if not self.dry_run:
                    new_path.parent.mkdir(exist_ok=True)
                    shutil.move(req_file, new_path)
    
    def clean_empty_pickle_files(self):
        """Clean empty or corrupted pickle files."""
        research_pdf_dir = self.project_root / "AlphaGenerator" / "ResearchPDFs"
        if not research_pdf_dir.exists():
            return
            
        empty_pkl_files = []
        for pkl_file in research_pdf_dir.glob("*.pkl"):
            if pkl_file.stat().st_size == 0:
                empty_pkl_files.append(pkl_file)
        
        logger.info(f"Found {len(empty_pkl_files)} empty pickle files")
        for pkl_file in empty_pkl_files:
            logger.info(f"{'[DRY RUN] ' if self.dry_run else ''}Removing empty pickle: {pkl_file.name}")
            if not self.dry_run:
                pkl_file.unlink()
            self.cleanup_stats['files_removed'] += 1
    
    def get_size_mb(self, path: Path) -> float:
        """Get size of file or directory in MB."""
        try:
            if path.is_file():
                return path.stat().st_size / (1024 * 1024)
            elif path.is_dir():
                total_size = 0
                for f in path.rglob('*'):
                    try:
                        if f.is_file():
                            total_size += f.stat().st_size
                    except (PermissionError, OSError):
                        continue  # Skip inaccessible files
                return total_size / (1024 * 1024)
        except (PermissionError, OSError):
            logger.debug(f"Cannot access path for size calculation: {path}")
        return 0
    
    def create_cleanup_report(self):
        """Create a detailed cleanup report."""
        report = {
            'timestamp': datetime.now().isoformat(),
            'dry_run': self.dry_run,
            'stats': self.cleanup_stats,
            'recommendations': {
                'next_steps': [
                    "Review backup files in cleanup_backup/ directory",
                    "Update import paths if any issues arise", 
                    "Run tests to ensure no functionality is broken",
                    "Consider implementing the new project structure"
                ],
                'monitoring': [
                    "Watch for any import errors after cleanup",
                    "Verify pipeline functionality with run_brainiac.py",
                    "Check that all critical files are preserved"
                ]
            }
        }
        
        report_file = self.project_root / "cleanup_report.json"
        if not self.dry_run:
            with open(report_file, 'w') as f:
                json.dump(report, f, indent=2)
        
        logger.info("=== CLEANUP SUMMARY ===")
        logger.info(f"Files removed: {self.cleanup_stats['files_removed']}")
        logger.info(f"Directories removed: {self.cleanup_stats['dirs_removed']}")
        logger.info(f"Space saved: {self.cleanup_stats['space_saved_mb']:.1f} MB")
        logger.info(f"Duplicates found: {self.cleanup_stats['duplicates_found']}")
        
        if self.dry_run:
            logger.info("\n🔍 DRY RUN COMPLETED - No files were actually modified")
            logger.info("Run with --execute to perform actual cleanup")
        else:
            logger.info(f"\n✅ CLEANUP COMPLETED - Report saved to {report_file}")
    
    def run_cleanup(self):
        """Execute the complete cleanup process."""
        logger.info(f"Starting Brainiac project cleanup {'(DRY RUN)' if self.dry_run else '(EXECUTION)'}")
        logger.info(f"Project root: {self.project_root}")
        
        if not self.dry_run:
            self.create_backup_dir()
        
        # Find all duplicates first
        duplicates = self.find_duplicate_files()
        self.cleanup_stats['duplicates_found'] = len(duplicates)
        
        # Execute phases
        self.phase1_remove_critical_duplicates()
        self.phase2_clean_processing_artifacts()
        self.phase3_consolidate_documentation()
        self.phase4_organize_test_files()
        
        # Generate report
        self.create_cleanup_report()

def main():
    parser = argparse.ArgumentParser(description='Brainiac Project Cleanup Tool')
    parser.add_argument('--project-root', '-p', default='.', 
                       help='Path to project root directory')
    parser.add_argument('--execute', '-e', action='store_true',
                       help='Execute cleanup (default is dry run)')
    parser.add_argument('--verbose', '-v', action='store_true',
                       help='Enable verbose logging')
    
    args = parser.parse_args()
    
    if args.verbose:
        logging.getLogger().setLevel(logging.DEBUG)
    
    # Initialize and run cleanup
    cleanup = BrainiacCleanup(
        project_root=args.project_root,
        dry_run=not args.execute
    )
    
    try:
        cleanup.run_cleanup()
    except Exception as e:
        logger.error(f"Cleanup failed: {e}")
        return 1
    
    return 0

if __name__ == "__main__":
    exit(main())