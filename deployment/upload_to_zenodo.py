#!/usr/bin/env python3
"""Create a Zenodo deposition, upload the archive, and optionally publish.

Requires ZENODO_TOKEN in the environment. Review the metadata first.
The script prints the deposition URL and, after --publish, the DOI.
"""
import argparse, json, os, sys, urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ARCHIVE = ROOT / "exports/coldstart_splits_v1.2-full-grid.tar.gz"
METADATA = ROOT / "deployment/zenodo_metadata.json"
API = "https://zenodo.org/api/deposit/depositions"


def call(url, token, method="GET", data=None, content_type="application/json"):
    req = urllib.request.Request(url, data=data, method=method)
    req.add_header("Authorization", f"Bearer {token}")
    req.add_header("Content-Type", content_type)
    with urllib.request.urlopen(req) as r:
        return json.loads(r.read().decode())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--publish", action="store_true", help="publish after upload (irreversible)")
    args = ap.parse_args()
    token = os.environ.get("ZENODO_TOKEN", "")
    if not token:
        sys.exit("Set ZENODO_TOKEN first")
    if not ARCHIVE.exists():
        sys.exit(f"Missing archive: {ARCHIVE}")
    meta = json.loads(METADATA.read_text())
    dep = call(API, token, method="POST", data=b"{}")
    dep_id = dep["id"]
    print("Deposition:", dep["links"]["html"])
    files_url = dep["links"]["files"]
    boundary = "----zenodo-boundary"
    body = b""
    body += f"--{boundary}\r\n".encode()
    body += f'Content-Disposition: form-data; name="file"; filename="{ARCHIVE.name}"\r\n'.encode()
    body += b"Content-Type: application/gzip\r\n\r\n"
    body += ARCHIVE.read_bytes()
    body += f"\r\n--{boundary}--\r\n".encode()
    req = urllib.request.Request(files_url, data=body, method="POST")
    req.add_header("Authorization", f"Bearer {token}")
    req.add_header("Content-Type", f"multipart/form-data; boundary={boundary}")
    with urllib.request.urlopen(req) as r:
        print("Uploaded:", r.status)
    meta_url = dep["links"]["self"]
    call(meta_url, token, method="PUT", data=json.dumps(meta).encode())
    print("Metadata set.")
    if args.publish:
        pub = call(dep["links"]["publish"], token, method="POST", data=b"")
        print("DOI:", pub.get("doi"))
    else:
        print("Draft only. Review, then publish in Zenodo or rerun with --publish.")


if __name__ == "__main__":
    main()
