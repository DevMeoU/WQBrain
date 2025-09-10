"""
Alpha Generation Engines Module

This module contains the core engines for generating quantitative trading alphas
using artificial intelligence and financial concepts.

Components:
- alpha_generation_engine: Main AI-driven alpha generation engine
- enhanced_alpha_engine: Advanced alpha generation with sophisticated concepts
- improved_alpha_engine: Performance-optimized alpha generation engine

Features:
- AI-driven alpha creation
- Financial concept integration
- WorldQuant BRAIN compatibility
- Hybridization strategies
- Dynamic operator whitelisting
- Performance optimization for Sharpe, Fitness, and Turnover metrics
"""

from .alpha_generation_engine import AlphaGenerationEngine
from .enhanced_alpha_engine import EnhancedAlphaEngine
from .improved_alpha_engine import ImprovedAlphaEngine, generate_performance_optimized_alphas

__version__ = "2.1.0"
__author__ = "Brainiac Development Team"

__all__ = [
    "AlphaGenerationEngine",
    "EnhancedAlphaEngine",
    "ImprovedAlphaEngine",
    "generate_performance_optimized_alphas"
]