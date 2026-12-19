#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
方舟标本局 · 学名核验脚本
把 data/species.json 里每条学名送 GBIF Backbone Taxonomy 的 match 端点，
输出匹配类型统计与可疑条目，结果写到 data/gbif-report.json。

用法：
    python3 tools/validate_gbif.py
    python3 tools/validate_gbif.py --workers 5

match 端点的返回含义（判读规则）：
    EXACT      学名精确匹配，可信
    FUZZY      只差词尾性别（-us/-a/-um）之类，仍是同一物种
    HIGHERRANK 只匹配到属/科，多为灭绝种、新拆分属，或该名录未收录
    NONE       拿不到结果。不代表物种不存在——本项必须人工复核：
               用 /v1/species/search?q=<学名> 检索一次再下结论。
"""
import argparse
import json
import os
import time
import urllib.error
import urllib.parse
import urllib.request
from collections import Counter
from concurrent.futures import ThreadPoolExecutor

UA = {"User-Agent": "ArkSpecimenBureau/1.0 (https://github.com/Eloco/ark-specimen-bureau)"}
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "data", "species.json")
OUT = os.path.join(ROOT, "data", "gbif-report.json")


def match(name):
    url = "https://api.gbif.org/v1/species/match?name=" + urllib.parse.quote(name)
    for i in range(3):
        try:
            req = urllib.request.Request(url, headers=UA)
            with urllib.request.urlopen(req, timeout=20) as r:
                j = json.load(r)
            return name, {"matchType": j.get("matchType"), "rank": j.get("rank"),
                          "status": j.get("status"), "accepted": j.get("scientificName")}
        except Exception:
            time.sleep(1 + i)
    return name, {"matchType": "ERR"}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--workers", type=int, default=5)
    a = ap.parse_args()

    rows = json.load(open(SRC))["rows"]
    names = sorted({r[1] for r in rows})
    print(f"{len(rows)} 张卡 / {len(names)} 个学名，开始核验…")

    out = {}
    with ThreadPoolExecutor(a.workers) as ex:
        for n, v in ex.map(match, names):
            out[n] = v

    c = Counter(v["matchType"] for v in out.values())
    syn = sum(1 for v in out.values() if v.get("status") == "SYNONYM")
    print("匹配结果：", dict(c))
    print("其中异名（建议按 GBIF 接受名展示）：", syn)

    bad = [(n, v) for n, v in out.items() if v["matchType"] in ("NONE", "ERR")]
    if bad:
        print("\n以下条目 match 端点无结果，需人工用 /v1/species/search 复核：")
        for n, v in bad:
            print("  -", n)

    meta = {"checked": len(names),
            "exact": c.get("EXACT", 0), "fuzzy": c.get("FUZZY", 0),
            "higherRank": c.get("HIGHERRANK", 0),
            "none": c.get("NONE", 0) + c.get("ERR", 0),
            "synonym": syn, "date": time.strftime("%Y-%m-%d")}
    json.dump({"meta": meta, "matches": out}, open(OUT, "w"), ensure_ascii=False, indent=1)
    print("\n报告写入", OUT)


if __name__ == "__main__":
    main()
