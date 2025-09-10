#!/usr/bin/env python3
"""
Verification script for WorldQuant BRAIN system file organization.

This script verifies that all WQB system files have been properly organized
according to the Brainiac project structure.
"""

import os
from pathlib import Path
from typing import Dict, List, Tuple


def check_file_organization() -> Tuple[bool, List[str]]:
    """Check if all WQB files are properly organized."""
    
    project_root = Path(__file__).parent.parent
    
    # Expected file locations
    expected_files = {
        # Core system components
        "src/alpha_generator/workflows/wqb_integration.py": "Main WQB integration module",
        "src/alpha_generator/utils/wqb_config.py": "WQB configuration management",
        "src/alpha_generator/utils/wqb_logger.py": "WQB logging setup",
        "src/alpha_generator/wqb_system_main.py": "Standalone WQB system entry point",
        
        # Configuration
        "config/wqb_system.env.template": "Environment variables template",
        "config/wqb_system_config_sample.json": "Sample JSON configuration",
        
        # Tests
        "tests/integration/test_wqb_integration.py": "WQB integration tests",
        "tests/integration/test_dynamic_whitelist.py": "Dynamic whitelist tests",
        
        # Scripts
        "scripts/setup/wqb_system_example.py": "Usage example script",
        "scripts/setup/wqb_whitelist_example.py": "Whitelist example script",
        "scripts/maintenance/wqb_syntax_analyzer.py": "Syntax analysis tool",
        "scripts/maintenance/cleanup_wqb_files.py": "Cleanup script",
        
        # Data
        "data/processed/wqb_data/wqb_operators.txt": "WQB operators data",
        "data/processed/wqb_data/wqb_integration_summary.json": "Integration summary",
        "data/processed/wqb_data/operator_analysis_results.json": "Analysis results",
        
        # Documentation
        "docs/user_guides/WQB_Alpha_System_Guide.md": "User guide",
        "docs/api/WQB_INTEGRATION_DOCUMENTATION.md": "API documentation",
        "docs/user_guides/TICH_HOP_WQB_HOAN_THANH.md": "Integration completion doc",
        "docs/architecture/SYNTAX_ANALYSIS_SUMMARY.md": "Syntax analysis doc",
        "docs/architecture/WQB_SYSTEM_FILE_ORGANIZATION.md": "File organization doc",
    }
    
    # Files that should NOT exist in root directory
    root_files_to_check = [
        "main.py",  # WQB system main (should be moved)
        "config.py",  # WQB config (should be integrated)
        "logger_config.py",  # WQB logger (should be integrated)
        "alpha_generator.py",  # WQB alpha generator (should be integrated)
        "performance_dashboard.py",  # WQB dashboard (should be integrated)
        "idea_filter.py",  # WQB filter (should be integrated)
        "example_usage.py",  # WQB example (should be moved)
    ]
    
    print("🔍 Verifying WorldQuant BRAIN system file organization...")
    print("=" * 70)
    
    missing_files = []
    extra_files = []
    all_good = True
    
    # Check expected files exist
    for file_path, description in expected_files.items():
        full_path = project_root / file_path
        if full_path.exists():
            print(f"✅ {file_path}")
        else:
            print(f"❌ MISSING: {file_path} - {description}")
            missing_files.append(file_path)
            all_good = False
    
    print("\n🚫 Checking for files that should NOT be in root directory...")
    print("-" * 50)
    
    # Check root directory doesn't have old files
    for file_name in root_files_to_check:
        root_file = project_root / file_name
        if root_file.exists():
            print(f"❌ FOUND IN ROOT: {file_name} (should be removed/moved)")
            extra_files.append(file_name)
            all_good = False
        else:
            print(f"✅ Not in root: {file_name}")
    
    # Check Brainiac pipeline integration
    print("\n🔗 Checking Brainiac pipeline integration...")
    print("-" * 40)
    
    run_brainiac = project_root / "run_brainiac.py"
    if run_brainiac.exists():
        with open(run_brainiac, 'r') as f:
            content = f.read()
            
        if 'wqb-alphas' in content:
            print("✅ WQB alphas stage added to pipeline")
        else:
            print("❌ WQB alphas stage missing from pipeline")
            all_good = False
            
        if 'wqb-status' in content:
            print("✅ WQB status utility added to pipeline")
        else:
            print("❌ WQB status utility missing from pipeline")
            all_good = False
    else:
        print("❌ run_brainiac.py not found")
        all_good = False
    
    print("\n" + "=" * 70)
    
    if all_good:
        print("🎉 SUCCESS: All WQB system files are properly organized!")
        print("\n📊 Organization Summary:")
        print(f"  ✅ {len(expected_files)} files in correct locations")
        print(f"  ✅ Root directory cleaned up")
        print(f"  ✅ Brainiac pipeline integration complete")
        print("\n🚀 The WorldQuant BRAIN system is ready for use!")
    else:
        print("⚠️  ISSUES FOUND:")
        if missing_files:
            print(f"  📂 Missing files: {len(missing_files)}")
            for f in missing_files:
                print(f"    - {f}")
        if extra_files:
            print(f"  🗑️  Files to remove: {len(extra_files)}")
            for f in extra_files:
                print(f"    - {f}")
    
    return all_good, missing_files + extra_files


def show_usage_instructions():
    """Show instructions for using the organized WQB system."""
    
    print("\n📋 Usage Instructions:")
    print("-" * 30)
    print("1. Configure credentials:")
    print("   cp config/wqb_system.env.template config/.env")
    print("   # Edit config/.env with your WQB and OpenAI credentials")
    print()
    print("2. Test the integration:")
    print("   python run_brainiac.py wqb-status")
    print()
    print("3. Generate alphas with WQB:")
    print("   python run_brainiac.py wqb-alphas")
    print()
    print("4. Run integration directly:")
    print("   cd src/alpha_generator/workflows")
    print("   python wqb_integration.py --n-alphas 20 --region USA")
    print()
    print("5. Run example usage:")
    print("   python scripts/setup/wqb_system_example.py")


if __name__ == "__main__":
    success, issues = check_file_organization()
    
    if success:
        show_usage_instructions()
    else:
        print(f"\n🔧 Please resolve {len(issues)} issues before using the WQB system.")
    
    exit(0 if success else 1)