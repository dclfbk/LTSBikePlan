#!/usr/bin/env python3
"""Prints every comune NOT YET recorded in data/_cache/comuni_progress.tsv -
the actual "still needs recomputing with current code" list, as opposed
to build_comuni_stats.py's raw-data/-folder-vs-pmtiles split (see that
script's own docstring), which answers a different question entirely
(where a comune's stats come from, not whether it's been redone).

Run this on whichever machine is actually running
scripts/reprocess_italia_low_resource.sh (comuni_progress.tsv lives next
to that machine's own data dir) - not on the server, unless you're running
the reprocess script there too.

Prints one "istat<TAB>name<TAB>slug<TAB>prov_istat_code" line per missing
comune, sorted by provincia so you can pass the ones you want straight to
reprocess_italia_low_resource.sh's own province-code arguments.

Usage: PYTHONPATH=code python3 scripts/list_missing_comuni.py [data_dir]
"""
from __future__ import annotations

import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "code"))

from ltsbikeplan.services.area_index_service import AreaResolver


def main() -> None:
    repo_root = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
    data_dir = sys.argv[1] if len(sys.argv) > 1 else os.environ.get("LTSBP_DATA_DIR", os.path.join(repo_root, "data"))
    progress_path = os.path.join(data_dir, "_cache", "comuni_progress.tsv")

    done = set()
    if os.path.exists(progress_path):
        with open(progress_path) as f:
            for line in f:
                parts = line.rstrip("\n").split("\t")
                if parts and parts[0]:
                    done.add(parts[0])
    print(f"{len(done)} comuni recorded as done in {progress_path}.", file=sys.stderr)

    resolver = AreaResolver(cache_dir=data_dir)
    comuni = resolver.list_areas("comune")
    print(f"{len(comuni)} comuni total.", file=sys.stderr)

    index_path = os.path.join(data_dir, "_cache", "osmit_index", "limits_IT_municipalities.json")
    with open(index_path) as f:
        raw_index = json.load(f)
    prov_by_istat = {}
    for g in raw_index["objects"][list(raw_index["objects"])[0]]["geometries"]:
        prov_by_istat[g["properties"]["istat"]] = g["properties"].get("prov_istat_code", "?")

    missing = [c for c in comuni if c["istat"] not in done]
    missing.sort(key=lambda c: (prov_by_istat.get(c["istat"], "?"), c["istat"]))
    print(f"{len(missing)} comuni still missing.", file=sys.stderr)

    for c in missing:
        print(f"{c['istat']}\t{c['name']}\t{c['slug']}\t{prov_by_istat.get(c['istat'], '?')}")


if __name__ == "__main__":
    main()
