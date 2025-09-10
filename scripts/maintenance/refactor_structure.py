#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Brainiac Project Structure Refactoring Script

This script implements the new optimized folder structure for the Brainiac project:
- Separates source code, data, configuration, tests, and documentation
- Maintains backward compatibility with existing functionality
- Creates proper Python package structure
"""

import os
import shutil
from pathlib import Path
from datetime import datetime
import logging
import json

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class BrainiacStructureRefactor:
    def __init__(self, project_root: str, dry_run: bool = True):
        self.project_root = Path(project_root)
        self.dry_run = dry_run
        self.new_structure = {
            # New directory structure
            'src': {
                'brainiac': {
                    '__init__.py': '',
                    'alpha_generator': {
                        '__init__.py': '',
                        'generators': {},
                        'utils': {},
                        'workflows': {}
                    },
                    'simulation': {
                        '__init__.py': '',
                        'api': {},
                        'models': {}
                    },
                    'datasets': {
                        '__init__.py': '',
                        'crawlers': {},
                        'processors': {}
                    }
                }
            },
            'data': {
                'raw': {
                    'pdfs': {},
                    'strategies': {}
                },
                'processed': {
                    'alphas': {},
                    'datasets': {},
                    'cache': {}
                },
                'results': {}
            },
            'config': {
                'environments': {},
                'pipeline': {},
                'datasets': {}
            },
            'tests': {
                'unit': {},
                'integration': {},
                'fixtures': {}
            },
            'docs': {
                'api': {},
                'architecture': {},
                'user_guides': {}
            },
            'scripts': {
                'setup': {},
                'deployment': {},
                'maintenance': {}
            },
            'logs': {
                'application': {},
                'pipeline': {},
                'errors': {}
            }
        }
    
    def create_directory_structure(self, structure: dict, base_path: Path):
        """Recursively create directory structure."""
        for name, content in structure.items():
            dir_path = base_path / name
            
            if self.dry_run:
                logger.info(f"[DRY RUN] Would create directory: {dir_path}")
            else:
                dir_path.mkdir(exist_ok=True)
                logger.info(f"Created directory: {dir_path}")
            
            if isinstance(content, dict):
                if content:  # If dict is not empty, recurse
                    self.create_directory_structure(content, dir_path)
                # If it's an empty dict, it's just a placeholder for a directory
            elif isinstance(content, str) and content.strip():
                # It's file content
                if not self.dry_run:
                    with open(dir_path.with_suffix('.py'), 'w') as f:
                        f.write(content)
    
    def migrate_alpha_generator(self):
        """Migrate AlphaGenerator files to new structure."""
        logger.info("=== MIGRATING ALPHA GENERATOR ===")
        
        source_dir = self.project_root / "AlphaGenerator"
        target_base = self.project_root / "src" / "brainiac" / "alpha_generator"
        
        if not source_dir.exists():
            logger.warning("AlphaGenerator directory not found")
            return
        
        # Map old files to new locations
        file_migrations = {
            # Core generators
            "generate_from_research_pdfs.py": target_base / "generators" / "pdf_generator.py",
            "generate_from_strategies.py": target_base / "generators" / "strategy_generator.py",
            "send_to_simulation.py": target_base / "workflows" / "simulation_sender.py",
            "watchdog.py": target_base / "workflows" / "watchdog.py",
            "config_strategy_runner.py": target_base / "workflows" / "config_runner.py",
            "db_schema_inspector.py": target_base / "utils" / "db_inspector.py",
            
            # Integration files
            "integrate_improvements.py": target_base / "workflows" / "improvements.py",
            "test_connection.py": target_base / "utils" / "connectivity_test.py",
            "test_improvements.py": target_base / "utils" / "improvement_test.py",
        }
        
        # Copy utils directory
        utils_source = source_dir / "utils"
        utils_target = target_base / "utils"
        
        if utils_source.exists():
            logger.info(f"{'[DRY RUN] ' if self.dry_run else ''}Migrating utils directory")
            if not self.dry_run:
                if utils_target.exists():
                    shutil.rmtree(utils_target)
                shutil.copytree(utils_source, utils_target)
        
        # Migrate individual files
        for old_file, new_path in file_migrations.items():
            old_path = source_dir / old_file
            if old_path.exists():
                logger.info(f"{'[DRY RUN] ' if self.dry_run else ''}Migrating {old_file} -> {new_path}")
                if not self.dry_run:
                    new_path.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copy2(old_path, new_path)
    
    def migrate_simulation(self):
        """Migrate Simulation files to new structure."""
        logger.info("=== MIGRATING SIMULATION ===")
        
        source_dir = self.project_root / "Simulation"
        target_base = self.project_root / "src" / "brainiac" / "simulation"
        
        if not source_dir.exists():
            logger.warning("Simulation directory not found")
            return
        
        file_migrations = {
            "main.py": target_base / "api" / "main.py",
            "schemas.py": target_base / "models" / "schemas.py", 
            "simulate.py": target_base / "models" / "simulator.py"
        }
        
        for old_file, new_path in file_migrations.items():
            old_path = source_dir / old_file
            if old_path.exists():
                logger.info(f"{'[DRY RUN] ' if self.dry_run else ''}Migrating {old_file} -> {new_path}")
                if not self.dry_run:
                    new_path.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copy2(old_path, new_path)
    
    def migrate_data_files(self):
        """Migrate data files to new structure."""
        logger.info("=== MIGRATING DATA FILES ===")
        
        # Move ResearchPDFs to data/raw/pdfs
        research_pdfs = self.project_root / "AlphaGenerator" / "ResearchPDFs"
        target_pdfs = self.project_root / "data" / "raw" / "pdfs"
        
        if research_pdfs.exists():
            logger.info(f"{'[DRY RUN] ' if self.dry_run else ''}Moving ResearchPDFs to data/raw/pdfs")
            if not self.dry_run:
                target_pdfs.parent.mkdir(parents=True, exist_ok=True)
                # Copy only PDF files, not processing artifacts
                for pdf_file in research_pdfs.glob("*.pdf"):
                    shutil.copy2(pdf_file, target_pdfs / pdf_file.name)
        
        # Move Strategies to data/raw/strategies
        strategies = self.project_root / "AlphaGenerator" / "Strategies"
        target_strategies = self.project_root / "data" / "raw" / "strategies"
        
        if strategies.exists():
            logger.info(f"{'[DRY RUN] ' if self.dry_run else ''}Moving Strategies to data/raw/strategies")
            if not self.dry_run:
                target_strategies.parent.mkdir(parents=True, exist_ok=True)
                # Copy only source strategy files
                for strategy_file in strategies.glob("*.txt"):
                    shutil.copy2(strategy_file, target_strategies / strategy_file.name)
        
        # Move Datasets to data/processed/datasets
        datasets = self.project_root / "Datasets"
        target_datasets = self.project_root / "data" / "processed" / "datasets"
        
        if datasets.exists():
            logger.info(f"{'[DRY RUN] ' if self.dry_run else ''}Moving Datasets to data/processed/datasets")
            if not self.dry_run:
                target_datasets.parent.mkdir(parents=True, exist_ok=True)
                shutil.copytree(datasets, target_datasets, dirs_exist_ok=True)
    
    def create_config_files(self):
        """Create standardized configuration files."""
        logger.info("=== CREATING CONFIGURATION FILES ===")
        
        config_dir = self.project_root / "config"
        
        # API keys template
        api_template = """# Brainiac API Configuration
# Copy this file to .env and fill in your API keys

# LLM Service API Keys (comma-separated for multiple keys)
LLAMA_PARSE_API_KEYS="your_llamaparse_key1,your_llamaparse_key2"
GROQ_API_KEYS="your_groq_key1,your_groq_key2" 
DEEPINFRA_API_KEYS="your_deepinfra_key1,your_deepinfra_key2"
OPENROUTER_API_KEYS="your_openrouter_key1,your_openrouter_key2"

# Database Configuration
DATABASE_URL="sqlite:///alpha_results.db"

# Pipeline Configuration
PIPELINE_BATCH_SIZE=5
PIPELINE_MAX_WORKERS=4
PIPELINE_TIMEOUT=300

# Simulation API Configuration
SIMULATION_HOST="localhost"
SIMULATION_PORT=8000
"""
        
        # Pipeline configuration
        pipeline_config = {
            "pipeline": {
                "batch_size": 5,
                "max_workers": 4,
                "timeout": 300,
                "retry_attempts": 3
            },
            "logging": {
                "level": "INFO",
                "file_enabled": True,
                "console_enabled": True,
                "max_file_size_mb": 10
            },
            "cache": {
                "enabled": True,
                "directory": "data/processed/cache",
                "expiration_days": 7
            }
        }
        
        if not self.dry_run:
            # Create API keys template
            with open(config_dir / "api_keys.env.template", 'w') as f:
                f.write(api_template)
            
            # Create pipeline config
            with open(config_dir / "pipeline.json", 'w') as f:
                json.dump(pipeline_config, f, indent=2)
            
            logger.info("Created configuration templates")
        else:
            logger.info("[DRY RUN] Would create configuration templates")
    
    def create_init_files(self):
        """Create __init__.py files for proper Python packages."""
        logger.info("=== CREATING PYTHON PACKAGE FILES ===")
        
        init_files = [
            "src/brainiac/__init__.py",
            "src/brainiac/alpha_generator/__init__.py",
            "src/brainiac/alpha_generator/generators/__init__.py",
            "src/brainiac/alpha_generator/utils/__init__.py", 
            "src/brainiac/alpha_generator/workflows/__init__.py",
            "src/brainiac/simulation/__init__.py",
            "src/brainiac/simulation/api/__init__.py",
            "src/brainiac/simulation/models/__init__.py",
            "src/brainiac/datasets/__init__.py",
            "src/brainiac/datasets/crawlers/__init__.py",
            "src/brainiac/datasets/processors/__init__.py",
        ]
        
        for init_file in init_files:
            init_path = self.project_root / init_file
            if not self.dry_run:
                init_path.parent.mkdir(parents=True, exist_ok=True)
                if not init_path.exists():
                    init_path.write_text('"""Brainiac package module."""\n')
                    logger.info(f"Created {init_file}")
            else:
                logger.info(f"[DRY RUN] Would create {init_file}")
    
    def update_main_runner(self):
        """Update the main run_brainiac.py to work with new structure."""
        logger.info("=== UPDATING MAIN RUNNER ===")
        
        # This would require updating import paths in run_brainiac.py
        # For now, we'll create a compatibility note
        
        compatibility_note = """
# COMPATIBILITY NOTE: Project Structure Migration
# 
# After running the structure refactor:
# 1. Update import paths in run_brainiac.py:
#    - Change: from AlphaGenerator.utils import X
#    - To: from src.brainiac.alpha_generator.utils import X
#
# 2. Update directory paths:
#    - Change: AlphaGenerator/ResearchPDFs
#    - To: data/raw/pdfs
#
# 3. Update configuration loading:
#    - Use config/pipeline.json for settings
#    - Load API keys from config/api_keys.env
#
# 4. Test thoroughly after migration!
"""
        
        if not self.dry_run:
            with open(self.project_root / "MIGRATION_NOTES.md", 'w') as f:
                f.write(compatibility_note)
            logger.info("Created migration notes")
        else:
            logger.info("[DRY RUN] Would create migration notes")
    
    def run_refactoring(self):
        """Execute the complete refactoring process."""
        logger.info(f"Starting Brainiac structure refactoring {'(DRY RUN)' if self.dry_run else '(EXECUTION)'}")
        
        # Create new directory structure
        logger.info("Creating new directory structure...")
        self.create_directory_structure(self.new_structure, self.project_root)
        
        # Migrate files
        self.migrate_alpha_generator()
        self.migrate_simulation() 
        self.migrate_data_files()
        
        # Create configuration
        self.create_config_files()
        self.create_init_files()
        self.update_main_runner()
        
        logger.info("=== REFACTORING SUMMARY ===")
        if self.dry_run:
            logger.info("🔍 DRY RUN COMPLETED - No files were actually modified")
            logger.info("Run with --execute to perform actual refactoring")
        else:
            logger.info("✅ REFACTORING COMPLETED")
            logger.info("📝 Check MIGRATION_NOTES.md for next steps")
            logger.info("🧪 Run tests to verify functionality")

def main():
    import argparse
    
    parser = argparse.ArgumentParser(description='Brainiac Project Structure Refactoring')
    parser.add_argument('--project-root', '-p', default='.', 
                       help='Path to project root directory')
    parser.add_argument('--execute', '-e', action='store_true',
                       help='Execute refactoring (default is dry run)')
    
    args = parser.parse_args()
    
    refactor = BrainiacStructureRefactor(
        project_root=args.project_root,
        dry_run=not args.execute
    )
    
    try:
        refactor.run_refactoring()
    except Exception as e:
        logger.error(f"Refactoring failed: {e}")
        return 1
    
    return 0

if __name__ == "__main__":
    exit(main())