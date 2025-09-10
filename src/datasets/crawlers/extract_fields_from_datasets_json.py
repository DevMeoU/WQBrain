#!/usr/bin/env python3
"""
Read a saved data-fields JSON (datasets.json) and extract field ids grouped by dataset id.
Match datasets to the project's target output filenames and write per-file CSV/JSON lists.

Usage:
  python extract_fields_from_datasets_json.py --input datasets.json --outdir ..

"""
import argparse
import json
import csv
from pathlib import Path
from collections import defaultdict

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


def normalize(s: str) -> str:
    return ''.join([c.lower() for c in s if c.isalnum() or c.isspace()]).strip()


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--input', default='datasets.json')
    p.add_argument('--outdir', default='..')
    args = p.parse_args()

    inp = Path(args.input)
    outdir = Path(args.outdir)
    outdir.mkdir(parents=True, exist_ok=True)

    if not inp.exists():
        print(f"Input file {inp} not found")
        return

    data = json.loads(inp.read_text(encoding='utf-8'))
    items = data.get('results') or data.get('items') or []

    # group fields by dataset id and name
    datasets = {}  # id -> {name, fields:[{id,desc,..}]}
    for it in items:
        ds = it.get('dataset') or {}
        ds_id = ds.get('id') or 'unknown'
        ds_name = ds.get('name') or ds_id
        if ds_id not in datasets:
            datasets[ds_id] = {'name': ds_name, 'fields': []}
        datasets[ds_id]['fields'].append({
            'id': it.get('id'),
            'description': it.get('description'),
            'type': it.get('type'),
            'coverage': it.get('coverage'),
        })

    # build simple match from TARGET_FILES keys -> dataset ids
    mapping = defaultdict(list)  # target_key -> list of dataset ids
    # create searchable map of dataset names
    name_map = {k: normalize(v['name']) for k, v in datasets.items()}

    for target_key in TARGET_FILES.keys():
        tnorm = normalize(target_key)
        # direct name contains or token match
        for ds_id, meta in datasets.items():
            dnorm = normalize(meta['name'])
            if tnorm in dnorm or dnorm in tnorm:
                mapping[target_key].append(ds_id)
        # fallback: match by common tokens
        if not mapping[target_key]:
            for ds_id, meta in datasets.items():
                dnorm = normalize(meta['name'])
                if any(tok in dnorm for tok in [tnorm.lower(), 'price', 'volume', 'analyst', 'fundamental', 'news', 'sentiment', 'social']):
                    if target_key.lower().split('fund')[0] in dnorm or any(tok in dnorm for tok in [tnorm, 'price', 'analyst', 'news', 'sentiment', 'social']):
                        mapping[target_key].append(ds_id)

    # write mapping summary
    summary = outdir / 'dataset_id_mapping.json'
    summary.write_text(json.dumps(mapping, indent=2), encoding='utf-8')
    print(f"Wrote mapping summary to {summary}")

    # For each target, write a CSV/JSON of field ids
    for target_key, file_name in TARGET_FILES.items():
        ds_ids = mapping.get(target_key) or []
        if not ds_ids:
            print(f"No dataset ids matched for {target_key}")
            continue
        rows = []
        for dsid in ds_ids:
            meta = datasets.get(dsid)
            if not meta:
                continue
            for f in meta['fields']:
                rows.append({'dataset_id': dsid, 'dataset_name': meta['name'], 'field_id': f['id'], 'description': f.get('description'), 'type': f.get('type'), 'coverage': f.get('coverage')})

        if not rows:
            print(f"No fields found for target {target_key}")
            continue

        out_csv = outdir / file_name
        with open(out_csv, 'w', newline='', encoding='utf-8') as fh:
            writer = csv.DictWriter(fh, fieldnames=['dataset_id', 'dataset_name', 'field_id', 'description', 'type', 'coverage'])
            writer.writeheader()
            for r in rows:
                writer.writerow(r)

        out_json = outdir / (file_name + '.fields.json')
        out_json.write_text(json.dumps(rows, indent=2, ensure_ascii=False), encoding='utf-8')
        print(f"Wrote {len(rows)} fields for target {target_key} -> {out_csv}")


if __name__ == '__main__':
    main()
