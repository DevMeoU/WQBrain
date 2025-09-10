"""
Test script for AlphaGen continuation process
"""

import sys
from pathlib import Path

# Add the project root to the path
sys.path.insert(0, str(Path(__file__).parent))

def test_continuation_script():
    """Test that the continuation script can be imported and run."""
    try:
        # Import the continuation script
        from src.alpha_generator.workflows.simple_continuation import main
        
        print("✅ AlphaGen continuation script imported successfully")
        
        # Try to run the main function (this will just print information)
        print("📋 Testing AlphaGen continuation process...")
        main()
        
        print("✅ AlphaGen continuation test completed successfully")
        return True
        
    except Exception as e:
        print(f"❌ Error testing AlphaGen continuation: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = test_continuation_script()
    sys.exit(0 if success else 1)