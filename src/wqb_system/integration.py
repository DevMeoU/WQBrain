#!/usr/bin/env python3
"""
WorldQuant BRAIN Integration Module for Brainiac Alpha Generation System.

This module integrates the WQB system with Brainiac's existing alpha generation
workflow, providing enhanced operator whitelisting and validation.
"""

import sys
import asyncio
import json
import logging
from pathlib import Path
from typing import Dict, List, Any, Optional, Tuple

# Standardized path setup
from utils.path_setup import standard_setup
standard_setup()

# Import Brainiac components
from alpha_generator.engines.alpha_generation_engine import AlphaGenerationEngine
from wqb_system.config import WQBConfig
from wqb_system.logger import setup_wqb_logging, get_wqb_logger


class BrainiacWQBIntegration:
    """Integration layer between Brainiac and WorldQuant BRAIN system."""
    
    def __init__(self, config_file: Optional[str] = None):
        """Initialize the WQB integration."""
        self.config = WQBConfig(config_file)
        self.logger = setup_wqb_logging(self.config.get_logging_config())
        
        # Initialize enhanced alpha generation system with WQB
        self.alpha_system = AlphaGenerationEngine(
            use_dynamic_whitelist=self.config.get('wqb.use_dynamic_whitelist', True)
        )
        
        self.logger.info("Brainiac-WQB Integration initialized")
    
    async def generate_enhanced_alphas(
        self, 
        n_alphas: int = 50, 
        region: str = "USA",
        themes: Optional[List[str]] = None
    ) -> List[Dict[str, Any]]:
        """Generate alphas using enhanced WQB system within Brainiac workflow."""
        
        self.logger.info(f"Starting enhanced alpha generation: {n_alphas} alphas, region: {region}")
        
        if themes is None:
            themes = self.config.get('generation.themes', 
                                   ["momentum", "mean_reversion", "volatility", "volume", "value"])
        
        try:
            # Generate alphas using WQB integration
            alphas = []
            batch_size = self.config.get('generation.batch_size', 10)
            
            for i in range(0, n_alphas, batch_size):
                batch_count = min(batch_size, n_alphas - i)
                
                self.logger.info(f"Generating batch {i//batch_size + 1}: {batch_count} alphas")
                
                # Generate batch with random theme selection
                import random
                batch_theme = random.choice(themes)
                
                batch_alphas = await self._generate_alpha_batch(
                    batch_count, region, batch_theme
                )
                
                alphas.extend(batch_alphas)
                self.logger.info(f"Generated {len(batch_alphas)} alphas in batch")
            
            # Validate and enhance alphas
            validated_alphas = await self._validate_and_enhance_alphas(alphas)
            
            # Save results in Brainiac's format
            await self._save_brainiac_results(validated_alphas, region)
            
            self.logger.info(f"Enhanced alpha generation completed: {len(validated_alphas)} valid alphas")
            return validated_alphas
            
        except Exception as e:
            self.logger.error(f"Enhanced alpha generation failed: {e}")
            raise
    
    async def _generate_alpha_batch(
        self, 
        count: int, 
        region: str, 
        theme: str
    ) -> List[Dict[str, Any]]:
        """Generate a batch of alphas with specified theme."""
        
        try:
            # Use the existing Brainiac alpha generation system with WQB enhancement
            alphas = self.alpha_system.generate_worldquant_alphas(
                n_strategies=count,
                region=region,
                theme=theme
            )
            
            return alphas
            
        except Exception as e:
            self.logger.error(f"Alpha batch generation failed: {e}")
            return []
    
    async def _validate_and_enhance_alphas(
        self, 
        alphas: List[Dict[str, Any]]
    ) -> List[Dict[str, Any]]:
        """Validate and enhance alphas with WQB system."""
        
        validated = []
        
        for alpha in alphas:
            try:
                # Enhanced validation using WQB whitelist
                validation = self.alpha_system._validate_worldquant_expression(
                    alpha.get('fast_expression', '')
                )
                
                # Add WQB validation metadata
                alpha['metadata']['wqb_validation'] = validation
                alpha['metadata']['whitelist_source'] = validation.get('whitelist_source', 'unknown')
                alpha['metadata']['operators_available'] = len(self.alpha_system.get_worldquant_whitelist())
                
                # Only include valid alphas
                if validation.get('syntax_ok', False):
                    validated.append(alpha)
                    
            except Exception as e:
                self.logger.warning(f"Alpha validation failed: {e}")
                continue
        
        self.logger.info(f"Validation completed: {len(validated)}/{len(alphas)} alphas valid")
        return validated
    
    async def _save_brainiac_results(
        self, 
        alphas: List[Dict[str, Any]], 
        region: str
    ):
        """Save results in Brainiac's expected format and locations."""
        
        from datetime import datetime
        
        # Save to Brainiac's alpha generation directory
        project_root = Path(__file__).parents[2]
        alpha_dir = project_root / "src" / "alpha_generator" / "generated_strategies"
        alpha_dir.mkdir(parents=True, exist_ok=True)
        
        timestamp = int(datetime.now().timestamp())
        output_file = alpha_dir / f"wqb_enhanced_alphas_{timestamp}.json"
        
        # Format for Brainiac compatibility
        brainiac_format = {
            "generation_method": "wqb_enhanced",
            "timestamp": timestamp,
            "region": region,
            "total_generated": len(alphas),
            "wqb_integration": True,
            "strategies": alphas
        }
        
        with open(output_file, 'w') as f:
            json.dump(brainiac_format, f, indent=2, default=str)
        
        # Also save to processed data directory
        processed_dir = project_root / "data" / "processed" / "alphas"
        processed_dir.mkdir(parents=True, exist_ok=True)
        
        processed_file = processed_dir / f"wqb_enhanced_{timestamp}.json"
        with open(processed_file, 'w') as f:
            json.dump(brainiac_format, f, indent=2, default=str)
        
        self.logger.info(f"Results saved to: {output_file} and {processed_file}")
    
    def get_dynamic_operators(self) -> List[str]:
        """Get the current dynamic operators from WQB."""
        try:
            whitelist = self.alpha_system.get_worldquant_whitelist()
            return sorted(list(whitelist))
        except Exception as e:
            self.logger.error(f"Failed to get dynamic operators: {e}")
            return []
    
    def get_integration_status(self) -> Dict[str, Any]:
        """Get current integration status."""
        return {
            "wqb_available": self.alpha_system.use_dynamic_whitelist,
            "operators_count": len(self.get_dynamic_operators()),
            "whitelist_source": "dynamic" if self.alpha_system.use_dynamic_whitelist else "static",
            "config_loaded": bool(self.config.config_data),
            "brainiac_integration": True
        }


async def integrate_wqb_with_brainiac(
    n_alphas: int = 50,
    region: str = "USA", 
    config_file: Optional[str] = None
) -> Dict[str, Any]:
    """
    Main integration function to generate alphas using WQB system within Brainiac.
    
    This function can be called from Brainiac's existing workflow to enhance
    alpha generation with WorldQuant BRAIN integration.
    """
    
    integration = BrainiacWQBIntegration(config_file)
    
    try:
        alphas = await integration.generate_enhanced_alphas(n_alphas, region)
        
        status = integration.get_integration_status()
        
        return {
            "success": True,
            "alphas_generated": len(alphas),
            "alphas": alphas,
            "integration_status": status,
            "message": f"Successfully generated {len(alphas)} WQB-enhanced alphas"
        }
        
    except Exception as e:
        return {
            "success": False,
            "error": str(e),
            "alphas_generated": 0,
            "alphas": [],
            "message": f"WQB integration failed: {e}"
        }


if __name__ == "__main__":
    """CLI interface for WQB integration."""
    import argparse
    
    parser = argparse.ArgumentParser(description="Brainiac-WQB Integration")
    parser.add_argument('--n-alphas', type=int, default=20, help='Number of alphas to generate')
    parser.add_argument('--region', default='USA', help='Region for generation')
    parser.add_argument('--config', help='Configuration file path')
    parser.add_argument('--status', action='store_true', help='Show integration status')
    
    args = parser.parse_args()
    
    async def main():
        integration = BrainiacWQBIntegration(args.config)
        
        if args.status:
            status = integration.get_integration_status()
            print(json.dumps(status, indent=2))
            return
        
        print(f"🚀 Generating {args.n_alphas} alphas with WQB integration...")
        result = await integrate_wqb_with_brainiac(
            args.n_alphas, 
            args.region, 
            args.config
        )
        
        if result['success']:
            print(f"✅ {result['message']}")
            print(f"📊 Integration Status: {result['integration_status']}")
        else:
            print(f"❌ {result['message']}")
    
    # Set up event loop for Windows
    if sys.platform == 'win32':
        asyncio.set_event_loop_policy(asyncio.WindowsProactorEventLoopPolicy())
    
    asyncio.run(main())