#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Configuration-Based Strategy Simulation Module

This module implements configuration-driven strategy retrieval and simulation
for the Brainiac quantitative alpha generation platform.

Author: Brainiac Development Team
Version: 2.0.0
"""

import json
import sqlite3
import os
import sys
from pathlib import Path
from typing import Dict, List, Any, Optional
import requests
from datetime import datetime

# Add the src directory to Python path for imports
project_root = Path(__file__).parent.parent.parent.parent
src_dir = project_root / "src"
sys.path.insert(0, str(src_dir))

from alpha_generator.utils.logger import get_logger

logger = get_logger(__name__)

class ConfigStrategyRunner:
    """
    Configuration-based strategy simulation runner.
    
    Reads configuration parameters, finds matching strategies,
    and runs simulations using the Brainiac platform.
    """
    
    def __init__(self, db_path: Optional[str] = None, api_base_url: str = "http://localhost:8000"):
        """
        Initialize the configuration strategy runner.
        
        Args:
            db_path: Path to SQLite database with alpha results
            api_base_url: Base URL for the simulation API
        """
        self.api_base_url = api_base_url
        
        # Default database path
        if db_path is None:
            project_root = Path(__file__).parent.parent.parent.parent
            self.db_path = project_root / "src" / "simulation" / "alphas" / "alpha_results.db"
        else:
            self.db_path = Path(db_path)
            
        logger.info(f"ConfigStrategyRunner initialized with database: {self.db_path}")
    
    def generate_config_template(self) -> str:
        """Generate configuration template for strategy simulation."""
        template = """You are a financial AI assistant.  
Your task is to search for investment strategies and run simulations based on parameters stored in a configuration file.

[CONFIGURATION FILE CONTENT]
Region: {region_from_config}
Instrument Type: {instrument_type}
Universe: {universe}
Delay: {delay}
Neutralization: {neutralization}
Decay: {decay}
Truncation: {truncation}
Pasteurization: {pasteurization}
Unit Handling: {unit_handling}
NaN Handling: {nan_handling}
Test Period: {test_period}
[CONFIGURATION FILE CONTENT]

Instructions:
1. **Read** all parameters from the configuration file.
2. **Identify and retrieve** any strategies in the database that match these parameters.
3. **Simulate** each retrieved strategy using exactly these configuration settings.
4. **Output** simulation results in JSON format containing:
   - Strategy Name
   - Region Code (ISO Alpha‑3)
   - Configuration Used
   - Key Simulation Metrics (e.g., Sharpe ratio, annualized return, drawdown)
5. If no matching strategies are found, output:  
{"result": "No strategies match the given configuration"}  
6. Do not include explanations or reasoning — only return the final structured data."""
        
        return template.strip()
    
    def parse_config_file(self, config_path: str) -> Dict[str, Any]:
        """
        Parse configuration file for strategy parameters.
        
        Args:
            config_path: Path to configuration file
            
        Returns:
            Dictionary of configuration parameters
        """
        try:
            config_file = Path(config_path)
            
            if config_file.suffix.lower() == '.json':
                # JSON configuration file
                with open(config_file, 'r', encoding='utf-8') as f:
                    config = json.load(f)
            else:
                # Plain text configuration file
                config = {}
                with open(config_file, 'r', encoding='utf-8') as f:
                    for line in f:
                        line = line.strip()
                        if ':' in line and not line.startswith('#'):
                            key, value = line.split(':', 1)
                            config[key.strip()] = value.strip()
            
            # Normalize configuration keys
            normalized_config = {}
            for key, value in config.items():
                normalized_key = key.lower().replace(' ', '_')
                normalized_config[normalized_key] = value
            
            logger.info(f"Parsed configuration from {config_path}: {normalized_config}")
            return normalized_config
            
        except Exception as e:
            logger.error(f"Failed to parse configuration file {config_path}: {e}")
            raise
    
    def _get_database_schema(self, cursor) -> Dict[str, List[str]]:
        """
        Get database schema information to understand available columns.
        
        Args:
            cursor: SQLite cursor
            
        Returns:
            Dictionary with table names and their columns
        """
        try:
            # Get table names
            cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
            tables = cursor.fetchall()
            
            schema = {}
            for table in tables:
                table_name = table[0]
                # Get column information for each table
                cursor.execute(f"PRAGMA table_info({table_name});")
                columns = [row[1] for row in cursor.fetchall()]  # Column names are in index 1
                schema[table_name] = columns
                
            logger.info(f"Database schema detected: {schema}")
            return schema
            
        except Exception as e:
            logger.error(f"Failed to get database schema: {e}")
            return {}
    
    def _validate_table_columns(self, cursor, table_name: str, required_columns: List[str]) -> Dict[str, bool]:
        """
        Validate which columns exist in the specified table.
        
        Args:
            cursor: SQLite cursor
            table_name: Name of the table to check
            required_columns: List of column names to validate
            
        Returns:
            Dictionary mapping column names to existence (True/False)
        """
        try:
            cursor.execute(f"PRAGMA table_info({table_name});")
            existing_columns = [row[1] for row in cursor.fetchall()]
            
            column_status = {}
            for col in required_columns:
                column_status[col] = col in existing_columns
                
            missing_columns = [col for col, exists in column_status.items() if not exists]
            if missing_columns:
                logger.warning(f"Missing columns in table '{table_name}': {missing_columns}")
            
            existing_found = [col for col, exists in column_status.items() if exists]
            logger.info(f"Available columns in table '{table_name}': {existing_found}")
            
            return column_status
            
        except Exception as e:
            logger.error(f"Failed to validate table columns: {e}")
            return {col: False for col in required_columns}
    
    def find_matching_strategies(self, config: Dict[str, Any]) -> List[Dict[str, Any]]:
        """
        Find strategies in database matching the configuration parameters.
        Enhanced with robust schema detection and fallback handling.
        
        Args:
            config: Configuration parameters
            
        Returns:
            List of matching strategy records
        """
        if not self.db_path.exists():
            logger.warning(f"Database not found at {self.db_path}")
            return []
        
        try:
            conn = sqlite3.connect(str(self.db_path))
            conn.row_factory = sqlite3.Row  # Enable column access by name
            cursor = conn.cursor()
            
            # Get database schema
            schema = self._get_database_schema(cursor)
            
            # Determine the main table name
            main_table = None
            if 'alpha_results' in schema:
                main_table = 'alpha_results'
            elif len(schema) == 1:
                main_table = list(schema.keys())[0]
                logger.info(f"Using single available table: {main_table}")
            else:
                # Look for a table with alpha-related columns
                for table_name, columns in schema.items():
                    if any(col in columns for col in ['alpha_id', 'expression', 'region']):
                        main_table = table_name
                        logger.info(f"Selected table based on alpha columns: {main_table}")
                        break
            
            if not main_table:
                logger.error("No suitable table found in database")
                conn.close()
                return []
            
            # Validate available columns
            potential_columns = ['region', 'universe', 'delay', 'neutralization', 'decay', 'truncation', 'date', 'alpha_id', 'expression']
            column_status = self._validate_table_columns(cursor, main_table, potential_columns)
            
            # Build dynamic query based on available config parameters AND database columns
            conditions = []
            params = []
            
            # Map config keys to database columns (only if they exist)
            column_mapping = {
                'region': 'region',
                'universe': 'universe', 
                'delay': 'delay',
                'neutralization': 'neutralization',
                'decay': 'decay',
                'truncation': 'truncation'
            }
            
            # Only add conditions for columns that exist in both config and database
            for config_key, db_column in column_mapping.items():
                if config_key in config and column_status.get(db_column, False):
                    conditions.append(f"{db_column} = ?")
                    params.append(config[config_key])
                    logger.debug(f"Added filter condition: {db_column} = {config[config_key]}")
                elif config_key in config:
                    logger.warning(f"Config parameter '{config_key}' specified but column '{db_column}' not found in database")
            
            # Build the query with appropriate ORDER BY clause
            if not conditions:
                # No specific criteria, return strategies with proper ordering
                if column_status.get('date', False):
                    query = f"SELECT * FROM {main_table} ORDER BY date DESC LIMIT 10"
                    logger.info("Using date-based ordering for recent strategies")
                else:
                    # Fallback ordering - use rowid or first available column
                    if column_status.get('alpha_id', False):
                        query = f"SELECT * FROM {main_table} ORDER BY alpha_id LIMIT 10"
                        logger.info("Using alpha_id ordering (date column not available)")
                    else:
                        query = f"SELECT * FROM {main_table} ORDER BY rowid LIMIT 10"
                        logger.info("Using rowid ordering (no date or alpha_id columns available)")
                
                logger.info(f"Executing query without filters: {query}")
                cursor.execute(query)
                
            else:
                where_clause = " AND ".join(conditions)
                
                # Choose appropriate ordering
                if column_status.get('date', False):
                    order_by = "ORDER BY date DESC"
                    logger.info("Using date-based ordering for filtered results")
                elif column_status.get('alpha_id', False):
                    order_by = "ORDER BY alpha_id"
                    logger.info("Using alpha_id ordering for filtered results (no date column)")
                else:
                    order_by = "ORDER BY rowid"
                    logger.info("Using rowid ordering for filtered results (no date or alpha_id columns)")
                
                query = f"SELECT * FROM {main_table} WHERE {where_clause} {order_by}"
                logger.info(f"Executing filtered query: {query} with params: {params}")
                cursor.execute(query, params)
            
            strategies = [dict(row) for row in cursor.fetchall()]
            conn.close()
            
            logger.info(f"Successfully found {len(strategies)} matching strategies from table '{main_table}'")
            
            # Log sample strategy for debugging
            if strategies:
                sample_keys = list(strategies[0].keys())
                logger.debug(f"Sample strategy fields: {sample_keys}")
            
            return strategies
            
        except sqlite3.Error as e:
            logger.error(f"SQLite database error: {e}")
            return []
        except Exception as e:
            logger.error(f"Database query failed: {e}")
            return []
    
    def simulate_strategy(self, strategy: Dict[str, Any], config: Dict[str, Any]) -> Dict[str, Any]:
        """
        Simulate a single strategy with given configuration.
        
        Args:
            strategy: Strategy record from database
            config: Configuration parameters
            
        Returns:
            Simulation results
        """
        try:
            # Prepare simulation payload to match Alpha schema
            simulation_payload = {
                "code": strategy.get("expression", strategy.get("alpha_code", "")),  # Use expression or alpha_code as code
                "delay": int(config.get("delay", strategy.get("delay", 1))),
                "universe": config.get("universe", strategy.get("universe", "TOP3000")),
                "truncation": float(config.get("truncation", strategy.get("truncation", 0.1))),
                "region": config.get("region", strategy.get("region", "USA")),
                "decay": int(config.get("decay", strategy.get("decay", 6))),  # Convert to int
                "neutralization": config.get("neutralization", strategy.get("neutralization", "SUBINDUSTRY")).upper(),
                "pasteurization": "ON",  # Use proper enum value
                "nanHandling": "OFF"  # Use proper enum value
            }
            
            # Check if simulation API is available
            try:
                response = requests.get(f"{self.api_base_url}/", timeout=5)
                if response.status_code != 200:
                    raise ConnectionError("Simulation API not responding")
            except requests.exceptions.RequestException:
                logger.warning("Simulation API not available, returning mock results")
                return self._generate_mock_results(strategy, simulation_payload)
            
            # Submit to simulation API
            response = requests.post(
                f"{self.api_base_url}/add_alphas",
                json=[simulation_payload],
                timeout=30
            )
            
            if response.status_code == 200:
                # For now, return the configuration used (real results would come from BRAIN platform)
                return {
                    "strategy_name": strategy.get("alpha_id", strategy.get("id", "unknown")),
                    "region_code": simulation_payload["region"],
                    "configuration_used": simulation_payload,
                    "simulation_metrics": {
                        "status": "submitted",
                        "sharpe_ratio": "pending",
                        "annualized_return": "pending",
                        "max_drawdown": "pending",
                        "submission_time": datetime.now().isoformat()
                    }
                }
            else:
                logger.error(f"Simulation API error: {response.status_code}")
                return self._generate_mock_results(strategy, simulation_payload)
                
        except Exception as e:
            logger.error(f"Simulation failed for strategy {strategy.get('alpha_id', 'unknown')}: {e}")
            return self._generate_mock_results(strategy, simulation_payload)
    
    def _generate_mock_results(self, strategy: Dict[str, Any], config: Dict[str, Any]) -> Dict[str, Any]:
        """Generate mock simulation results for testing purposes."""
        import random
        
        return {
            "strategy_name": strategy.get("alpha_id", strategy.get("id", "unknown")),
            "region_code": config["region"],
            "configuration_used": config,
            "simulation_metrics": {
                "status": "mock_simulation",
                "sharpe_ratio": round(random.uniform(0.5, 2.5), 3),
                "annualized_return": round(random.uniform(0.05, 0.25), 3),
                "max_drawdown": round(random.uniform(-0.15, -0.05), 3),
                "win_rate": round(random.uniform(0.45, 0.65), 3),
                "avg_holding_period": round(random.uniform(5, 30), 1)
            }
        }
    
    def run_config_simulation(self, config_path: str) -> Dict[str, Any]:
        """
        Main method to run configuration-based strategy simulation.
        
        Args:
            config_path: Path to configuration file
            
        Returns:
            Simulation results in JSON format
        """
        try:
            # Parse configuration
            config = self.parse_config_file(config_path)
            
            # Find matching strategies
            strategies = self.find_matching_strategies(config)
            
            if not strategies:
                return {"result": "No strategies match the given configuration"}
            
            # Simulate each strategy
            results = []
            for strategy in strategies:
                result = self.simulate_strategy(strategy, config)
                results.append(result)
            
            return {
                "configuration_file": config_path,
                "total_strategies_found": len(strategies),
                "simulation_results": results,
                "execution_time": datetime.now().isoformat()
            }
            
        except Exception as e:
            logger.error(f"Configuration simulation failed: {e}")
            return {
                "error": f"Simulation failed: {str(e)}",
                "configuration_file": config_path
            }


def main():
    """Command-line interface for configuration-based strategy simulation."""
    import argparse
    
    parser = argparse.ArgumentParser(description="Configuration-based Strategy Simulation")
    parser.add_argument("config_file", help="Path to configuration file")
    parser.add_argument("--output", "-o", help="Output file for results (optional)")
    parser.add_argument("--db-path", help="Path to alpha results database (optional)")
    parser.add_argument("--api-url", default="http://localhost:8000", 
                       help="Simulation API base URL (default: http://localhost:8000)")
    
    args = parser.parse_args()
    
    # Initialize runner
    runner = ConfigStrategyRunner(db_path=args.db_path, api_base_url=args.api_url)
    
    # Run simulation
    results = runner.run_config_simulation(args.config_file)
    
    # Output results
    if args.output:
        with open(args.output, 'w', encoding='utf-8') as f:
            json.dump(results, f, indent=2, ensure_ascii=False)
        print(f"Results saved to {args.output}")
    else:
        print(json.dumps(results, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()