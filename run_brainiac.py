#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Brainiac Pipeline Runner

A comprehensive script to run the Brainiac quantitative alpha generation pipeline.
This script handles the complete workflow from research paper processing to alpha simulation,
including the new AI-driven alpha generation capabilities.

Features:
- Research PDF processing and alpha extraction
- Trading strategy text processing and conversion
- AI-driven alpha generation with recombination and hybridization
- Automated simulation submission to WorldQuant BRAIN platform
- Comprehensive testing and validation utilities
- Configuration-based simulation runs
- Real-time monitoring and automated workflows

Pipeline Stages:
1. PDFs: Extract alphas from research PDF documents
2. Strategies: Convert strategy descriptions to fast expressions
3. AI Alphas: Generate new alphas using AI-driven recombination
4. WQB Alphas: Generate alphas using WorldQuant BRAIN dynamic operators
5. Simulate: Submit all alphas to simulation platform

Key Components:
- AlphaGenerationSystem: Core AI alpha generation engine
- AdvancedAlphaEngine: Sophisticated alpha generation with financial concepts
- AI Alpha CLI: Interactive command-line interface for alpha generation
- Watchdog: Automated pipeline execution with monitoring
- ConfigRunner: Configuration-based simulation execution

Requirements:
- Python 3.8+
- API keys for LLM services (OpenRouter, Groq, DeepInfra, LlamaParse)
- WorldQuant BRAIN platform access for simulation
- Proper directory structure with input files

Author: Brainiac Development Team
Version: 2.1.0 (Enhanced with AI Alpha Generation)
"""

import os
import sys
import subprocess
import argparse
import time
import threading
from pathlib import Path
from typing import Optional, List, Dict, Any
import signal
import atexit

# ANSI color codes for formatted output
class Colors:
    HEADER = '\033[95m'
    BLUE = '\033[94m'
    CYAN = '\033[96m'
    GREEN = '\033[92m'
    WARNING = '\033[93m'
    FAIL = '\033[91m'
    ENDC = '\033[0m'
    BOLD = '\033[1m'
    UNDERLINE = '\033[4m'

def colorize(text: str, color: str) -> str:
    """Add color to text if terminal supports it."""
    if os.name == 'nt':  # Windows
        return text  # Windows terminal may not support ANSI colors
    return f"{color}{text}{Colors.ENDC}"

class BrainiacPipeline:
    """Main pipeline runner for Brainiac quantitative alpha generation."""
    
    def __init__(self):
        self.project_root = Path(__file__).parent.absolute()
        self.src_dir = self.project_root / "src"
        self.alpha_generator_dir = self.src_dir / "alpha_generator"
        self.simulation_dir = self.src_dir / "simulation"
        self.config_dir = self.project_root / "config"
        self.data_dir = self.project_root / "data"
        self.tests_dir = self.project_root / "tests"
        
        # Add src to Python path
        sys.path.insert(0, str(self.src_dir))
        
        # Process tracking for cleanup
        self.running_processes: List[subprocess.Popen] = []
        self.server_process: Optional[subprocess.Popen] = None
        
        # Register cleanup on exit
        atexit.register(self.cleanup_processes)
        signal.signal(signal.SIGINT, self._signal_handler)
        signal.signal(signal.SIGTERM, self._signal_handler)
        
        # Pipeline stages configuration
        self.stages = {
            'pdfs': {
                'name': 'Research PDFs Processing',
                'script': 'processors/research_paper_processor.py',
                'description': 'Process research PDF files to extract and generate alpha formulas from academic papers',
                'directory': self.alpha_generator_dir,
                'requires_env': ['LLAMA_PARSE_API_KEYS', 'GROQ_API_KEYS', 'DEEPINFRA_API_KEYS', 'OPENROUTER_API_KEYS'],
                'requires_server': False
            },
            'strategies': {
                'name': 'Trading Strategies Processing',
                'script': 'processors/text_strategy_processor.py',
                'description': 'Process trading strategy text files to convert them into executable alpha expressions',
                'directory': self.alpha_generator_dir,
                'requires_env': ['GROQ_API_KEYS', 'DEEPINFRA_API_KEYS', 'OPENROUTER_API_KEYS'],
                'requires_server': False
            },
            'ai-alphas': {
                'name': 'AI Alpha Generation',
                'script': 'workflows/ai_alpha_workflow.py',
                'description': 'Generate new alpha formulas using AI-driven recombination and financial concepts',
                'directory': self.alpha_generator_dir,
                'requires_env': ['GROQ_API_KEYS', 'DEEPINFRA_API_KEYS', 'OPENROUTER_API_KEYS'],
                'requires_server': False
            },
            'alphagen': {
                'name': 'AlphaGen Enhanced Alpha Generation',
                'script': 'workflows/run_alphagen.py',
                'description': 'Generate and improve alpha formulas using the AlphaGen approach with detailed analysis',
                'directory': self.alpha_generator_dir,
                'requires_env': [],
                'requires_server': False,
                'args': ['--demo']
            },
            'wqb-alphas': {
                'name': 'WorldQuant BRAIN Enhanced Alpha Generation',
                'script': '../wqb_system/integration.py',
                'description': 'Generate alphas using WorldQuant BRAIN dynamic operator whitelist and validation',
                'directory': self.alpha_generator_dir,
                'requires_env': ['WQB_EMAIL', 'WQB_PASSWORD', 'OPENAI_API_KEY'],
                'requires_server': False
            },
            'simulate': {
                'name': 'Send to Simulation',
                'script': 'workflows/alpha_submitter.py',
                'description': 'Submit generated alphas to WorldQuant BRAIN simulation platform for backtesting',
                'directory': self.alpha_generator_dir,
                'requires_env': [],
                'requires_server': True
            }
        }
        
        # Additional utilities
        self.utilities = {
            'server': {
                'name': 'Simulation Server',
                'script': 'main.py',
                'description': 'Start the FastAPI simulation server for alpha backtesting',
                'directory': self.simulation_dir,
                'requires_env': [],
                'is_server': True
            },
            'watchdog': {
                'name': 'Automated Watchdog',
                'script': 'workflows/watchdog.py',
                'description': 'Run automated pipeline with file monitoring and continuous processing',
                'directory': self.alpha_generator_dir,
                'requires_env': ['LLAMA_PARSE_API_KEYS', 'GROQ_API_KEYS', 'DEEPINFRA_API_KEYS', 'OPENROUTER_API_KEYS'],
                'requires_server': False
            },
            'ai-cli': {
                'name': 'AI Alpha Generation CLI',
                'script': 'generators/ai_alpha_cli.py',
                'description': 'Interactive command-line interface for AI-driven alpha generation',
                'directory': self.alpha_generator_dir,
                'requires_env': ['GROQ_API_KEYS', 'DEEPINFRA_API_KEYS', 'OPENROUTER_API_KEYS'],
                'requires_server': False
            },
            'advanced-ai': {
                'name': 'Enhanced AI Alpha Engine',
                'script': 'engines/enhanced_alpha_engine.py',
                'description': 'Sophisticated AI alpha generation with enhanced financial concepts',
                'directory': self.alpha_generator_dir,
                'requires_env': ['GROQ_API_KEYS', 'DEEPINFRA_API_KEYS', 'OPENROUTER_API_KEYS'],
                'requires_server': False
            },
            'test': {
                'name': 'Connection Test',
                'script': 'utils/connection_test.py',
                'description': 'Test API connectivity and environment configuration',
                'directory': self.alpha_generator_dir,
                'requires_env': ['GROQ_API_KEYS', 'DEEPINFRA_API_KEYS', 'OPENROUTER_API_KEYS'],
                'requires_server': False
            },
            'test-ai': {
                'name': 'AI Alpha Generation Tests',
                'script': 'integration/test_ai_alpha_generation.py',
                'description': 'Comprehensive test suite for AI alpha generation system',
                'directory': self.tests_dir,
                'requires_env': [],
                'requires_server': False
            },
            'test-robust': {
                'name': 'Database Robustness Test',
                'script': 'integration/test_config_runner_robust.py',
                'description': 'Test ConfigStrategyRunner with various database schemas and configurations',
                'directory': self.tests_dir,
                'requires_env': [],
                'requires_server': False
            },
            'config-sim': {
                'name': 'Configuration-Based Simulation',
                'script': 'workflows/config_runner.py',
                'description': 'Run strategy simulations based on configuration files and parameters',
                'directory': self.alpha_generator_dir,
                'requires_env': [],
                'requires_server': True
            },
            'wqb-status': {
                'name': 'WQB Integration Status',
                'script': '../wqb_system/integration.py --status',
                'description': 'Check WorldQuant BRAIN integration status and operator availability',
                'directory': self.alpha_generator_dir,
                'requires_env': ['WQB_EMAIL', 'WQB_PASSWORD'],
                'requires_server': False
            },
            'alphagen-continue': {
                'name': 'AlphaGen Continuation',
                'script': 'workflows/simple_continuation.py',
                'description': 'Continue AlphaGen improvement with real simulation results',
                'directory': self.alpha_generator_dir,
                'requires_env': [],
                'requires_server': False
            }
        }

    def _signal_handler(self, signum, frame):
        """Handle interrupt signals gracefully."""
        print(f"\n{colorize('⚠️  Received signal, cleaning up...', Colors.WARNING)}")
        self.cleanup_processes()
        sys.exit(0)

    def cleanup_processes(self):
        """Clean up any running processes."""
        for process in self.running_processes:
            if process.poll() is None:  # Process is still running
                try:
                    process.terminate()
                    process.wait(timeout=5)
                except (subprocess.TimeoutExpired, ProcessLookupError):
                    try:
                        process.kill()
                    except ProcessLookupError:
                        pass
        
        if self.server_process and self.server_process.poll() is None:
            try:
                self.server_process.terminate()
                self.server_process.wait(timeout=5)
            except (subprocess.TimeoutExpired, ProcessLookupError):
                try:
                    self.server_process.kill()
                except ProcessLookupError:
                    pass

    def print_banner(self):
        """Print the Brainiac banner."""
        banner = """
╔══════════════════════════════════════════════════════════════════════╗
║                     🧠 BRAINIAC PIPELINE RUNNER                  ║
║              Agentic AI-driven Quantitative Alpha Builder        ║
║                 ✨ Enhanced with AI Alpha Generation ✨           ║
║                           Version 2.1.0                         ║
╚══════════════════════════════════════════════════════════════════════╝
        """
        print(colorize(banner, Colors.CYAN))

    def print_usage_instructions(self):
        """Print comprehensive usage instructions."""
        print(f"{colorize('📋 USAGE INSTRUCTIONS', Colors.BOLD)}")
        print("=" * 60)
        
        print(f"\n{colorize('🔄 PIPELINE STAGES:', Colors.BLUE)}")
        print("The Brainiac pipeline consists of sequential stages:")
        print()
        
        for i, (stage_id, stage) in enumerate(self.stages.items(), 1):
            print(f"  {i}. {colorize(stage['name'], Colors.GREEN)}")
            print(f"     └─ {stage['description']}")
            if stage['requires_env']:
                env_list = ', '.join(stage['requires_env'])
                print(f"     └─ Requires: {colorize(env_list, Colors.WARNING)}")
            print()
        
        print(f"{colorize('⚙️  COMMAND OPTIONS:', Colors.BLUE)}")
        print()
        print("🚀 Run entire pipeline (all stages in sequence):")
        print(f"  {colorize('python run_brainiac.py all', Colors.GREEN)}")
        print("     └─ Processes PDFs → Strategies → AI Alphas → Simulation")
        print()
        
        print("📝 Run individual stages:")
        for stage_id, stage in self.stages.items():
            print(f"  {colorize(f'python run_brainiac.py {stage_id}', Colors.GREEN)}")
            print(f"     └─ {stage['description']}")
        print()
        
        print("🤖 AI Alpha Generation utilities:")
        ai_utils = ['ai-cli', 'advanced-ai', 'test-ai']
        for util_id in ai_utils:
            if util_id in self.utilities:
                util = self.utilities[util_id]
                print(f"  {colorize(f'python run_brainiac.py {util_id}', Colors.GREEN)}")
                print(f"     └─ {util['description']}")
        print()
        
        print("⚙️  System utilities:")
        system_utils = ['server', 'watchdog', 'test', 'test-robust', 'config-sim']
        for util_id in system_utils:
            if util_id in self.utilities:
                util = self.utilities[util_id]
                print(f"  {colorize(f'python run_brainiac.py {util_id}', Colors.GREEN)}")
                print(f"     └─ {util['description']}")
        print()
        
        print("🔍 System management:")
        print(f"  {colorize('python run_brainiac.py check', Colors.GREEN)}")
        print("     └─ Check environment, dependencies, and system status")
        print(f"  {colorize('python run_brainiac.py help', Colors.GREEN)}")
        print("     └─ Show this comprehensive help message")
        print()
        
        print(f"{colorize('🔑 ENVIRONMENT SETUP:', Colors.BLUE)}")
        print("Required API keys (set as environment variables):")
        all_env_vars = set()
        for stage in {**self.stages, **self.utilities}.values():
            all_env_vars.update(stage.get('requires_env', []))
        
        api_descriptions = {
            'LLAMA_PARSE_API_KEYS': 'PDF parsing service for research documents',
            'GROQ_API_KEYS': 'High-speed inference for alpha generation',
            'DEEPINFRA_API_KEYS': 'Large context LLM provider for complex reasoning',
            'OPENROUTER_API_KEYS': 'Multi-model access with fallback support'
        }
        
        for env_var in sorted(all_env_vars):
            desc = api_descriptions.get(env_var, 'API service')
            print(f"  export {env_var}=\"your_key_1,your_key_2\"  # {desc}")
        
        print()
        print(f"{colorize('📁 DIRECTORY STRUCTURE:', Colors.BLUE)}")
        print("Ensure the following directories exist with proper content:")
        directory_descriptions = [
            (self.alpha_generator_dir / 'ResearchPDFs', 'Place PDF research papers here for processing'),
            (self.alpha_generator_dir / 'Strategies', 'Place strategy text files here for conversion'),
            (self.simulation_dir / 'creds', 'WorldQuant BRAIN API credentials (example.json)'),
            (self.config_dir, 'Configuration files for AI alpha generation'),
            (self.data_dir, 'Input data and datasets for alpha generation'),
            (self.project_root / 'outputs', 'Generated outputs and results (auto-created)')
        ]
        
        for path, desc in directory_descriptions:
            print(f"  • {path}")
            print(f"    └─ {desc}")
        
        print()
        print(f"{colorize('⚙️  CONFIGURATION FILES:', Colors.BLUE)}")
        print("Key configuration files for customization:")
        config_files = [
            ('config/ai_alpha_generation.json', 'AI alpha generation parameters and settings'),
            ('config/datasets.json', 'Dataset definitions and field mappings'),
            ('src/simulation/creds/example.json', 'Template for WorldQuant BRAIN credentials')
        ]
        
        for file_path, desc in config_files:
            print(f"  • {file_path}")
            print(f"    └─ {desc}")
        print()

    def setup_environment(self) -> Dict[str, str]:
        """Set up environment variables for script execution."""
        env = os.environ.copy()
        
        # Encoding settings
        env["PYTHONIOENCODING"] = "utf-8"
        env["PYTHONUTF8"] = "1"
        
        # Disable local ML backends (we use remote APIs)
        env["TRANSFORMERS_NO_TORCH"] = "1"
        env["TRANSFORMERS_NO_TF"] = "1"
        env["TRANSFORMERS_NO_FLAX"] = "1"
        
        # Reduce log noise
        env["TOKENIZERS_PARALLELISM"] = "false"
        env["HF_HUB_DISABLE_TELEMETRY"] = "1"
        
        return env

    def check_requirements(self, stage_config: Dict[str, Any]) -> bool:
        """Check if all requirements for a stage are met."""
        # Check if script exists
        script_path = stage_config['directory'] / stage_config['script']
        if not script_path.exists():
            print(f"{colorize('❌ ERROR:', Colors.FAIL)} Script not found: {script_path}")
            return False
        
        # Check environment variables
        missing_env = []
        for env_var in stage_config.get('requires_env', []):
            if not os.environ.get(env_var):
                missing_env.append(env_var)
        
        if missing_env:
            print(f"{colorize('❌ ERROR:', Colors.FAIL)} Missing environment variables:")
            for var in missing_env:
                print(f"  • {var}")
            print(f"\n{colorize('💡 TIP:', Colors.WARNING)} Set environment variables like:")
            print(f"  export {missing_env[0]}=\"your_key_1,your_key_2\"")
            return False
        
        return True

    def check_simulation_server(self) -> bool:
        """Check if simulation server is running."""
        try:
            import requests
            response = requests.get("http://localhost:8000/", timeout=2)
            return response.status_code == 200
        except:
            return False

    def start_simulation_server(self, background: bool = True) -> bool:
        """Start the simulation server."""
        server_config = self.utilities['server']
        
        if not self.check_requirements(server_config):
            return False
        
        print(f"{colorize('🚀 Starting simulation server...', Colors.BLUE)}")
        
        script_path = server_config['directory'] / server_config['script']
        env = self.setup_environment()
        
        try:
            if background:
                # Start server in background
                self.server_process = subprocess.Popen(
                    [sys.executable, str(script_path)],
                    cwd=str(server_config['directory']),
                    env=env,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE,
                    text=True
                )
                self.running_processes.append(self.server_process)
                
                # Wait for server to start
                print("⏳ Waiting for server to start...")
                for i in range(30):  # Wait up to 30 seconds
                    if self.check_simulation_server():
                        print(f"{colorize('✅ Simulation server started successfully!', Colors.GREEN)}")
                        print(f"   Server running at: {colorize('http://localhost:8000', Colors.CYAN)}")
                        return True
                    time.sleep(1)
                    
                print(f"{colorize('❌ Server failed to start within 30 seconds', Colors.FAIL)}")
                return False
            else:
                # Run server in foreground (blocking)
                print(f"{colorize('🖥️  Running simulation server (Ctrl+C to stop)...', Colors.GREEN)}")
                process = subprocess.run(
                    [sys.executable, str(script_path)],
                    cwd=str(server_config['directory']),
                    env=env
                )
                return process.returncode == 0
                
        except Exception as e:
            print(f"{colorize('❌ Failed to start simulation server:', Colors.FAIL)} {e}")
            return False

    def run_stage(self, stage_id: str) -> bool:
        """Run a specific pipeline stage."""
        if stage_id not in self.stages:
            print(f"{colorize('❌ ERROR:', Colors.FAIL)} Unknown stage: {stage_id}")
            return False
        
        stage_config = self.stages[stage_id]
        
        print(f"\n{colorize('=' * 60, Colors.BLUE)}")
        stage_name = stage_config['name']
        print(f"{colorize(f'🔄 RUNNING: {stage_name}', Colors.BOLD)}")
        print(f"{colorize('=' * 60, Colors.BLUE)}")
        print(f"Description: {stage_config['description']}")
        print()
        
        # Check requirements
        if not self.check_requirements(stage_config):
            return False
        
        # Check if simulation server is needed and running
        if stage_config.get('requires_server', False):
            if not self.check_simulation_server():
                print(f"{colorize('⚠️  Simulation server not running. Starting it...', Colors.WARNING)}")
                if not self.start_simulation_server():
                    return False
                print()
        
        # Run the script
        script_path = stage_config['directory'] / stage_config['script']
        env = self.setup_environment()
        
        print(f"📂 Working directory: {stage_config['directory']}")
        print(f"🐍 Running: {script_path}")
        print()
        
        try:
            start_time = time.time()
            
            process = subprocess.Popen(
                [sys.executable, str(script_path)],
                cwd=str(stage_config['directory']),
                env=env,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True,
                bufsize=1,
                universal_newlines=True,
                encoding='utf-8',
                errors='replace'
            )
            
            self.running_processes.append(process)
            
            # Stream output in real-time with encoding error handling
            for line in process.stdout:
                try:
                    print(f"  {line.rstrip()}")
                except UnicodeEncodeError:
                    # Handle characters that can't be displayed in console
                    safe_line = line.encode('ascii', errors='replace').decode('ascii')
                    print(f"  {safe_line.rstrip()}")
            
            process.wait()
            execution_time = time.time() - start_time
            
            if process.returncode == 0:
                print(f"\n{colorize('✅ SUCCESS:', Colors.GREEN)} {stage_config['name']} completed")
                print(f"⏱️  Execution time: {execution_time:.2f} seconds")
                return True
            else:
                print(f"\n{colorize('❌ FAILED:', Colors.FAIL)} {stage_config['name']} failed (exit code: {process.returncode})")
                return False
                
        except KeyboardInterrupt:
            print(f"\n{colorize('⚠️  Interrupted by user', Colors.WARNING)}")
            return False
        except Exception as e:
            print(f"\n{colorize('❌ ERROR:', Colors.FAIL)} {e}")
            return False
        finally:
            if process in self.running_processes:
                self.running_processes.remove(process)

    def run_utility(self, util_id: str) -> bool:
        """Run a utility command."""
        if util_id not in self.utilities:
            print(f"{colorize('❌ ERROR:', Colors.FAIL)} Unknown utility: {util_id}")
            return False
        
        util_config = self.utilities[util_id]
        
        # Special handling for server
        if util_config.get('is_server', False):
            return self.start_simulation_server(background=False)
        
        print(f"\n{colorize('=' * 60, Colors.BLUE)}")
        util_name = util_config['name']
        print(f"{colorize(f'⚙️  RUNNING: {util_name}', Colors.BOLD)}")
        print(f"{colorize('=' * 60, Colors.BLUE)}")
        print(f"Description: {util_config['description']}")
        print()
        
        # Check requirements
        if not self.check_requirements(util_config):
            return False
        
        # Run the script
        script_path = util_config['directory'] / util_config['script']
        env = self.setup_environment()
        
        print(f"📂 Working directory: {util_config['directory']}")
        print(f"🐍 Running: {script_path}")
        print()
        
        try:
            process = subprocess.Popen(
                [sys.executable, str(script_path)],
                cwd=str(util_config['directory']),
                env=env,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True,
                bufsize=1,
                universal_newlines=True,
                encoding='utf-8',
                errors='replace'
            )
            
            self.running_processes.append(process)
            
            # Stream output in real-time with encoding error handling
            for line in process.stdout:
                try:
                    print(f"  {line.rstrip()}")
                except UnicodeEncodeError:
                    # Handle characters that can't be displayed in console
                    safe_line = line.encode('ascii', errors='replace').decode('ascii')
                    print(f"  {safe_line.rstrip()}")
            
            process.wait()
            
            if process.returncode == 0:
                print(f"\n{colorize('✅ SUCCESS:', Colors.GREEN)} {util_config['name']} completed")
                return True
            else:
                print(f"\n{colorize('❌ FAILED:', Colors.FAIL)} {util_config['name']} failed")
                return False
                
        except KeyboardInterrupt:
            print(f"\n{colorize('⚠️  Interrupted by user', Colors.WARNING)}")
            return False
        except Exception as e:
            print(f"\n{colorize('❌ ERROR:', Colors.FAIL)} {e}")
            return False
        finally:
            if process in self.running_processes:
                self.running_processes.remove(process)

    def run_full_pipeline(self) -> bool:
        """Run the complete pipeline from start to finish."""
        print(f"\n{colorize('🚀 STARTING FULL PIPELINE', Colors.BOLD)}")
        print(f"{colorize('=' * 60, Colors.BLUE)}")
        
        # Check if simulation server is running, start if needed
        if not self.check_simulation_server():
            print(f"{colorize('📡 Starting simulation server...', Colors.BLUE)}")
            if not self.start_simulation_server():
                print(f"{colorize('❌ Failed to start simulation server. Pipeline aborted.', Colors.FAIL)}")
                return False
            print()
        
        # Run stages in sequence
        stage_order = ['pdfs', 'strategies', 'ai-alphas', 'simulate']
        success_count = 0
        
        for i, stage_id in enumerate(stage_order, 1):
            print(f"\n{colorize(f'📝 STAGE {i}/{len(stage_order)}:', Colors.HEADER)}")
            
            if self.run_stage(stage_id):
                success_count += 1
                print(f"{colorize(f'✅ Stage {i} completed successfully!', Colors.GREEN)}")
            else:
                print(f"{colorize(f'❌ Stage {i} failed! Pipeline stopped.', Colors.FAIL)}")
                break
            
            # Brief pause between stages
            if i < len(stage_order):
                print(f"\n{colorize('⏳ Preparing next stage...', Colors.CYAN)}")
                time.sleep(2)
        
        print(f"\n{colorize('=' * 60, Colors.BLUE)}")
        if success_count == len(stage_order):
            print(f"{colorize('🎉 PIPELINE COMPLETED SUCCESSFULLY!', Colors.GREEN)}")
            print(f"✅ All {len(stage_order)} stages completed")
            print(f"📊 Results available in: {self.project_root / 'outputs'}")
            return True
        else:
            print(f"{colorize('❌ PIPELINE FAILED', Colors.FAIL)}")
            print(f"✅ {success_count}/{len(stage_order)} stages completed")
            return False

    def check_environment_status(self):
        """Check and display environment status."""
        print(f"\n{colorize('🔍 ENVIRONMENT CHECK', Colors.BOLD)}")
        print(f"{colorize('=' * 60, Colors.BLUE)}")
        
        # Python version
        python_version = sys.version_info
        print(f"🐍 Python version: {python_version.major}.{python_version.minor}.{python_version.micro}")
        
        # Check directories
        print(f"\n📁 Directory structure:")
        directories = [
            ("Project root", self.project_root),
            ("Source code", self.src_dir),
            ("Alpha Generator", self.alpha_generator_dir),
            ("Simulation", self.simulation_dir),
            ("Data", self.data_dir),
            ("Config", self.config_dir),
            ("Tests", self.tests_dir),
        ]
        
        for name, path in directories:
            status = "✅" if path.exists() else "❌"
            print(f"  {status} {name}: {path}")
        
        # Check API keys
        print(f"\n🔑 Environment variables:")
        all_env_vars = set()
        for stage in {**self.stages, **self.utilities}.values():
            all_env_vars.update(stage.get('requires_env', []))
        
        for env_var in sorted(all_env_vars):
            value = os.environ.get(env_var)
            if value:
                # Show only first 8 chars for security
                display_value = f"{value[:8]}..." if len(value) > 8 else value
                print(f"  ✅ {env_var}: {display_value}")
            else:
                print(f"  ❌ {env_var}: Not set")
        
        # Check key scripts
        print(f"\n📜 Pipeline scripts:")
        for stage_id, stage in self.stages.items():
            script_path = stage['directory'] / stage['script']
            status = "✅" if script_path.exists() else "❌"
            print(f"  {status} {stage_id}: {script_path}")
        
        # Check utilities
        print(f"\n⚙️  Utility scripts:")
        for util_id, util in self.utilities.items():
            script_path = util['directory'] / util['script']
            status = "✅" if script_path.exists() else "❌"
            print(f"  {status} {util_id}: {script_path}")
        
        # Check simulation server
        print(f"\n🖥️  Simulation server:")
        if self.check_simulation_server():
            print(f"  ✅ Server running at http://localhost:8000")
        else:
            print(f"  ❌ Server not running")
        
        print()

def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(
        description="Brainiac Pipeline Runner - Automated quantitative alpha generation",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python run_brainiac.py all              # Run complete pipeline (PDFs → Strategies → AI Alphas → Simulation)
  python run_brainiac.py pdfs             # Process research PDFs only
  python run_brainiac.py strategies       # Process strategies only  
  python run_brainiac.py ai-alphas        # Generate AI alphas only
  python run_brainiac.py simulate         # Send to simulation only
  python run_brainiac.py alphagen         # Run AlphaGen enhanced alpha generation
  python run_brainiac.py alphagen-continue # Continue AlphaGen improvement with real data
  python run_brainiac.py ai-cli           # Interactive AI alpha generation CLI
  python run_brainiac.py advanced-ai      # Advanced AI alpha engine demo
  python run_brainiac.py server           # Start simulation server
  python run_brainiac.py watchdog         # Run automated monitoring
  python run_brainiac.py test-ai          # Test AI alpha generation system
  python run_brainiac.py config-sim       # Run configuration-based simulation
  python run_brainiac.py check            # Check environment and dependencies
  python run_brainiac.py help             # Show comprehensive help
        """
    )
    
    parser.add_argument(
        'command',
        nargs='?',
        default='help',
        help='Command to run: all, pdfs, strategies, ai-alphas, simulate, alphagen, alphagen-continue, ai-cli, advanced-ai, server, watchdog, test, test-ai, test-robust, config-sim, check, help'
    )
    
    args = parser.parse_args()
    
    # Create pipeline instance
    pipeline = BrainiacPipeline()
    
    # Handle commands
    if args.command == 'help':
        pipeline.print_banner()
        pipeline.print_usage_instructions()
        return 0
    
    elif args.command == 'check':
        pipeline.print_banner()
        pipeline.check_environment_status()
        return 0
    
    elif args.command == 'all':
        pipeline.print_banner()
        success = pipeline.run_full_pipeline()
        return 0 if success else 1
    
    elif args.command in pipeline.stages:
        pipeline.print_banner()
        success = pipeline.run_stage(args.command)
        return 0 if success else 1
    
    elif args.command in pipeline.utilities:
        pipeline.print_banner()
        success = pipeline.run_utility(args.command)
        return 0 if success else 1
    
    else:
        print(f"{colorize('❌ ERROR:', Colors.FAIL)} Unknown command: {args.command}")
        print(f"Run '{colorize('python run_brainiac.py help', Colors.GREEN)}' for usage instructions.")
        return 1

if __name__ == "__main__":
    sys.exit(main())