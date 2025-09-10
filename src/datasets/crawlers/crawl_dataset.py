import os
import sys
import csv
import json
import time
import logging
import requests
from pathlib import Path
from typing import List, Dict

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# API endpoints
AUTH_URL = "https://api.worldquantbrain.com/authentication"
DATA_FIELDS_URL = "https://api.worldquantbrain.com/data-fields"
DATA_SETS_BASE_URL = "https://api.worldquantbrain.com/data-sets"
DEBUG_DUMP_FILE = str(Path(__file__).resolve().parents[1] / "wq_data_fields_debug.txt")
 
DEFAULT_LIMIT = 50

# Map dataset IDs to their names and output files
DATASET_MAP = {
    "pv1": {
        "name": "PriceVolume",
        "file": "PriceVolumeDataForEquity.csv"
    },
    "analyst4": {
        "name": "AnalystEstimate", 
        "file": "AnalystEstimateDataForEquity.csv"
    },
    # Add more datasets as needed based on the response
}


def build_dataset_map_from_json(path: Path) -> Dict[str, Dict[str, str]]:
    if not path.exists():
        return {}
    try:
        j = json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return {}
    out = {}
    results = j.get("results", []) if isinstance(j, dict) else []
    for it in results:
        # dataset id can appear in several places; try common locations
        ds_id = it.get("id") or (it.get("category") or {}).get("id") or (it.get("dataset") or {}).get("id")
        ds_name = it.get("name") or (it.get("category") or {}).get("name") or (it.get("dataset") or {}).get("name") or ds_id
        if not ds_id:
            continue
        key = ds_id.lower()
        # heuristic mapping to target filenames
        if "pv" in key or "price" in key or "volume" in key:
            fname = "PriceVolumeDataForEquity.csv"
        elif "analyst" in key or "estimate" in key or "est" in key:
            fname = "AnalystEstimateDataForEquity.csv"
        elif "china" in key:
            fname = "ChinaFundamentalsAndTechnicalsDataForEquity.csv"
        elif "fundament" in key or "company" in key:
            fname = "CompanyFundamentalDataForEquity.csv"
        elif "score" in key or "fundamentalscores" in key:
            fname = "FundamentalScores.csv"
        elif "growth" in key or "valuation" in key:
            fname = "GrowthValuationModel.csv"
        elif "news" in key:
            fname = "NewsDataForEquity.csv"
        elif "sentiment" in key:
            fname = "SentimentDataForEquity.csv"
        elif "social" in key or "tweet" in key or "mentions" in key:
            fname = "SocialMediaDataForEquity.csv"
        elif "risk" in key or "systematic" in key:
            fname = "SystematicRiskMetrics.csv"
        else:
            # fallback sanitized filename
            safe = (ds_name or ds_id).replace(" ", "_").replace("/", "_")
            fname = f"{safe}.csv"
        out[ds_id] = {"name": ds_name, "file": fname}
    return out

# try auto-extend DATASET_MAP from local datasets.json
_local_json = Path(__file__).resolve().parent / "datasets.json"
if _local_json.exists():
    try:
        _auto = build_dataset_map_from_json(_local_json)
        for k, v in _auto.items():
            if k not in DATASET_MAP:
                DATASET_MAP[k] = v
    except Exception:
        pass


TARGET_FILES = {
    "AnalystEstimate": "AnalystEstimateDataForEquity.csv",
    "USAFundamentals": "USAFundamentalsAndTechnicalsDataForEquity.csv",
    "CompanyFundamental": "CompanyFundamentalDataForEquity.csv",
    "FundamentalScores": "FundamentalScores.csv",
    "GrowthValuation": "GrowthValuationModel.csv",
    "News": "NewsDataForEquity.csv",
    "PriceVolume": "PriceVolumeDataForEquity.csv",
    "Sentiment": "SentimentDataForEquity.csv",
    "SocialMedia": "SocialMediaDataForEquity.csv",
    "SystematicRisk": "SystematicRiskMetrics.csv",
}


def authenticate_session(creds_path: str = None) -> requests.Session:
    """
    Create a requests.Session and authenticate against WorldQuant platform
    """
    sess = requests.Session()
    
    # Load credentials
    if creds_path and Path(creds_path).exists():
        with open(creds_path, "r", encoding="utf-8") as f:
            creds = json.load(f)
            user = creds.get("email") or creds.get("username")
            pwd = creds.get("password")
    else:
        user = os.environ.get("WORLDQUANT_USERNAME")
        pwd = os.environ.get("WORLDQUANT_PASSWORD")

    if not user or not pwd:
        logger.error("No credentials provided")
        return None

    # Try token-based authentication first
    if 'creds' in locals() and isinstance(creds, dict):
        for tokkey in ("access_token", "id_token", "token", "auth_token", "Authorization"):
            if tokkey in creds and creds[tokkey]:
                sess.headers.update({
                    "Authorization": f"Bearer {creds[tokkey]}",
                    "User-Agent": "brainiac-crawler/1.0",
                    "Accept": "application/json",
                })
                logger.info("Using token-based authentication from creds")
                # write debug note
                try:
                    with open(DEBUG_DUMP_FILE, 'a', encoding='utf-8') as df:
                        df.write(f"=== AUTH: token from creds key={tokkey} ===\n")
                except Exception:
                    pass
                return sess

    # Try username/password authentication
    auth_payload = {
        "username": user,
        "password": pwd
    }
    
    # We'll try several auth methods because the API sometimes expects different shapes
    attempts = [
        {"name": "json_email", "json": {"email": user, "password": pwd}},
        {"name": "json_username", "json": {"username": user, "password": pwd}},
        {"name": "form_email", "data": {"email": user, "password": pwd}},
        {"name": "form_username", "data": {"username": user, "password": pwd}},
        {"name": "basic_auth", "basic": True},
    ]

    last_resp = None
    for attempt in attempts:
        try:
            # prepare headers for attempt
            sess.headers.update({
                "User-Agent": "Mozilla/5.0 (compatible; brainiac-crawler/1.0)",
                "Accept": "application/json, text/javascript, */*; q=0.01",
                "X-Requested-With": "XMLHttpRequest",
                "Referer": "https://platform.worldquantbrain.com/",
            })

            # write attempt debug
            try:
                with open(DEBUG_DUMP_FILE, 'a', encoding='utf-8') as df:
                    df.write(f"=== AUTH ATTEMPT: {attempt['name']} ===\n")
            except Exception:
                pass

            if attempt.get("basic"):
                sess.auth = (user, pwd)
                resp = sess.post(AUTH_URL, timeout=30)
            elif "json" in attempt:
                # mask password in debug
                dbg = attempt["json"].copy()
                dbg["password"] = "***"
                try:
                    with open(DEBUG_DUMP_FILE, 'a', encoding='utf-8') as df:
                        df.write(json.dumps({"attempt": attempt["name"], "payload": dbg}, ensure_ascii=False) + "\n")
                except Exception:
                    pass
                resp = sess.post(AUTH_URL, json=attempt["json"], timeout=30)
            else:
                dbg = attempt["data"].copy()
                dbg["password"] = "***"
                try:
                    with open(DEBUG_DUMP_FILE, 'a', encoding='utf-8') as df:
                        df.write(json.dumps({"attempt": attempt["name"], "payload": dbg}, ensure_ascii=False) + "\n")
                except Exception:
                    pass
                resp = sess.post(AUTH_URL, data=attempt.get("data"), timeout=30)

            last_resp = resp
            # write response snippet to debug
            try:
                with open(DEBUG_DUMP_FILE, 'a', encoding='utf-8') as df:
                    df.write(f"STATUS: {resp.status_code}\n")
                    try:
                        df.write(json.dumps(resp.json(), indent=2, ensure_ascii=False) + "\n\n")
                    except Exception:
                        df.write(resp.text[:10000] + "\n\n")
            except Exception:
                pass

            if 200 <= resp.status_code < 300:
                # try to read token
                try:
                    auth_data = resp.json()
                except Exception:
                    auth_data = None

                # prefer explicit token fields
                if isinstance(auth_data, dict):
                    for k in ("access_token", "id_token", "token", "auth_token", "Authorization"):
                        if k in auth_data and auth_data[k]:
                            sess.headers.update({"Authorization": f"Bearer {auth_data[k]}"})
                            logger.info("Authenticated successfully as %s (token from %s)", user, attempt['name'])
                            return sess

                # fallback: if session cookies were set, accept the session
                cookies = sess.cookies.get_dict()
                if cookies:
                    logger.info("Authenticated successfully as %s (cookies) via %s; cookie_keys=%s", user, attempt['name'], list(cookies.keys()))
                    try:
                        with open(DEBUG_DUMP_FILE, 'a', encoding='utf-8') as df:
                            df.write(f"=== AUTH OK (cookies) via {attempt['name']} ===\n")
                            df.write(str(cookies) + "\n\n")
                    except Exception:
                        pass
                    return sess

                # Some responses return user info and a token object without the token string
                if isinstance(auth_data, dict) and auth_data.get('user'):
                    logger.info("Authenticated (2xx) as %s via %s; server returned user info but no token string", user, attempt['name'])
                    try:
                        with open(DEBUG_DUMP_FILE, 'a', encoding='utf-8') as df:
                            df.write(f"=== AUTH OK (user info) via {attempt['name']} ===\n")
                            df.write(json.dumps(auth_data, ensure_ascii=False) + "\n\n")
                    except Exception:
                        pass
                    return sess

            # if 400 and server complains about unexpected property, try next attempt
            if resp.status_code == 400:
                # continue to next attempt
                continue

        except requests.HTTPError as e:
            logger.debug("Auth attempt %s failed: %s", attempt['name'], str(e))
            continue
        except Exception as e:
            logger.debug("Auth attempt %s exception: %s", attempt['name'], str(e))
            continue

    # If we get here nothing worked
    if last_resp is not None:
        logger.error("Authentication failed. Last response: %s", last_resp.text[:1000])
    else:
        logger.error("Authentication failed: no response from server")
    return None


def fetch_data_fields(session: requests.Session, region: str = "USA", universe: str = "TOP3000", 
                      limit: int = DEFAULT_LIMIT):
    """
    Fetch metadata about available data fields
    """
    if not session:
        logger.error("No authenticated session")
        return []
 
    all_items = []
    offset = 0
    has_more = True
 
    while has_more:
        params = {
            "instrumentType": "EQUITY",
            "delay": 1,
            "limit": limit,
            "offset": offset,
            "region": region,
            "universe": universe,
        }
 
        logger.info("Requesting data fields: %s?%s", DATA_FIELDS_URL, "&".join([f"{k}={v}" for k, v in params.items()]))
        
        try:
            response = session.get(DATA_FIELDS_URL, params=params, timeout=30)
            logger.debug("Response status: %s", response.status_code)
            
            # Check if response is successful
            if response.status_code != 200:
                logger.error("Request failed with status %d: %s", 
                            response.status_code, response.text[:500])
                break
                
            # Try to parse JSON response
            data = response.json()
            logger.debug("Response data keys: %s", list(data.keys()) if isinstance(data, dict) else "Not a dict")
            
            # Extract items from response
            items = []
            if isinstance(data, dict):
                if "results" in data:
                    items = data["results"]
                elif "items" in data:
                    items = data["items"]
                elif "data" in data and "items" in data["data"]:
                    items = data["data"]["items"]
                elif "data" in data and isinstance(data["data"], list):
                    items = data["data"]
            elif isinstance(data, list):
                items = data
 
            if not items:
                logger.info("No items found in response")
                break
 
            all_items.extend(items)
            logger.info("Fetched %d metadata items (total: %d)", len(items), len(all_items))
             
            # Check if we have more items to fetch
            if len(items) < limit:
                has_more = False
            else:
                offset += limit
                time.sleep(0.5)  # Rate limiting
                
        except json.JSONDecodeError as e:
            logger.error("JSON decode failed: %s\nResponse text: %s", e, response.text[:500])
            break
        except Exception as e:
            logger.error("Request failed: %s", e)
            break
 
    return all_items


def fetch_dataset_data(session: requests.Session, dataset_id: str, field_ids: List[str], 
                       region: str = "USA", universe: str = "TOP3000", limit: int = DEFAULT_LIMIT):
    """
    Fetch actual data from a specific dataset for specific fields
    """
    if not session or not field_ids:
        logger.error("No authenticated session or field IDs")
        return []
 
    all_items = []
    offset = 0
    has_more = True
 
    while has_more:
        params = {
            "instrumentType": "EQUITY",
            "delay": 1,
            "limit": limit,
            "offset": offset,
            "region": region,
            "universe": universe,
            "fields": ",".join(field_ids)
        }
 
        url = f"{DATA_SETS_BASE_URL}/{dataset_id}"
        logger.info("Fetching dataset data: %s?%s", url, "&".join([f"{k}={v}" for k, v in params.items()]))
        
        try:
            response = session.get(url, params=params, timeout=30)
            logger.debug("Response status: %s", response.status_code)
            
            # Check if response is successful
            if response.status_code != 200:
                logger.error("Request failed with status %d: %s", 
                            response.status_code, response.text[:500])
                break
                
            # Try to parse JSON response
            data = response.json()
            logger.debug("Response data keys: %s", list(data.keys()) if isinstance(data, dict) else "Not a dict")
            
            # Extract items from response
            items = []
            if isinstance(data, dict):
                if "results" in data:
                    items = data["results"]
                elif "items" in data:
                    items = data["items"]
                elif "data" in data and "items" in data["data"]:
                    items = data["data"]["items"]
                elif "data" in data and isinstance(data["data"], list):
                    items = data["data"]
                elif "values" in data:
                    items = data["values"]
            elif isinstance(data, list):
                items = data
 
            if not items:
                logger.info("No data items found in response")
                break
 
            all_items.extend(items)
            logger.info("Fetched %d data items for dataset %s (total: %d)", len(items), dataset_id, len(all_items))
             
            # Check if we have more items to fetch
            if len(items) < limit:
                has_more = False
            else:
                offset += limit
                time.sleep(0.5)  # Rate limiting
                
        except json.JSONDecodeError as e:
            logger.error("JSON decode failed: %s\nResponse text: %s", e, response.text[:500])
            break
        except Exception as e:
            logger.error("Request failed: %s", e)
            break
 
    return all_items


def write_csv(path: Path, rows: List[Dict]):
    """Write data to CSV file"""
    if not rows:
        logger.warning("No rows to write for %s", path)
        return
        
    path.parent.mkdir(parents=True, exist_ok=True)
    
    # Extract all possible field names
    fieldnames = set()
    for row in rows:
        fieldnames.update(row.keys())
    
    fieldnames = sorted(fieldnames)
    
    with open(path, 'w', newline='', encoding='utf-8') as csvfile:
        writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
        writer.writeheader()
        for row in rows:
            # Convert complex objects to JSON strings
            for key, value in row.items():
                if isinstance(value, (dict, list)):
                    row[key] = json.dumps(value)
            writer.writerow(row)
    
    logger.info("Wrote %d rows to %s", len(rows), path)


def main():
    import argparse
    parser = argparse.ArgumentParser(description="Crawl WQ data fields and datasets")
    parser.add_argument("--region", default="USA", help="Region filter")
    parser.add_argument("--universe", default="TOP3000", help="Universe filter")
    parser.add_argument("--limit", type=int, default=20, help="Limit per request")
    parser.add_argument("--creds", default="credentials.json", help="Path to credentials file")
    parser.add_argument("--outdir", default="./Datasets", help="Output directory")
    parser.add_argument("--datasets", nargs="+", help="Specific datasets to fetch (e.g., pv1 analyst4)")
    parser.add_argument("--full", action="store_true", help="Also fetch full dataset values for mapped datasets")
    args = parser.parse_args()

    # Authenticate
    session = authenticate_session(args.creds)
    if not session:
        logger.error("Authentication failed. Exiting.")
        return

    # First, fetch metadata about available fields
    logger.info("Fetching metadata about available data fields...")
    field_metadata = fetch_data_fields(session, region=args.region, universe=args.universe, limit=args.limit)
    
    if not field_metadata:
        logger.error("No field metadata fetched. Exiting.")
        return

    # Save field metadata
    outdir = Path(args.outdir)
    metadata_path = outdir / "field_metadata.json"
    with open(metadata_path, 'w', encoding='utf-8') as f:
        json.dump(field_metadata, f, indent=2, ensure_ascii=False)
    logger.info("Field metadata saved to %s", metadata_path)

    # Group fields by dataset
    datasets = {}
    for field in field_metadata:
        dataset_id = field.get("dataset", {}).get("id")
        if dataset_id:
            if dataset_id not in datasets:
                datasets[dataset_id] = {
                    "name": field.get("dataset", {}).get("name", dataset_id),
                    "fields": []
                }
            datasets[dataset_id]["fields"].append(field["id"])

    logger.info("Found %d datasets: %s", len(datasets), list(datasets.keys()))

    # Determine which datasets to fetch
    # if a local datasets.json exists, try to extend DATASET_MAP automatically
    local_dsjson = Path(__file__).resolve().parent / "datasets.json"
    auto_map = build_dataset_map_from_json(local_dsjson)
    for k, v in auto_map.items():
        if k not in DATASET_MAP:
            DATASET_MAP[k] = v

    datasets_to_fetch = args.datasets if args.datasets else list(datasets.keys())
    
    # Fetch data for each dataset
    all_data = {}
    for dataset_id in datasets_to_fetch:
        if dataset_id not in datasets:
            logger.warning("Dataset %s not found in metadata, skipping", dataset_id)
            continue
            
        field_ids = datasets[dataset_id]["fields"]
        logger.info("Fetching data for dataset %s (%d fields)", dataset_id, len(field_ids))
        
        # Limit the number of fields per request to avoid URL length issues
        max_fields_per_request = 50
        dataset_data = []
        
        for i in range(0, len(field_ids), max_fields_per_request):
            batch_field_ids = field_ids[i:i + max_fields_per_request]
            batch_data = fetch_dataset_data(
                session, dataset_id, batch_field_ids, 
                region=args.region, universe=args.universe, limit=args.limit
            )
            dataset_data.extend(batch_data)
            time.sleep(1)  # Be nice to the API
        
        if dataset_data:
            all_data[dataset_id] = dataset_data
            logger.info("Fetched %d data items for dataset %s", len(dataset_data), dataset_id)
        else:
            logger.warning("No data fetched for dataset %s", dataset_id)

    if not all_data:
        logger.error("No data fetched for any dataset. Exiting.")
        return

    # Write to CSV files
    for dataset_id, items in all_data.items():
        # Determine output filename (prefer DATASET_MAP, then TARGET_FILES heuristic)
        filename = None
        if dataset_id in DATASET_MAP:
            filename = DATASET_MAP[dataset_id].get("file")
        if not filename:
            dataset_name = datasets[dataset_id]["name"] if dataset_id in datasets else dataset_id
            filename = f"{dataset_name}.csv"
            for key, value in TARGET_FILES.items():
                if key.lower() in dataset_name.lower():
                    filename = value
                    break

        # write values CSV
        write_csv(outdir / filename, items)

        # also write a .fields.json listing field ids/descriptions for this dataset
        # find fields metadata
        fields_meta = []
        for f in field_metadata:
            dsid = f.get("dataset", {}).get("id")
            if dsid == dataset_id:
                fields_meta.append({"id": f.get("id"), "description": f.get("description"), "type": f.get("type"), "coverage": f.get("coverage")})

        try:
            fields_path = outdir / (Path(filename).name + ".fields.json")
            with open(fields_path, 'w', encoding='utf-8') as fh:
                json.dump(fields_meta, fh, indent=2, ensure_ascii=False)
            logger.info("Wrote fields list to %s", fields_path)
        except Exception as e:
            logger.warning("Failed to write fields .json for %s: %s", dataset_id, e)


    # Save full JSON dump
    full_path = outdir / "wq_datasets_full.json"
    with open(full_path, 'w', encoding='utf-8') as f:
        json.dump(all_data, f, indent=2, ensure_ascii=False)
    logger.info("Full JSON dump saved to %s", full_path)


if __name__ == "__main__":
    main()