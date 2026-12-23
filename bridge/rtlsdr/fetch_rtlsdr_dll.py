#!/usr/bin/env python3
"""
Download the official RTL-SDR Blog V3 / V4 Windows x64 driver DLLs (rtlsdr.dll + companions)
from https://github.com/rtlsdrblog/rtl-sdr-blog/releases into bridge/rtlsdr/win64/.

Changelog (UTC):
- 2026-12-14T21:10:00Z: Created (branch rtl-sdr-support). Used both by the Windows desktop
  installer CI workflow (.github/workflows/desktop-build.yml) and by developers running `npm run dev`.
"""

import io
import json
import os
import sys
import urllib.request
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
OUT_DIR = os.path.join(HERE, "win64")
RELEASE_API = "https://api.github.com/repos/rtlsdrblog/rtl-sdr-blog/releases/latest"
FALLBACK_ZIP = "https://github.com/rtlsdrblog/rtl-sdr-blog/releases/latest/download/Release.zip"


def _download(url: str) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": "SDRME-SDR-Driver-Fetcher"})
    with urllib.request.urlopen(req, timeout=60) as resp:
        return resp.read()


def _resolve_zip_url() -> str:
    try:
        meta = json.loads(_download(RELEASE_API).decode("utf-8"))
        for asset in meta.get("assets", []):
            name = str(asset.get("name", ""))
            if name.lower().endswith(".zip") and "release" in name.lower():
                return str(asset["browser_download_url"])
        for asset in meta.get("assets", []):
            name = str(asset.get("name", ""))
            if name.lower().endswith(".zip"):
                return str(asset["browser_download_url"])
    except Exception as exc:
        print(f"[fetch_rtlsdr_dll] GitHub API lookup failed ({exc}); using fallback URL", flush=True)
    return FALLBACK_ZIP


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    url = _resolve_zip_url()
    print(f"[fetch_rtlsdr_dll] Downloading {url} ...", flush=True)
    raw = _download(url)

    extracted = []
    with zipfile.ZipFile(io.BytesIO(raw)) as zf:
        names = zf.namelist()
        # Prefer x64/*.dll; fallback to any root-level *.dll if layout differs
        x64_dlls = [n for n in names if "/x64/" in f"/{n.lower()}" and n.lower().endswith(".dll")]
        if not x64_dlls:
            x64_dlls = [n for n in names if n.lower().startswith("x64/") and n.lower().endswith(".dll")]
        if not x64_dlls:
            x64_dlls = [n for n in names if n.lower().endswith(".dll") and "/x86/" not in f"/{n.lower()}"]

        for entry in x64_dlls:
            base = os.path.basename(entry)
            if not base:
                continue
            dest = os.path.join(OUT_DIR, base)
            with open(dest, "wb") as f:
                f.write(zf.read(entry))
            extracted.append(base)

    if not any(f.lower() == "rtlsdr.dll" for f in extracted):
        sys.exit(f"[fetch_rtlsdr_dll] ERROR: rtlsdr.dll not found in {url} (extracted: {extracted})")

    print(f"[fetch_rtlsdr_dll] Installed into {OUT_DIR}: {', '.join(sorted(extracted))}", flush=True)


if __name__ == "__main__":
    main()
