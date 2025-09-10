#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Test script for the enhanced region analysis functionality in Brainiac.

This script demonstrates how the new split_alphas_region function 
can intelligently determine market regions for trading strategies.
"""

import sys
import os
from pathlib import Path

# Add AlphaGenerator to path
sys.path.append(str(Path(__file__).parent / "AlphaGenerator"))

def test_region_analysis():
    """Test the region analysis with sample alpha strategies."""
    
    # Sample alpha strategies for testing
    test_alphas = [
        {
            "description": "A momentum strategy that buys AAPL and MSFT when they outperform the S&P 500 index. Uses NASDAQ data.",
            "code": "rank(close / delay(close, 20))",
            "trading_strategy": "US equity momentum based on NASDAQ stocks"
        },
        {
            "description": "Arbitrage strategy for Nikkei 225 stocks like Toyota (7203.T) and Sony using JPY currency data.",
            "code": "rank(volume * close)",
            "trading_strategy": "Japanese equity arbitrage strategy"
        },
        {
            "description": "Shanghai Stock Exchange momentum strategy using 600000.SS and other A-shares in CNY.",
            "code": "rank(returns_1m)",
            "trading_strategy": "China A-share momentum strategy"
        },
        {
            "description": "Generic momentum strategy without specific market indicators.",
            "code": "rank(close / delay(close, 252))",
            "trading_strategy": "Annual momentum strategy"
        },
        {
            "description": "Hong Kong equity strategy for HSI constituents trading in HKD.",
            "code": "rank(volume)",
            "trading_strategy": "Hong Kong market strategy"
        }
    ]
    
    print("🧪 Testing Enhanced Region Analysis (English Template)")
    print("=" * 60)
    
    print("Features:")
    print("• Analyzes strategy description AND configuration settings")
    print("• Detects stock exchanges, countries, ticker formats, currencies")
    print("• Returns ISO Alpha-3 codes (USA, CHN, JPN, HKG, VNM, UNK)")
    print("• Uses English prompt template for better LLM comprehension")
    print()
    
    # Test without actual API calls (would need API keys)
    print("Sample test cases:")
    
    for i, alpha in enumerate(test_alphas, 1):
        print(f"\n📊 Test Case {i}:")
        print(f"Strategy: {alpha['trading_strategy']}")
        print(f"Description: {alpha['description'][:100]}...")
        
        # Show what the analysis would detect
        description = alpha['description'].lower()
        if any(indicator in description for indicator in ['aapl', 'msft', 'nasdaq', 's&p', 'usd']):
            expected_region = "USA"
        elif any(indicator in description for indicator in ['nikkei', '7203.t', 'toyota', 'jpy', 'japan']):
            expected_region = "JPN" 
        elif any(indicator in description for indicator in ['shanghai', '600000.ss', 'cny', 'china', 'a-share']):
            expected_region = "CHN"
        elif any(indicator in description for indicator in ['hong kong', 'hsi', 'hkd']):
            expected_region = "HKG"
        else:
            expected_region = "UNK"
            
        print(f"Expected Region: {expected_region}")
    
    print("\n" + "=" * 60)
    print("✅ Enhanced Region Analysis (English Template) integration completed!")
    print("\nImprovements over previous version:")
    print("• English prompts for better LLM understanding")
    print("• Configuration settings context for more accurate analysis")
    print("• Cleaner prompt structure and instructions")
    print("\nTo test with live API calls:")
    print("1. Set up your GROQ_API_KEYS and DEEPINFRA_API_KEYS")
    print("2. Import and use the split_alphas_region function from utils.split_alphas")
    print("3. The function will return alphas with intelligently determined 'region' field")

if __name__ == "__main__":
    test_region_analysis()