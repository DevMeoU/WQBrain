#!/usr/bin/env python3
"""
Configuration management for WorldQuant BRAIN Alpha Generation System within Brainiac.

This module provides configuration loading and validation for the WQB system
integrated into the Brainiac project structure.
"""

import json
import os
import logging
from pathlib import Path
from typing import Dict, Any, Optional
from dotenv import load_dotenv


class WQBConfig:
    """Configuration manager for WorldQuant BRAIN system within Brainiac."""
    
    def __init__(self, config_file: Optional[str] = None):
        """Initialize configuration manager."""
        # Load from Brainiac's config directory by default
        if config_file is None:
            project_root = Path(__file__).parent.parent.parent.parent
            config_file = project_root / "config" / "wqb_system_config.json"
        
        self.config_file = Path(config_file)
        self.config_data = {}
        self.logger = logging.getLogger(__name__)
        
        # Load environment variables from Brainiac's config
        env_file = self.config_file.parent / ".env"
        if env_file.exists():
            load_dotenv(env_file)
        
        self._load_config()
    
    def _load_config(self):
        """Load configuration from JSON file and environment variables."""
        # Load JSON config if it exists
        if self.config_file.exists():
            try:
                with open(self.config_file, 'r') as f:
                    self.config_data = json.load(f)
                self.logger.info(f"Loaded config from {self.config_file}")
            except Exception as e:
                self.logger.warning(f"Could not load config file {self.config_file}: {e}")
                self.config_data = {}
        else:
            self.logger.info("Config file not found, using defaults and environment variables")
            self.config_data = {}
        
        # Override with environment variables
        self._load_env_overrides()
    
    def _load_env_overrides(self):
        """Load configuration overrides from environment variables."""
        env_mappings = {
            'WQB_EMAIL': ['wqb', 'email'],
            'WQB_PASSWORD': ['wqb', 'password'],
            'WQB_USE_DYNAMIC_WHITELIST': ['wqb', 'use_dynamic_whitelist'],
            'OPENAI_API_KEY': ['openai', 'api_key'],
            'OPENAI_MODEL': ['openai', 'model'],
            'LOG_LEVEL': ['logging', 'level'],
            'LOG_FILE': ['logging', 'file'],
        }
        
        for env_var, config_path in env_mappings.items():
            env_value = os.getenv(env_var)
            if env_value:
                self._set_nested_config(config_path, env_value)
    
    def _set_nested_config(self, path: list, value: str):
        """Set nested configuration value."""
        current = self.config_data
        for key in path[:-1]:
            if key not in current:
                current[key] = {}
            current = current[key]
        
        # Convert string values to appropriate types
        if isinstance(value, str):
            if value.lower() in ('true', 'false'):
                value = value.lower() == 'true'
            elif value.isdigit():
                value = int(value)
            elif value.replace('.', '').isdigit():
                value = float(value)
        
        current[path[-1]] = value
    
    def get(self, key: str, default: Any = None) -> Any:
        """Get configuration value by dot-separated key."""
        keys = key.split('.')
        current = self.config_data
        
        for k in keys:
            if isinstance(current, dict) and k in current:
                current = current[k]
            else:
                return default
        
        return current
    
    def get_wqb_credentials(self) -> tuple:
        """Get WQB credentials as tuple (email, password)."""
        email = self.get('wqb.email', os.getenv('WQB_EMAIL'))
        password = self.get('wqb.password', os.getenv('WQB_PASSWORD'))
        
        if not email or not password:
            raise ValueError("WQB credentials not found in config or environment")
        
        return (email, password)
    
    def get_openai_config(self) -> dict:
        """Get OpenAI configuration."""
        return {
            'api_key': self.get('openai.api_key', os.getenv('OPENAI_API_KEY')),
            'model': self.get('openai.model', 'gpt-4'),
            'max_tokens': self.get('openai.max_tokens', 2000),
            'temperature': self.get('openai.temperature', 0.7)
        }
    
    def get_logging_config(self) -> dict:
        """Get logging configuration."""
        # Use Brainiac's logging directory structure
        project_root = Path(__file__).parent.parent.parent.parent
        log_dir = project_root / "logs" / "application"
        log_dir.mkdir(parents=True, exist_ok=True)
        
        return {
            'level': self.get('logging.level', 'INFO'),
            'file': log_dir / self.get('logging.file', 'wqb_system.log'),
            'max_size_mb': self.get('logging.max_size_mb', 10),
            'backup_count': self.get('logging.backup_count', 5)
        }
    
    def create_sample_config(self):
        """Create a sample configuration file."""
        sample_config = {
            "wqb": {
                "email": "your_email@example.com",
                "password": "your_password", 
                "use_dynamic_whitelist": True,
                "cache_operators": True,
                "cache_ttl": 3600
            },
            "openai": {
                "api_key": "your_openai_api_key",
                "model": "gpt-4",
                "max_tokens": 2000,
                "temperature": 0.7
            },
            "generation": {
                "batch_size": 10,
                "max_retries": 3,
                "timeout": 300,
                "themes": ["momentum", "mean_reversion", "volatility", "volume", "value"]
            },
            "backtesting": {
                "default_lookback": 252,
                "min_sharpe": 0.5,
                "max_turnover": 2.0,
                "concurrent_limit": 5,
                "timeout": 600
            },
            "filtering": {
                "similarity_threshold": 0.85,
                "min_fitness": 0.1,
                "remove_duplicates": True,
                "validate_syntax": True
            },
            "logging": {
                "level": "INFO",
                "file": "wqb_system.log",
                "max_size_mb": 10,
                "backup_count": 5
            }
        }
        
        config_file = self.config_file.parent / "wqb_system_config_sample.json"
        with open(config_file, 'w') as f:
            json.dump(sample_config, f, indent=2)
        
        print(f"Sample configuration created: {config_file}")
        return config_file


# Alias for backward compatibility with the main system
Config = WQBConfig