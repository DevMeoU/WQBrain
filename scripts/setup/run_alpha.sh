#!/bin/bash

# ==========================
# Brainiac - Alpha Generator
# ==========================

# Check environment variables
if [ -z "$LLAMA_PARSE_API_KEYS" ]; then
  echo "❌ Error: LLAMA_PARSE_API_KEYS is not set!"
  echo "👉 Please run: export LLAMA_PARSE_API_KEYS=\"llx-...\""
  exit 1
fi

if [ -z "$DEEPINFRA_API_KEYS" ]; then
  echo "❌ Error: DEEPINFRA_API_KEYS is not set!"
  echo "👉 Please run: export DEEPINFRA_API_KEYS=\"...\""
  exit 1
fi

# Check arguments
if [ $# -lt 1 ]; then
  echo "Usage: $0 <research_paper.pdf>"
  exit 1
fi

PDF_FILE=$1

# Activate venv
if [ -d ".venv" ]; then
  source .venv/bin/activate
else
  echo "❌ Error: .venv not found. Run 'python3 -m venv .venv && source .venv/bin/activate'"
  exit 1
fi

# Run pipeline
echo "🚀 Starting Brainiac Alpha Generation..."
python AlphaGenerator/generate_from_research_pdfs.py "$PDF_FILE"

source .venv/Scripts/activate

ducso@Deesol MINGW64 /e/Workspace/project/clone/Brainiac/Datasets/Crawl_Datasets (deesol)
$ python crawl_dataset.py --region USA --universe TOP3000 --limit 50 --creds ../../Simulation/creds/credentials.json --outdir ../

ducso@Deesol MINGW64 /e/Workspace/project/clone/Brainiac/Datasets/Crawl_Datasets (deesol)
$ python extract_fields_from_datasets_json.py