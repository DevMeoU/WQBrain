import json
import os
import sys
from pathlib import Path
import requests
import time

# Add the src directory to Python path for imports
project_root = Path(__file__).parent.parent.parent.parent
src_dir = project_root / "src"
sys.path.insert(0, str(src_dir))

from alpha_generator.utils.logger import get_logger
from alpha_generator.utils.alpha_quality_validator import AlphaQualityValidator

logger = get_logger(__name__)

def validate_and_clean_jsonl(file_path: str) -> tuple[int, int]:
    """Giữ lại các dòng JSON hợp lệ, cho phép cả 'code' rỗng."""
    if not os.path.exists(file_path):
        return (0, 0)
    total = 0
    valid = 0
    cleaned = []
    with open(file_path, "r", encoding="utf-8", errors="replace") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            total += 1
            try:
                obj = json.loads(line)
                if isinstance(obj, dict):  # Chỉ cần kiểm tra đây là dictionary hợp lệ
                    cleaned.append(json.dumps(obj, ensure_ascii=False))
                    valid += 1
            except Exception:
                continue
    # Ghi lại các dòng hợp lệ
    with open(file_path, "w", encoding="utf-8") as f:
        for l in cleaned:
            f.write(l + "\n")
    logger.info(f"Validated {file_path}: kept {valid}/{total} valid lines (now allowing empty 'code')")
    return (total, valid)

def simsend(max_retries: int = 3, retry_delay: int = 5):
    """
    Submit alphas to the simulator with retry logic for timing issues.
    
    Args:
        max_retries: Maximum number of retry attempts
        retry_delay: Delay between retries in seconds
    """
    # Use the new data directory structure
    project_root = Path(__file__).parent.parent.parent.parent
    alphas_dir = project_root / "data" / "processed" / "alphas"
    results_dir = project_root / "data" / "results"
    
    alphas_file = alphas_dir / "alphas.jsonl"
    done_alphas_file = results_dir / "done_alphas.jsonl"
    
    # Ensure directories exist
    results_dir.mkdir(parents=True, exist_ok=True)
    
    # Check if file exists, with retry logic for timing issues
    retry_count = 0
    while retry_count < max_retries:
        if alphas_file.exists():
            # Additional check to ensure file is not empty
            if alphas_file.stat().st_size > 0:
                break
            else:
                logger.info(f"Alphas file exists but is empty, waiting... (attempt {retry_count + 1}/{max_retries})")
        else:
            logger.info(f"Alphas file not found, waiting... (attempt {retry_count + 1}/{max_retries})")
        
        retry_count += 1
        if retry_count < max_retries:
            time.sleep(retry_delay)
    
    if not alphas_file.exists():
        logger.warning(f"No alphas file found at {alphas_file} after {max_retries} attempts")
        return
        
    if alphas_file.stat().st_size == 0:
        logger.warning(f"Alphas file is empty at {alphas_file}")
        return
    
    try:
        with open(alphas_file, "r", errors="replace", encoding='utf-8') as file:
            alphas = file.readlines()
    except Exception as e:
        logger.error(f"Failed to read alphas file {alphas_file}: {e}")
        return

    if done_alphas_file.exists():
        # Clean done_alphas.jsonl before using
        validate_and_clean_jsonl(str(done_alphas_file))
        try:
            with open(done_alphas_file, "r", encoding="utf-8", errors="replace") as file:
                done_alphas = file.readlines()
        except Exception as e:
            logger.warning(f"Failed to read done alphas file {done_alphas_file}: {e}")
            done_alphas = []
    else:
        done_alphas = []
    # Determine first run mode
    file_exists = done_alphas_file.exists()
    first_run = (not file_exists) or (done_alphas_file.stat().st_size == 0 if file_exists else True)

    def safe_load_json(entry):
        """Attempt to load JSON from an entry, returning None on failure."""
        try:
            return json.loads(entry)
        except (json.JSONDecodeError, ValueError):
            return None

    # Chỉ giữ dòng JSON hợp lệ và chưa gửi
    alphas = [safe_load_json(alpha) for alpha in alphas if alpha.strip() != "" and alpha not in done_alphas and safe_load_json(alpha) is not None]

    # Bỏ các alpha thiếu/empty code
    filtered = []
    skipped = 0
    for a in alphas:
        code = (a.get("code") or "").strip() if isinstance(a, dict) else ""
        if code:
            filtered.append(a)
        else:
            skipped += 1
    if skipped:
        logger.warning(f"Skipped {skipped} alpha(s) without valid 'code'")

    alphas = filtered
    
    # 🔍 QUALITY VALIDATION: Validate and filter alphas before sending to simulator
    logger.info("🔍 Starting alpha quality validation...")
    validator = AlphaQualityValidator()
    
    # Validate alpha batch
    validated_alphas, validation_stats = validator.validate_alpha_batch(alphas)
    
    # Log validation summary
    validation_summary = validator.get_validation_summary(validation_stats)
    logger.info(validation_summary)
    
    # Use only validated alphas for simulation
    alphas = validated_alphas
    logger.info(f"✅ Quality validation completed: {len(validated_alphas)}/{len(filtered)} alphas passed validation")

    newalphas = []
    for alpha in alphas:
        # in send_to_simulation.py or before sending
        if alpha.get("region") == "CHN":
            alpha["region"] = "USA"
            
        newalphas_temp = []
        
        if alpha['region'] == 'CHN':
            universes = ['TOP2000', 'TOP3000']
        else:
            universes = ['TOP200', 'TOP500', 'TOP1000', 'TOP3000']
        
        for universe in universes:
            for neut in alpha['neutralizations']:
                tempalpha = {
                    'code': alpha['code'],
                    'delay': 1,
                    'universe': universe,
                    'truncation': 0.1,
                    'region': alpha['region'],
                    'decay': 3,
                    'neutralization': neut.upper(),
                    'pasteurization': 'ON',
                    'nanHandling': 'OFF'
                }
                newalphas_temp.append(tempalpha)
        
        newalphas.extend(newalphas_temp)

    try:
        logger.info(f"Sending {len(newalphas)} alpha variations to simulator")
        if newalphas:
            logger.debug(f"Sample alpha data: {newalphas[0]}")
        
        resp = requests.post('http://localhost:8000/add_alphas', json=newalphas)
        resp.raise_for_status()
        logger.info(f"Posted {len(newalphas)} alpha variations to simulator at http://localhost:8000/add_alphas (status {resp.status_code}).")
        logger.debug(f"Simulator response: {resp.text}")

        mode = "w" if first_run else "a"
        with open(done_alphas_file, mode, encoding="utf-8") as file:
            for alp in alphas:
                file.write(json.dumps(alp, ensure_ascii=False) + "\n")

        # Only remove the processed file if we successfully sent the alphas
        if alphas_file.exists():
            alphas_file.unlink()  # Remove the processed file

        logger.info("Successfully sent alphas to simulator")
    except requests.HTTPError as e:
        logger.error(f"HTTP error when sending alphas: {e}")
        if hasattr(e.response, 'text'):
            logger.error(f"Response body: {e.response.text}")
        logger.exception("Failed to send alphas to simulator")
    except Exception as e:
        logger.exception("Failed to send alphas to simulator")

if __name__=="__main__":
    simsend()