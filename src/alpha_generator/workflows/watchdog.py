import subprocess
import asyncio
import sys
import os
import time
from pathlib import Path

# Add the src directory to Python path for imports
project_root = Path(__file__).parent.parent.parent.parent
src_dir = project_root / "src"
sys.path.insert(0, str(src_dir))

from alpha_generator.processors.research_paper_processor import research_main
from alpha_generator.processors.text_strategy_processor import strategies_main
from alpha_generator.workflows.alpha_consolidator import main as consolidate_alphas
from alpha_generator.workflows.alpha_submitter import simsend as simulation_send
from alpha_generator.workflows.ai_alpha_workflow import async_generation_main

async def run_coroutine_in_new_thread(coro):
    """
    Run the given coroutine in a separate thread using asyncio.run inside that thread.
    This isolates its event loop and avoids 'Event loop is closed' / nested loop issues.
    """
    return await asyncio.to_thread(lambda: asyncio.run(coro))

async def scheduler():
    iteration_count = 0
    
    while True:
        iteration_count += 1
        print(f"\n{'='*60}")
        print(f"BRAINIAC PIPELINE ITERATION {iteration_count}")
        print(f"{'='*60}")
        
        print("Pulling latest")
        try:
            # Perform git pull
            subprocess.check_call(['git', 'pull'])
            print("Git pull completed successfully.")
        except subprocess.CalledProcessError as e:
            print(f"Git pull failed: {e}")
        
        # Process research papers
        print("\n[1/5] Processing research papers...")
        try:
            await run_coroutine_in_new_thread(research_main())
            print("✓ Research papers processing finished.")
        except Exception as e:
            print(f"✗ Error while processing research papers: {e}")
        
        # Process text strategies
        print("\n[2/5] Processing text strategies...")
        try:
            await run_coroutine_in_new_thread(strategies_main())
            print("✓ Strategies parsing finished.")
        except Exception as e:
            print(f"✗ Error while running strategies_main: {e}")
        
        # Execute AI alpha generation
        print("\n[3/5] Generating AI alphas...")
        try:
            batch_info = await async_generation_main()
            valid_count = batch_info['validation']['valid_strategies']
            total_count = batch_info['validation']['total_strategies']
            quality_score = batch_info['validation']['quality_score']
            print(f"✓ AI alpha generation finished: {valid_count}/{total_count} valid (quality: {quality_score})")
        except Exception as e:
            print(f"✗ Error while running AI alpha generation: {e}")

        # Add a delay to ensure file system operations complete
        print("\nWaiting for file operations to complete...")
        await asyncio.sleep(5)

        # Consolidate alphas before sending to simulation
        print("\n[4/5] Consolidating alphas...")
        try:
            consolidation_success = consolidate_alphas()
            if consolidation_success:
                print("✓ Alpha consolidation completed.")
            else:
                print("⚠ Alpha consolidation completed with issues or no new alphas found.")
        except Exception as e:
            print(f"✗ Error while consolidating alphas: {e}")
            consolidation_success = False

        # Add a delay to ensure consolidation completes
        await asyncio.sleep(2)

        print("\n[5/5] Sending to simulation...")
        try:
            simulation_send()
            print("✓ Simulation submission completed.")
        except Exception as e:
            print(f"✗ Error while sending to simulation: {e}")

        # Wait for 60 seconds before executing again
        print(f"\n⏳ Waiting 60 seconds before next iteration...")
        await asyncio.sleep(60)

if __name__ == "__main__":
    # Ensure UTF-8 console on Windows to avoid UnicodeEncodeError for symbols like ✓ ✗
    try:
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
    except Exception:
        pass
    asyncio.run(scheduler())