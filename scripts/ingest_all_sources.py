"""
OULAD Multi-Source Ingestion & Comparative Analysis
Fetches data from all 4 sources and profiles each.
"""
import os
import sys
import json
import zipfile
import io
import hashlib
import requests
import pandas as pd
import pyreadr
from pathlib import Path

BASE = Path("/Users/melihtakyaci/FSHAkademi/data")

# ──────────────────────────────────────────────────
# SOURCE 1: KMi Portal (Official CSV ZIP)
# ──────────────────────────────────────────────────
def ingest_source1():
    dest = BASE / "source1_kmi"
    url = "https://analyse.kmi.open.ac.uk/open_dataset/download"
    print("[Source 1] Downloading KMi ZIP archive...")
    try:
        r = requests.get(url, timeout=120, allow_redirects=True)
        r.raise_for_status()
        z = zipfile.ZipFile(io.BytesIO(r.content))
        z.extractall(dest)
        print(f"[Source 1] Extracted {len(z.namelist())} files to {dest}")
        return {"status": "ok", "files": z.namelist(), "size_bytes": len(r.content)}
    except Exception as e:
        print(f"[Source 1] Error: {e}")
        return {"status": "error", "error": str(e)}

# ──────────────────────────────────────────────────
# SOURCE 2: UCI ML Repository (via ucimlrepo)
# ──────────────────────────────────────────────────
def ingest_source2():
    dest = BASE / "source2_uci"
    print("[Source 2] Fetching via ucimlrepo API...")
    try:
        from ucimlrepo import fetch_ucirepo
        oulad = fetch_ucirepo(id=349)

        result = {
            "status": "ok",
            "metadata_keys": list(oulad.metadata.keys()) if hasattr(oulad.metadata, 'keys') else str(type(oulad.metadata)),
            "data_keys": list(oulad.data.keys()) if hasattr(oulad.data, 'keys') else str(type(oulad.data)),
            "variables": None,
        }

        if hasattr(oulad, 'variables') and oulad.variables is not None:
            if isinstance(oulad.variables, pd.DataFrame):
                result["variables"] = oulad.variables.to_dict(orient='records')
                oulad.variables.to_csv(dest / "uci_variables.csv", index=False)
            else:
                result["variables"] = str(oulad.variables)

        if hasattr(oulad, 'data'):
            d = oulad.data
            if hasattr(d, 'features') and d.features is not None:
                d.features.to_csv(dest / "uci_features.csv", index=False)
                result["features_shape"] = d.features.shape
                result["features_columns"] = list(d.features.columns)
                result["features_dtypes"] = d.features.dtypes.astype(str).to_dict()
                result["features_nulls"] = d.features.isnull().sum().to_dict()
                print(f"[Source 2] Features: {d.features.shape}")
            if hasattr(d, 'targets') and d.targets is not None:
                d.targets.to_csv(dest / "uci_targets.csv", index=False)
                result["targets_shape"] = d.targets.shape
                result["targets_columns"] = list(d.targets.columns)
                print(f"[Source 2] Targets: {d.targets.shape}")
            if hasattr(d, 'original') and d.original is not None:
                d.original.to_csv(dest / "uci_original.csv", index=False)
                result["original_shape"] = d.original.shape
                result["original_columns"] = list(d.original.columns)
                print(f"[Source 2] Original: {d.original.shape}")
            if hasattr(d, 'ids') and d.ids is not None:
                d.ids.to_csv(dest / "uci_ids.csv", index=False)
                result["ids_shape"] = d.ids.shape
                result["ids_columns"] = list(d.ids.columns)
                print(f"[Source 2] IDs: {d.ids.shape}")

        # Also grab metadata
        if hasattr(oulad, 'metadata'):
            meta = oulad.metadata
            meta_info = {}
            for k in ['uci_id', 'name', 'abstract', 'num_instances', 'num_features',
                       'has_missing_values', 'characteristics', 'subject_area', 'feature_types']:
                if isinstance(meta, dict):
                    meta_info[k] = meta.get(k)
                elif hasattr(meta, k):
                    meta_info[k] = getattr(meta, k)
            result["metadata_summary"] = meta_info

        return result
    except Exception as e:
        print(f"[Source 2] Error: {e}")
        import traceback; traceback.print_exc()
        return {"status": "error", "error": str(e)}

# ──────────────────────────────────────────────────
# SOURCE 3: GitHub R Package (.RData files)
# ──────────────────────────────────────────────────
def ingest_source3():
    dest = BASE / "source3_github"
    print("[Source 3] Fetching GitHub .RData files...")

    # Get repository file listing via GitHub API
    api_url = "https://api.github.com/repos/jakubkuzilek/oulad/contents/data"
    try:
        r = requests.get(api_url, timeout=30)
        r.raise_for_status()
        files = r.json()
        rdata_files = [f for f in files if f['name'].endswith('.rda') or f['name'].endswith('.RData') or f['name'].endswith('.rdata')]

        result = {"status": "ok", "files_found": [f['name'] for f in rdata_files], "tables": {}}

        for f in rdata_files:
            dl_url = f['download_url']
            print(f"  Downloading {f['name']}...")
            resp = requests.get(dl_url, timeout=60)
            fpath = dest / f['name']
            fpath.write_bytes(resp.content)

            # Parse .rda file
            try:
                rdata = pyreadr.read_r(str(fpath))
                for tbl_name, df in rdata.items():
                    result["tables"][tbl_name] = {
                        "source_file": f['name'],
                        "shape": df.shape,
                        "columns": list(df.columns),
                        "dtypes": df.dtypes.astype(str).to_dict(),
                        "nulls": df.isnull().sum().to_dict(),
                        "head": df.head(3).to_dict(orient='records'),
                    }
                    df.to_csv(dest / f"{tbl_name}.csv", index=False)
                    print(f"    -> {tbl_name}: {df.shape}")
            except Exception as e:
                result["tables"][f['name']] = {"error": str(e)}

        return result
    except Exception as e:
        print(f"[Source 3] Error: {e}")
        import traceback; traceback.print_exc()
        return {"status": "error", "error": str(e)}

# ──────────────────────────────────────────────────
# SOURCE 4: Mashup .RData
# ──────────────────────────────────────────────────
def ingest_source4():
    dest = BASE / "source4_mashup"
    url = "http://kmi-web29.open.ac.uk:8080/resources/documents/mashupData.RData"
    print("[Source 4] Downloading mashup RData file...")
    try:
        r = requests.get(url, timeout=30)
        r.raise_for_status()
        fpath = dest / "mashupData.RData"
        fpath.write_bytes(r.content)

        rdata = pyreadr.read_r(str(fpath))
        result = {"status": "ok", "tables": {}}
        for tbl_name, df in rdata.items():
            result["tables"][tbl_name] = {
                "shape": df.shape,
                "columns": list(df.columns),
                "dtypes": df.dtypes.astype(str).to_dict(),
                "nulls": df.isnull().sum().to_dict(),
                "head": df.head(3).to_dict(orient='records'),
            }
            df.to_csv(dest / f"{tbl_name}.csv", index=False)
            print(f"  -> {tbl_name}: {df.shape}")

        return result
    except requests.exceptions.ConnectionError:
        print("[Source 4] Connection refused - server likely offline")
        return {"status": "unavailable", "error": "Connection refused - internal OU server not publicly accessible"}
    except requests.exceptions.Timeout:
        print("[Source 4] Request timed out")
        return {"status": "unavailable", "error": "Timeout - server not responsive"}
    except Exception as e:
        print(f"[Source 4] Error: {e}")
        return {"status": "error", "error": str(e)}


if __name__ == "__main__":
    results = {}

    # Run ingestions
    results["source1"] = ingest_source1()
    results["source2"] = ingest_source2()
    results["source3"] = ingest_source3()
    results["source4"] = ingest_source4()

    # Save results
    out = BASE / "ingestion_results.json"

    # Convert tuples to lists for JSON serialization
    def convert(o):
        if isinstance(o, tuple):
            return list(o)
        raise TypeError(f"Not serializable: {type(o)}")

    with open(out, 'w') as f:
        json.dump(results, f, indent=2, default=convert)

    print(f"\n{'='*60}")
    print(f"Ingestion complete. Results saved to {out}")
    for src, res in results.items():
        print(f"  {src}: {res.get('status', 'unknown')}")
