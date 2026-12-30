"""Fetch the open-access PLOS dengue/climate supplement through PMC's AWS dataset.

Article:
Alam et al. (2025), PLOS ONE, doi:10.1371/journal.pone.0323238
PMCID: PMC12360610
Supporting file: pone.0323238.s001.xlsx

PMC's August-2026 dataset layout is discovered rather than hard-coded:
1) list version prefixes for the PMCID;
2) inspect each version's JSON metadata;
3) locate media_urls ending in the requested supplement name;
4) download and verify non-empty content.

No authentication is required by PMC for the public dataset.
"""
from __future__ import annotations
import argparse
import json
from pathlib import Path
from urllib.parse import urlencode
import xml.etree.ElementTree as ET
import requests

BUCKET = "https://pmc-oa-opendata.s3.amazonaws.com"
PMCID = "PMC12360610"
TARGET_BASENAME = "pone.0323238.s001.xlsx"

def _get(url: str, timeout=90):
    r = requests.get(url, timeout=timeout)
    r.raise_for_status()
    return r

def list_versions(pmcid: str = PMCID):
    qs = urlencode({
        "list-type": "2",
        "prefix": pmcid + ".",
        "delimiter": "/",
    })
    xml = _get(f"{BUCKET}/?{qs}").text
    root = ET.fromstring(xml)
    ns = {"s3": "http://s3.amazonaws.com/doc/2006-03-01/"}
    out = []
    for el in root.findall(".//s3:CommonPrefixes/s3:Prefix", ns):
        if el.text:
            out.append(el.text.rstrip("/"))
    return out

def metadata_for(version_prefix: str):
    # The updated PMC layout stores metadata both inside the article prefix and
    # under /metadata. The in-prefix object is used here.
    url = f"{BUCKET}/{version_prefix}/{version_prefix}.json"
    return _get(url).json()

def find_media_url(target_basename: str = TARGET_BASENAME):
    versions = list_versions()
    if not versions:
        raise RuntimeError(f"No PMC AWS article versions found for {PMCID}")
    hits = []
    for version in versions:
        md = metadata_for(version)
        for item in md.get("media_urls", []) or []:
            # media_urls may be strings or richer objects depending on metadata revision.
            if isinstance(item, str):
                url = item
            elif isinstance(item, dict):
                url = item.get("url") or item.get("href") or item.get("media_url")
            else:
                url = None
            if url and url.split("?", 1)[0].endswith("/" + target_basename):
                hits.append((version, url))
    if not hits:
        raise RuntimeError(
            f"Could not locate {target_basename} in media_urls for versions {versions}"
        )
    # Prefer the last discovered version only after metadata inspection.
    return hits[-1]

def download(output: str):
    version, url = find_media_url()
    r = _get(url)
    if len(r.content) < 1024:
        raise RuntimeError("Downloaded supplement is unexpectedly small.")
    path = Path(output)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(r.content)
    return path, version, url

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument(
        "--output",
        default="data/external/pone.0323238.s001.xlsx",
    )
    args = ap.parse_args()
    path, version, url = download(args.output)
    print(f"saved={path}")
    print(f"pmc_version={version}")
    print(f"source={url}")
