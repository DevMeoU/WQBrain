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

from llama_parse import LlamaParse
from aiohttp import ClientSession
from alpha_generator.utils.alpha_extractor import create_alphas_from_paper
from alpha_generator.utils.program_alphas import create_code_from_alphas, find_datasets_from_alphas
from alpha_generator.utils.alpha_classifier import split_alphas_region, split_alphas_neut
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize LlamaParse
LlamaParseAPIKeys = os.environ.get("LLAMA_PARSE_API_KEYS", "").split(",")
llama_parsers = [LlamaParse(api_key=k, result_type="markdown") for k in LlamaParseAPIKeys if k]


import logging
from pathlib import Path  # thêm

# Bật cờ để Transformers không cố gắng dùng backend cục bộ khi chạy trực tiếp file này
import os
os.environ.setdefault("TRANSFORMERS_NO_TORCH", "1")
os.environ.setdefault("TRANSFORMERS_NO_TF", "1")
os.environ.setdefault("TRANSFORMERS_NO_FLAX", "1")
os.environ.setdefault("TOKENIZERS_PARALLELISM", "false")
os.environ.setdefault("HF_HUB_DISABLE_TELEMETRY", "1")


async def process_pdf(pdf_path: str, session, sem: asyncio.Semaphore):
    p = Path(pdf_path)
    base_name = str(p.with_suffix(""))

    # fast-path: if final alphas already exist
    if Path(base_name + ".alphas.json").exists():
        with open(base_name + ".alphas.json", "r", encoding='utf-8') as f:
            return json.load(f)

    pkl_path = p.with_suffix(".pkl")
    txt_path = p.with_suffix(".txt")

    # try load cached pickle (safe)
    content = None
    if pkl_path.exists():
        try:
            with open(pkl_path, "rb") as f:
                content = pickle.load(f)
                logger.info("Found parsed pdf: %s", p.name)
        except Exception as e:
            logger.warning("Failed to load pickle %s: %s — will reparse", pkl_path, e)
            content = None

    # parse if no cached content
    if content is None:
        # limit concurrent parses
        async with sem:
            parser = random.choice(llama_parsers) if llama_parsers else None
            if parser is None:
                raise RuntimeError("No LlamaParse API keys configured in LLAMA_PARSE_API_KEYS")

            try:
                # run parser.load_data in a separate thread to isolate event loop
                content = await asyncio.to_thread(parser.load_data, str(p))
                # if a .txt exists, prepend its main idea
                if txt_path.exists():
                    try:
                        with open(txt_path, "r", errors="ignore") as f:
                            txt = f.read()
                            if content and len(content) > 0 and hasattr(content[0], "text"):
                                content[0].text = (
                                    "THE MAIN IDEA FOR ALPHAS FOR THIS RESEARCH PAPER:\n"
                                    + txt
                                    + "\n-----------\n"
                                    + content[0].text
                                )
                    except Exception as e:
                        logger.warning("Failed to read/merge txt for %s: %s", p.name, e)

                # atomic write pickle: write to tmp then rename
                tmp_pkl = pkl_path.with_suffix(".pkl.tmp")
                with open(tmp_pkl, "wb") as f:
                    pickle.dump(content, f)
                tmp_pkl.replace(pkl_path)
                logger.info("Parsed pdf and cached: %s", p.name)
            except Exception as e:
                logger.exception("Error parsing %s: %s", p.name, e)
                raise

    # subsequent processing / transforms
    if Path(base_name + ".alphas_init.json").exists():
        with open(base_name + ".alphas_init.json", "r", encoding='utf-8') as f:
            alphas = json.load(f)
    else:
        alphas = create_alphas_from_paper(content)
        # Add PDF filename to trading_strategy field
        pdf_name = Path(pdf_path).stem
        for alpha in alphas:
            if 'trading_strategy' not in alpha:
                alpha['trading_strategy'] = f"From research PDF: {pdf_name}"
        alphas = split_alphas_region(alphas)
        with open(base_name + ".alphas_init.json", "w", encoding='utf-8') as f:
            json.dump(alphas, f)

    if Path(base_name + ".datasets_from_alphas.json").exists():
        with open(base_name + ".datasets_from_alphas.json", "r", encoding='utf-8') as f:
            alphas = json.load(f)
    else:
        alphas = find_datasets_from_alphas(alphas)
        with open(base_name + ".datasets_from_alphas.json", "w", encoding='utf-8') as f:
            json.dump(alphas, f)

    if Path(base_name + ".code_from_alphas.json").exists():
        with open(base_name + ".code_from_alphas.json", "r", encoding='utf-8') as f:
            alphas = json.load(f)
    else:
        alphas = create_code_from_alphas(alphas)
        with open(base_name + ".code_from_alphas.json", "w", encoding='utf-8') as f:
            json.dump(alphas, f)

    if Path(base_name + ".alphas.json").exists():
        with open(base_name + ".alphas.json", "r") as f:
            alphas = json.load(f)
    else:
        alphas = split_alphas_neut(alphas)
        with open(base_name + ".alphas.json", "w", encoding='utf-8') as f:
            json.dump(alphas, f)

    return alphas


async def research_main(concurrency: int = 4) -> None:
    # Navigate to project root and find the data directory
    project_root = Path(__file__).resolve().parent.parent.parent.parent
    pdf_dir = project_root / "data" / "raw" / "pdfs"
    if not pdf_dir.exists():
        logger.warning(f"PDFs directory not found at: {pdf_dir}")
        return

    pdf_files = [str(pdf) for pdf in pdf_dir.iterdir() if pdf.suffix.lower() == ".pdf"]
    sem = asyncio.Semaphore(concurrency)

    async with ClientSession() as session:
        tasks = [process_pdf(pdf, session, sem) for pdf in pdf_files]
        alphas_list = await asyncio.gather(*tasks, return_exceptions=True)

        # Write alphas.jsonl to processed alphas directory
        output_dir = project_root / "data" / "processed" / "alphas"
        output_dir.mkdir(parents=True, exist_ok=True)
        output_path = output_dir / "alphas.jsonl"
        with open(output_path, "w", encoding="utf-8") as file:
            for res in alphas_list:
                if isinstance(res, Exception):
                    logger.warning("One file failed during parse: %s", res)
                    continue
                for alp in res:
                    file.write(json.dumps(alp, ensure_ascii=False) + "\n")


if __name__ == "__main__":
    asyncio.run(research_main())
