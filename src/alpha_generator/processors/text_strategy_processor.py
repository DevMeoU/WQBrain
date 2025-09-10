import os
import asyncio
import json
import pickle
import random
from pathlib import Path

# Ensure src is on sys.path and apply standardized path setup
import sys
project_root = Path(__file__).parents[3]
src_dir = project_root / "src"
if str(src_dir) not in sys.path:
    sys.path.insert(0, str(src_dir))

from utils.path_setup import standard_setup
standard_setup()

from aiohttp import ClientSession
from alpha_generator.utils.alpha_extractor import create_alphas_from_strategy
from alpha_generator.utils.program_alphas import create_code_from_alphas, find_datasets_from_alphas
from alpha_generator.utils.alpha_classifier import split_alphas_region, split_alphas_neut
import nest_asyncio
nest_asyncio.apply()

# Bật cờ để Transformers không cố gắng dùng backend cục bộ khi chạy trực tiếp file này
import os
os.environ.setdefault("TRANSFORMERS_NO_TORCH", "1")
os.environ.setdefault("TRANSFORMERS_NO_TF", "1")
os.environ.setdefault("TRANSFORMERS_NO_FLAX", "1")
os.environ.setdefault("TOKENIZERS_PARALLELISM", "false")
os.environ.setdefault("HF_HUB_DISABLE_TELEMETRY", "1")

async def process_txt(txt_path, session):

    base_name = str(Path(txt_path).with_suffix(""))  # chuẩn hóa base_name

    if os.path.exists(base_name + '.alphas.json'):
        with open(base_name + '.alphas.json', 'r', encoding='utf-8') as f:
            alphas = json.load(f)
            return alphas

    
    if os.path.exists(base_name + '.alphas_init.json'):
        with open(base_name + '.alphas_init.json', 'r', encoding='utf-8') as f:
            alphas = json.load(f)
    else:
        alphas = [create_alphas_from_strategy(txt_path)]
        print("splitting", alphas)
        alphas = split_alphas_region(alphas)
        with open(base_name + '.alphas_init.json', 'w', encoding='utf-8') as f:
            json.dump(alphas, f)
    
    if os.path.exists(base_name + '.datasets_from_alphas.json'):
        with open(base_name + '.datasets_from_alphas.json', 'r', encoding='utf-8') as f:
            alphas = json.load(f)
    else:
        alphas = find_datasets_from_alphas(alphas)
        with open(base_name + '.datasets_from_alphas.json', 'w', encoding='utf-8') as f:
            json.dump(alphas, f)

    if os.path.exists(base_name + '.code_from_alphas.json'):
        with open(base_name + '.code_from_alphas.json', 'r', encoding='utf-8') as f:
            alphas = json.load(f)
    else:
        alphas = create_code_from_alphas(alphas)
        with open(base_name + '.code_from_alphas.json', 'w', encoding='utf-8') as f:
            json.dump(alphas, f)
    
    if os.path.exists(base_name + '.alphas.json'):
        with open(base_name + '.alphas.json', 'r', encoding='utf-8') as f:
            alphas = json.load(f)
    else:
        alphas = split_alphas_neut(alphas)
        with open(base_name + '.alphas.json', 'w', encoding='utf-8') as f:
            json.dump(alphas, f)
    
    return alphas

async def strategies_main():
    # Navigate to project root and find the data directory
    project_root = Path(__file__).resolve().parent.parent.parent.parent
    strategies_dir = project_root / "data" / "raw" / "strategies"
    if not strategies_dir.exists():
        print(f"Strategies directory not found at: {strategies_dir}")
        return

    async with ClientSession() as session:
        tasks = [process_txt(str(p), session) for p in strategies_dir.glob("*.txt")]
        alphas = await asyncio.gather(*tasks)

        # Write alphas.jsonl to processed alphas directory
        output_dir = project_root / "data" / "processed" / "alphas"
        output_dir.mkdir(parents=True, exist_ok=True)
        output_path = output_dir / "alphas.jsonl"
        with open(output_path, "a", encoding="utf-8") as file:
            for alpha in alphas:
                for alp in alpha:
                    file.write(json.dumps(alp, ensure_ascii=False) + "\n")

if __name__ == "__main__":
    asyncio.run(strategies_main())