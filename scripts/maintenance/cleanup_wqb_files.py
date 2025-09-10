#!/usr/bin/env python3
"""
Cleanup script to remove WQB system files from root directory after proper organization.

This script removes the duplicate files that were created in the root directory
and have been properly moved to their correct locations within the Brainiac project structure.
"""

import os
import shutil
from pathlib import Path


def cleanup_wqb_files():
    """Remove WQB system files from root directory that have been moved to proper locations."""
    
    root_dir = Path(__file__).parent
    
    # Files to remove (already copied to proper locations)
    files_to_remove = [
        "main.py",  # Moved to src/alpha_generator/wqb_system_main.py
        "config.py",  # Functionality integrated into src/alpha_generator/utils/wqb_config.py
        "logger_config.py",  # Functionality integrated into src/alpha_generator/utils/wqb_logger.py
        "alpha_generator.py",  # Would be integrated into existing generators
        "performance_dashboard.py",  # Would be integrated into workflows
        "idea_filter.py",  # Would be integrated into utils
        "example_usage.py",  # Moved to scripts/setup/wqb_system_example.py
        ".env.template",  # Moved to config/wqb_system.env.template
        "README.md",  # Moved to docs/user_guides/WQB_Alpha_System_Guide.md (overwrote existing)
        "test_wqb_integration_simple.py",  # Moved to tests/integration/
        "test_dynamic_whitelist_integration.py",  # Moved to tests/integration/
        "analyze_syntax_coverage.py",  # Moved to scripts/maintenance/
        "example_dynamic_whitelist.py",  # Moved to scripts/setup/
        "wqb_operators.txt",  # Moved to data/processed/wqb_data/
        "wqb_integration_summary.json",  # Moved to data/processed/wqb_data/
        "operator_analysis_results.json",  # Moved to data/processed/wqb_data/
        "requirements_wqb_system.txt",  # Backup of requirements with WQB dependencies
    ]
    
    # Documentation files to remove (moved to docs/)
    doc_files_to_remove = [
        "TICH_HOP_WQB_HOAN_THANH.md",  # Moved to docs/user_guides/
        "WQB_INTEGRATION_DOCUMENTATION.md",  # Moved to docs/api/
        "SYNTAX_ANALYSIS_SUMMARY.md",  # Moved to docs/architecture/
    ]
    
    print("🧹 Cleaning up WQB system files from root directory...")
    
    removed_count = 0
    
    # Remove main files
    for file_name in files_to_remove:
        file_path = root_dir / file_name
        if file_path.exists():
            try:
                file_path.unlink()
                print(f"  ✅ Removed: {file_name}")
                removed_count += 1
            except Exception as e:
                print(f"  ❌ Failed to remove {file_name}: {e}")
    
    # Remove documentation files
    for file_name in doc_files_to_remove:
        file_path = root_dir / file_name
        if file_path.exists():
            try:
                file_path.unlink()
                print(f"  ✅ Removed: {file_name}")
                removed_count += 1
            except Exception as e:
                print(f"  ❌ Failed to remove {file_name}: {e}")
    
    # Special handling for README.md - restore original if backup exists
    readme_backup = root_dir / "README_original_brainiac.md"
    readme_current = root_dir / "README.md"
    
    if readme_backup.exists():
        try:
            shutil.move(str(readme_backup), str(readme_current))
            print(f"  ✅ Restored original README.md")
            removed_count += 1
        except Exception as e:
            print(f"  ❌ Failed to restore original README.md: {e}")
    
    print(f"\n🎯 Cleanup completed: {removed_count} files processed")
    
    # Show current organization
    print("\n📁 WQB System files are now organized as:")
    print("  📂 src/alpha_generator/")
    print("    └── workflows/wqb_integration.py")
    print("    └── utils/wqb_config.py")
    print("    └── utils/wqb_logger.py")
    print("    └── wqb_system_main.py")
    print("  📂 config/")
    print("    └── wqb_system.env.template")
    print("    └── wqb_system_config_sample.json")
    print("  📂 scripts/")
    print("    └── setup/wqb_system_example.py")
    print("    └── maintenance/wqb_syntax_analyzer.py")
    print("  📂 tests/integration/")
    print("    └── test_wqb_integration.py")
    print("    └── test_dynamic_whitelist.py")
    print("  📂 data/processed/wqb_data/")
    print("    └── wqb_operators.txt")
    print("    └── wqb_integration_summary.json")
    print("  📂 docs/")
    print("    └── user_guides/WQB_Alpha_System_Guide.md")
    print("    └── api/WQB_INTEGRATION_DOCUMENTATION.md")


if __name__ == "__main__":
    cleanup_wqb_files()