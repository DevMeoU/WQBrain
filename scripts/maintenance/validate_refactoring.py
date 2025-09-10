#!/usr/bin/env python3
"""
🔍 Brainiac Refactoring Validation Script

This script validates the complete refactored Brainiac project structure,
ensuring all components work correctly after the comprehensive refactoring.

Validation Areas:
1. Directory structure completeness
2. Import system functionality  
3. Core functionality validation
4. Configuration system testing
5. Documentation completeness

Usage:
    python scripts/maintenance/validate_refactoring.py
"""

import sys
import os
import json
import importlib
import traceback
from pathlib import Path
from typing import Dict, List, Any, Tuple
from datetime import datetime

# Add project root to path
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root / "src"))

class RefactoringValidator:
    """Comprehensive validation of refactored Brainiac project."""
    
    def __init__(self):
        self.project_root = project_root
        self.results = {
            "validation_timestamp": datetime.now().isoformat(),
            "overall_status": "UNKNOWN",
            "tests": {},
            "summary": {
                "total_tests": 0,
                "passed": 0,
                "failed": 0,
                "warnings": 0
            }
        }
        
    def log_test(self, test_name: str, status: str, message: str, details: Any = None):
        """Log test result."""
        self.results["tests"][test_name] = {
            "status": status,
            "message": message,
            "details": details
        }
        
        if status == "PASS":
            self.results["summary"]["passed"] += 1
        elif status == "FAIL":
            self.results["summary"]["failed"] += 1
        elif status == "WARN":
            self.results["summary"]["warnings"] += 1
            
        self.results["summary"]["total_tests"] += 1
        
        # Print immediate feedback
        status_symbol = {"PASS": "✅", "FAIL": "❌", "WARN": "⚠️"}
        print(f"{status_symbol.get(status, '❓')} {test_name}: {message}")
        
    def test_directory_structure(self):
        """Test that all required directories exist."""
        print("\n🏗️  Testing Directory Structure...")
        
        required_dirs = [
            "src",
            "src/alpha_generator",
            "src/alpha_generator/engines", 
            "src/alpha_generator/processors",
            "src/alpha_generator/workflows",
            "src/alpha_generator/utils",
            "src/wqb_system",
            "src/utils",
            "logs",
            "logs/generators",
            "logs/alpha_generation", 
            "logs/wqb_system",
            "logs/errors",
            "reference_documentation",
            "data/processed/alphas/archive",
            "config",
            "docs",
            "docs/api",
            "docs/architecture",
            "scripts/maintenance"
        ]
        
        missing_dirs = []
        for dir_path in required_dirs:
            full_path = self.project_root / dir_path
            if not full_path.exists():
                missing_dirs.append(dir_path)
                
        if missing_dirs:
            self.log_test(
                "directory_structure",
                "FAIL", 
                f"Missing {len(missing_dirs)} required directories",
                missing_dirs
            )
        else:
            self.log_test(
                "directory_structure",
                "PASS",
                f"All {len(required_dirs)} required directories exist"
            )
            
    def test_renamed_files(self):
        """Test that renamed files exist with new names."""
        print("\n📝 Testing Renamed Files...")
        
        renamed_files = {
            "src/alpha_generator/engines/alpha_generation_engine.py": "ai_alpha_generator.py",
            "src/alpha_generator/engines/enhanced_alpha_engine.py": "advanced_alpha_engine.py", 
            "src/alpha_generator/processors/research_paper_processor.py": "pdf_processor.py",
            "src/alpha_generator/processors/text_strategy_processor.py": "strategy_processor.py",
            "src/alpha_generator/workflows/alpha_submitter.py": "simulation_sender.py",
            "src/alpha_generator/utils/llm_api_client.py": "openrouter_fallback.py",
            "src/alpha_generator/utils/api_response_parser.py": "http_helpers.py",
            "src/alpha_generator/utils/alpha_extractor.py": "distill_alphas.py",
            "src/alpha_generator/utils/alpha_classifier.py": "split_alphas.py"
        }
        
        missing_files = []
        for new_path, old_name in renamed_files.items():
            full_path = self.project_root / new_path
            if not full_path.exists():
                missing_files.append(f"{new_path} (was {old_name})")
                
        if missing_files:
            self.log_test(
                "renamed_files",
                "FAIL",
                f"Missing {len(missing_files)} renamed files", 
                missing_files
            )
        else:
            self.log_test(
                "renamed_files", 
                "PASS",
                f"All {len(renamed_files)} renamed files exist"
            )
            
    def test_import_system(self):
        """Test that the new import system works."""
        print("\n🔗 Testing Import System...")
        
        import_tests = [
            {
                "name": "path_setup_utility",
                "import": "from utils.path_setup import standard_setup",
                "test": "callable(standard_setup)"
            },
            {
                "name": "alpha_generation_engine",
                "import": "from alpha_generator.engines.alpha_generation_engine import AlphaGenerationEngine",
                "test": "callable(AlphaGenerationEngine)"
            },
            {
                "name": "wqb_integration", 
                "import": "from wqb_system.integration import BrainiacWQBIntegration",
                "test": "callable(BrainiacWQBIntegration)"
            }
        ]
        
        for test in import_tests:
            try:
                # Create a local namespace for the import test
                test_namespace = {}
                exec(test["import"], test_namespace)
                # Check if we can access the imported item
                eval(test["test"], test_namespace)
                self.log_test(
                    f"import_{test['name']}",
                    "PASS",
                    f"Successfully imported {test['name']}"
                )
            except Exception as e:
                self.log_test(
                    f"import_{test['name']}",
                    "FAIL", 
                    f"Failed to import {test['name']}: {str(e)}"
                )
                
    def test_core_functionality(self):
        """Test core functionality of refactored components."""
        print("\n⚙️  Testing Core Functionality...")
        
        try:
            # Test AlphaGenerationEngine instantiation
            from alpha_generator.engines.alpha_generation_engine import AlphaGenerationEngine
            engine = AlphaGenerationEngine(use_dynamic_whitelist=False)
            
            # Test basic functionality
            operators = engine.get_worldquant_whitelist()
            if len(operators) > 0:
                self.log_test(
                    "alpha_engine_functionality",
                    "PASS", 
                    f"AlphaGenerationEngine working, {len(operators)} operators available"
                )
            else:
                self.log_test(
                    "alpha_engine_functionality",
                    "WARN",
                    "AlphaGenerationEngine created but no operators available"
                )
                
        except Exception as e:
            self.log_test(
                "alpha_engine_functionality",
                "FAIL",
                f"AlphaGenerationEngine failed: {str(e)}"
            )
            
    def test_configuration_system(self):
        """Test configuration file system."""
        print("\n⚙️  Testing Configuration System...")
        
        config_files = [
            "config/wqb_system_config_sample.json",
            "config/generation_config.json" 
        ]
        
        valid_configs = 0
        for config_file in config_files:
            config_path = self.project_root / config_file
            try:
                if config_path.exists():
                    with open(config_path, 'r') as f:
                        json.load(f)
                    valid_configs += 1
                    self.log_test(
                        f"config_{config_path.stem}",
                        "PASS",
                        f"Valid JSON configuration: {config_file}"
                    )
                else:
                    self.log_test(
                        f"config_{config_path.stem}",
                        "WARN", 
                        f"Configuration file missing: {config_file}"
                    )
            except json.JSONDecodeError as e:
                self.log_test(
                    f"config_{config_path.stem}",
                    "FAIL",
                    f"Invalid JSON in {config_file}: {str(e)}"
                )
                
    def test_documentation_completeness(self):
        """Test documentation completeness."""
        print("\n📚 Testing Documentation...")
        
        doc_files = [
            "docs/api/API_REFERENCE.md",
            "docs/architecture/PROJECT_ARCHITECTURE.md",
            "docs/development/REFACTORING_STATUS.md"
        ]
        
        existing_docs = 0
        for doc_file in doc_files:
            doc_path = self.project_root / doc_file
            if doc_path.exists() and doc_path.stat().st_size > 1000:  # At least 1KB
                existing_docs += 1
                self.log_test(
                    f"doc_{doc_path.stem.lower()}",
                    "PASS",
                    f"Documentation exists: {doc_file}"
                )
            else:
                self.log_test(
                    f"doc_{doc_path.stem.lower()}",
                    "WARN",
                    f"Documentation missing or incomplete: {doc_file}"
                )
                
    def test_init_files(self):
        """Test that __init__.py files exist in modules."""
        print("\n📦 Testing Module Init Files...")
        
        required_init_files = [
            "src/alpha_generator/__init__.py",
            "src/alpha_generator/engines/__init__.py",
            "src/alpha_generator/processors/__init__.py", 
            "src/wqb_system/__init__.py",
            "src/utils/__init__.py"
        ]
        
        missing_inits = []
        for init_file in required_init_files:
            init_path = self.project_root / init_file
            if not init_path.exists():
                missing_inits.append(init_file)
                
        if missing_inits:
            self.log_test(
                "module_init_files",
                "FAIL",
                f"Missing {len(missing_inits)} __init__.py files",
                missing_inits
            )
        else:
            self.log_test(
                "module_init_files",
                "PASS", 
                f"All {len(required_init_files)} __init__.py files exist"
            )
            
    def run_all_tests(self):
        """Run all validation tests."""
        print("🚀 Starting Brainiac Refactoring Validation")
        print("=" * 50)
        
        # Run all test suites
        self.test_directory_structure()
        self.test_renamed_files()
        self.test_init_files()
        self.test_import_system()
        self.test_core_functionality()
        self.test_configuration_system()
        self.test_documentation_completeness()
        
        # Determine overall status
        if self.results["summary"]["failed"] == 0:
            if self.results["summary"]["warnings"] == 0:
                self.results["overall_status"] = "PASS"
            else:
                self.results["overall_status"] = "PASS_WITH_WARNINGS"
        else:
            self.results["overall_status"] = "FAIL"
            
        # Print summary
        self.print_summary()
        
        # Generate detailed report
        self.generate_report()
        
    def print_summary(self):
        """Print validation summary."""
        print("\n" + "=" * 50)
        print("🏁 VALIDATION SUMMARY")
        print("=" * 50)
        
        summary = self.results["summary"]
        status_symbol = {
            "PASS": "✅",
            "PASS_WITH_WARNINGS": "⚠️", 
            "FAIL": "❌"
        }
        
        print(f"Overall Status: {status_symbol.get(self.results['overall_status'], '❓')} {self.results['overall_status']}")
        print(f"Total Tests: {summary['total_tests']}")
        print(f"Passed: {summary['passed']}")
        print(f"Failed: {summary['failed']}")
        print(f"Warnings: {summary['warnings']}")
        
        if self.results["overall_status"] == "PASS":
            print("\n🎉 All critical tests passed! Refactoring is successful.")
        elif self.results["overall_status"] == "PASS_WITH_WARNINGS":
            print("\n✅ Critical tests passed, but some warnings exist.")
        else:
            print("\n❌ Some tests failed. Review the issues above.")
            
    def generate_report(self):
        """Generate detailed validation report."""
        report_path = self.project_root / "docs" / "development" / "VALIDATION_REPORT.md"
        
        try:
            # Ensure directory exists
            report_path.parent.mkdir(parents=True, exist_ok=True)
            
            with open(report_path, 'w', encoding='utf-8') as f:
                f.write("# 🔍 Brainiac Refactoring Validation Report\n\n")
                f.write(f"**Generated:** {self.results['validation_timestamp']}\n")
                f.write(f"**Overall Status:** {self.results['overall_status']}\n\n")
                
                f.write("## 📊 Summary\n\n")
                summary = self.results["summary"]
                f.write(f"- **Total Tests:** {summary['total_tests']}\n")
                f.write(f"- **Passed:** {summary['passed']}\n")
                f.write(f"- **Failed:** {summary['failed']}\n")
                f.write(f"- **Warnings:** {summary['warnings']}\n\n")
                
                f.write("## 🧪 Test Results\n\n")
                for test_name, result in self.results["tests"].items():
                    status_symbol = {"PASS": "✅", "FAIL": "❌", "WARN": "⚠️"}
                    f.write(f"### {status_symbol.get(result['status'], '❓')} {test_name}\n\n")
                    f.write(f"**Status:** {result['status']}\n")
                    f.write(f"**Message:** {result['message']}\n")
                    if result.get('details'):
                        f.write(f"**Details:**\n```\n{result['details']}\n```\n")
                    f.write("\n")
                    
            print(f"\n📄 Detailed report saved to: {report_path}")
            
        except Exception as e:
            print(f"⚠️  Failed to generate report: {e}")


def main():
    """Main validation entry point."""
    validator = RefactoringValidator()
    validator.run_all_tests()
    
    # Return appropriate exit code
    if validator.results["overall_status"] in ["PASS", "PASS_WITH_WARNINGS"]:
        return 0
    else:
        return 1


if __name__ == "__main__":
    exit_code = main()
    sys.exit(exit_code)