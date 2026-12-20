#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
方舟标本局 · 名录抓取（原生分布版）
生成 data/species.json：卡池按「该国原生物种」判定，而不是「在该国被拍到过」。

原理：
  iNaturalist 的 observations/species_counts 支持 native=true，
  它按该地 checklist 的 establishment_means 过滤，等价于「这个物种原生于这个地点」。
  再对结果里的 taxon 批量补 conservation_status / 图片 / 观测总数。

用法：
    pip install zhconv
    python3 tools/fetch_species.py             # 全部 33 国（限速 1.25s/请求）
    python3 tools/fetch_species.py --only CN    # 只补一个国家
    python3 tools/fetch_species.py --expand     # 只抓 NEW_CCS 新国家，与 data/existing-species.json
                                                # 按学名去重，写 new-rows.json（同行格式）+
                                                # meta.natives_updates_for_existing（老卡新增原生国）

输出 data/species.json：
  {"meta": {...}, "rows": [[zh, sci, cc, country, kind, iucn, photo, credit, pop, blurb, natives], ...]}
  最后一列 natives 是逗号分隔的原生国家码，前端用它决定这张卡进哪些国家的池子。
"""
import argparse
import json
import os
import re
import time
import unicodedata
import urllib.error
import urllib.parse
import urllib.request
from collections import Counter, defaultdict

try:
    import zhconv
except ImportError:
    raise SystemExit("需要 zhconv：pip install zhconv")

UA = {"User-Agent": "ArkSpecimenBureau/2.0 (https://github.com/Eloco/ark-specimen-bureau)"}
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CACHE = os.path.join(ROOT, "cache")
OUT = os.path.join(ROOT, "data", "species.json")

# 前 15 国为原有；后 18 国 place_id 于 2026-12-18 经 places/autocomplete 核验
# （place_type=12, admin_level=0；TR 需用 "Türkiye" 查询，id=7183）
PLACES = {"CN": 6903, "JP": 6737, "IN": 6681, "ID": 6966, "VN": 6847, "AU": 6744,
          "NZ": 6803, "IS": 7278, "ZA": 6986, "KE": 7042, "MG": 7783, "US": 1,
          "BR": 6878, "PE": 7513, "EC": 7512,
          "MX": 6793, "CA": 6712, "GB": 6857, "DE": 7207, "FR": 6753, "ES": 6774,
          "KR": 6891, "TH": 6967, "MY": 7155, "PH": 6873, "AR": 7190, "CL": 7182,
          "CO": 7196, "CR": 6924, "TZ": 7144, "TR": 7183, "RU": 7161, "EG": 7055}
CNAME = {"CN": "中国", "JP": "日本", "IN": "印度", "ID": "印度尼西亚", "VN": "越南",
         "AU": "澳大利亚", "NZ": "新西兰", "IS": "冰岛", "ZA": "南非", "KE": "肯尼亚",
         "MG": "马达加斯加", "US": "美国", "BR": "巴西", "PE": "秘鲁", "EC": "厄瓜多尔",
         "MX": "墨西哥", "CA": "加拿大", "GB": "英国", "DE": "德国", "FR": "法国",
         "ES": "西班牙", "KR": "韩国", "TH": "泰国", "MY": "马来西亚", "PH": "菲律宾",
         "AR": "阿根廷", "CL": "智利", "CO": "哥伦比亚", "CR": "哥斯达黎加",
         "TZ": "坦桑尼亚", "TR": "土耳其", "RU": "俄罗斯", "EG": "埃及"}
NEW_CCS = ["MX", "CA", "GB", "DE", "FR", "ES", "KR", "TH", "MY", "PH",
           "AR", "CL", "CO", "CR", "TZ", "TR", "RU", "EG"]
# iconic_taxa id, 每国目标保留数（通过中文名/图片过滤后计数）
# 扩容：爬行 20->40、两栖 14->35、昆虫 22->60、真菌 12->35、鱼类 10->40，
# 新增软体动物 47115（海洋贝类等）25、蛛形纲 47119 20
GROUPS = [(40151, 40),   # Mammalia 哺乳
          (3, 60),       # Aves 鸟
          (26036, 40),   # Reptilia 爬行
          (20978, 35),   # Amphibia 两栖
          (47158, 60),   # Insecta 昆虫
          (47126, 45),   # Plantae 植物
          (47170, 35),   # Fungi 真菌
          (47178, 40),   # Actinopterygii 鱼类
          (47115, 25),   # Mollusca 软体动物（海洋）
          (47119, 20)]   # Arachnida 蛛形纲
KIND = {"Mammalia": "动物", "Aves": "动物", "Reptilia": "动物", "Amphibia": "动物",
        "Insecta": "动物", "Plantae": "植物", "Fungi": "真菌", "Actinopterygii": "动物",
        "Mollusca": "动物", "Arachnida": "动物"}
OK = {"EX", "EW", "CR", "EN", "VU", "NT", "LC", "DD"}
BLOCK = {"Felis catus", "Canis lupus familiaris", "Columba livia", "Rattus norvegicus",
         "Rattus rattus", "Mus musculus", "Passer domesticus", "Bos taurus", "Gallus gallus",
         "Anas platyrhynchos", "Capra hircus", "Ovis aries", "Equus caballus", "Homo sapiens",
         "Sus scrofa", "Bubalus bubalis", "Cavia porcellus", "Oryctolagus cuniculus",
         "Streptopelia decaocto", "Apis mellifera", "Trachemys scripta", "Lithobates catesbeianus"}
REPL = {"𫚥": "虾", "𫚭": "鱲", "𫛭": "鵟", "𬶟": "鯻"}   # 扩展区汉字 -> 通用字（字体缺字）


def clean_name(s):
    s = unicodedata.normalize("NFKC", s or "").replace("\u3000", " ")
    for a, b in REPL.items():
        s = s.replace(a, b)
    return re.split(r"[（(／/·,，;；]|\s{1,}", s)[0].strip()


def cjk(s):
    return any("\u4e00" <= c <= "\u9fff" for c in (s or ""))


def get(url, tries=5):
    for i in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30) as r:
                return json.load(r)
        except urllib.error.HTTPError as e:
            if e.code == 429:                 # 限流：退避，不要在限流里加线程
                time.sleep(10 * (i + 1))
                continue
            time.sleep(2 * (i + 1))
        except Exception:
            time.sleep(2 * (i + 1))
    return None


def load(n, d):
    p = os.path.join(CACHE, n)
    return json.load(open(p)) if os.path.exists(p) else d


def save(n, o):
    os.makedirs(CACHE, exist_ok=True)
    json.dump(o, open(os.path.join(CACHE, n), "w"), ensure_ascii=False)


def accept(r, ids, cand):
    """通过过滤（种/亚种、有图、非 BLOCK、有中文名）才入池；返回是否新保留。"""
    t = r.get("taxon") or {}
    tid = str(t.get("id") or "")
    if not tid or t.get("rank") not in ("species", "subspecies"):
        return False
    if not t.get("default_photo") or t.get("name") in BLOCK:
        return False
    nm = t.get("preferred_common_name") or ""
    if not cjk(nm):
        return False
    ids.add(tid)
    cand.setdefault(tid, {
        "zh": clean_name(zhconv.convert(nm, "zh-cn")),
        "pop": r.get("count") or 0, "iconic": t.get("iconic_taxon_name"),
        "extinct": bool(t.get("extinct"))})
    return True


def collect(ccs, resume=False):
    """A. 每国 × 每类群拉原生种；B. 批量补详情。都有断点缓存。
    resume=True（--expand）时已完成的国家直接用缓存，断线可续跑。"""
    mem = load("membership.json", {})      # cc -> [taxon_id]
    cand = load("candidate.json", {})      # taxon_id -> 基础字段
    for cc in ccs:
        if resume and mem.get(cc):
            print("skip cached", cc, len(mem[cc]), flush=True)
            continue
        ids = set(mem.get(cc, [])) if not resume else set()
        pid = PLACES[cc]
        for iconic, n in GROUPS:
            # 多取候选再过滤，配额按过滤后保留数计（昆虫/鱼/真菌中文名覆盖低）
            q = {"place_id": pid, "per_page": min(200, max(n + 20, n * 3)),
                 "order": "desc", "quality_grade": "research", "locale": "zh",
                 "iconic_taxa": iconic, "native": "true"}
            d = get("https://api.inaturalist.org/v1/observations/species_counts?"
                    + urllib.parse.urlencode(q))
            kept = 0
            if d:
                for r in d.get("results", []):
                    if kept >= n:
                        break
                    if accept(r, ids, cand):
                        kept += 1
            print(".", end="", flush=True)
            time.sleep(1.25)
        # 受威胁物种单独抓一轮，避免被常见种挤掉（同样走过滤并登记 cand，
        # 旧版只加 ids 不登记 cand，build 时会被丢弃）
        q = {"place_id": pid, "per_page": 100, "order": "desc", "quality_grade": "research",
             "locale": "zh", "threatened": "true", "native": "true"}
        d = get("https://api.inaturalist.org/v1/observations/species_counts?"
                + urllib.parse.urlencode(q))
        kept = 0
        if d:
            for r in d.get("results", []):
                if kept >= 30:
                    break
                if accept(r, ids, cand):
                    kept += 1
        mem[cc] = sorted(ids)
        save("membership.json", mem)
        save("candidate.json", cand)
        print("|", cc, len(ids), flush=True)
        time.sleep(1.25)

    det = load("detail.json", {})
    todo = [i for i in cand if i not in det]
    for i in range(0, len(todo), 30):
        d = get("https://api.inaturalist.org/v1/taxa?id=" + ",".join(todo[i:i + 30]) + "&locale=zh")
        if d:
            for r in d.get("results", []):
                ph = r.get("default_photo") or {}
                det[str(r["id"])] = {
                    "name": r["name"], "common": r.get("preferred_common_name"),
                    "st": ((r.get("conservation_status") or {}).get("status") or ""),
                    "photo": ph.get("medium_url"), "credit": ph.get("attribution", ""),
                    "pop": r.get("observations_count", 0),
                    "extinct": bool(r.get("extinct")), "iconic": r.get("iconic_taxon_name")}
        save("detail.json", det)
        print(".", end="", flush=True)
        time.sleep(1.35)
    print()
    return mem, cand, det


def build(mem, cand, det, expand=False, ccs=None):
    order = list(PLACES)
    natives = defaultdict(list)
    for cc in order:                       # natives 按 PLACES 顺序合并
        for i in mem.get(cc, []):
            natives[i].append(cc)

    existing_sci, existing_rows = set(), 0
    if expand:
        ep = os.path.join(ROOT, "data", "existing-species.json")
        erows = json.load(open(ep))["rows"]
        existing_rows = len(erows)
        existing_sci = {r[1].strip().lower() for r in erows if len(r) > 1 and r[1]}

    rows, seen = [], set()
    natives_updates = {}                   # 老卡 sci -> 新增原生国家码
    by_cc_iconic = defaultdict(Counter)    # 新行按原生国 × iconic 计数
    by_cc_kind = defaultdict(Counter)
    dup_existing = 0
    for tid, c in cand.items():
        d = det.get(tid)
        nat = natives.get(tid, [])
        if expand:
            nat = [cc for cc in nat if cc in (ccs or NEW_CCS)]
        if not d or not d.get("photo") or not nat or d["name"] in seen:
            continue
        seen.add(d["name"])
        if expand and d["name"].strip().lower() in existing_sci:
            dup_existing += 1
            natives_updates[d["name"]] = nat
            continue
        st = (d.get("st") or "").upper()
        if st == "EXTINCT":
            st = "EX"
        if st not in OK:
            st = "EX" if (d.get("extinct") or c.get("extinct")) else "NE"
        zh = d.get("common") or c["zh"]
        zh = clean_name(zhconv.convert(zh, "zh-cn")) if cjk(zh) else c["zh"]
        cc0 = nat[0]
        iconic = d.get("iconic") or c.get("iconic") or "Unknown"
        kind = KIND.get(iconic, "动物")
        rows.append([zh, d["name"], cc0, CNAME[cc0], kind, st,
                     d["photo"], d.get("credit") or "",
                     max(d.get("pop") or 0, c.get("pop") or 0), "", ",".join(nat)])
        for cc in nat:
            by_cc_iconic[cc][iconic] += 1
            by_cc_kind[cc][kind] += 1

    rows.sort(key=lambda r: (order.index(r[2]), -int(r[8])))
    pc = Counter()
    for r in rows:
        for cc in r[10].split(","):
            pc[cc] += 1
    meta = {"source": "iNaturalist v1 native=true", "date": time.strftime("%Y-%m-%d")}
    out = OUT
    if expand:
        out = os.path.join(ROOT, "new-rows.json")
        meta.update({
            "mode": "expand-new-countries-only",
            "new_countries": {cc: {"place_id": PLACES[cc], "zh": CNAME[cc]}
                              for cc in (ccs or NEW_CCS)},
            "total_countries_after_merge": len(PLACES),
            "groups_iconic_quota": {str(k): v for k, v in GROUPS},
            "existing_rows": existing_rows,
            "new_rows": len(rows),
            "deduped_vs_existing_sci": dup_existing,
            "pool_size_by_new_country_new_rows_only": dict(pc),
            "by_country_iconic_new_rows": {cc: dict(by_cc_iconic[cc])
                                           for cc in (ccs or NEW_CCS)},
            "by_country_kind_new_rows": {cc: dict(by_cc_kind[cc])
                                         for cc in (ccs or NEW_CCS)},
            "natives_updates_for_existing": natives_updates,
            "note": "rows 已按学名与 existing 去重、natives 已跨新国家合并；"
                    "合并时另把 natives_updates_for_existing 的国家码并入对应老卡 natives，"
                    "新国家池子才完整。credit 为 iNaturalist default_photo attribution 原文。"})
    os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
    json.dump({"meta": meta, "rows": rows}, open(out, "w"),
              ensure_ascii=False, separators=(",", ":"))
    print("写出", len(rows), "条 ->", out)
    print("pool(new rows only)", dict(pc))
    print("kind", Counter(r[4] for r in rows))
    print("iucn", Counter(r[5] for r in rows))
    if expand:
        print("deduped_vs_existing", dup_existing,
              "natives_updates", len(natives_updates))
        for cc in (ccs or NEW_CCS):
            print(cc, CNAME[cc], "pool_new", pc.get(cc, 0),
                  dict(by_cc_iconic[cc]))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", nargs="*", help="只跑指定国家码，如 --only CN JP")
    ap.add_argument("--expand", action="store_true",
                    help="只抓 NEW_CCS，与 data/existing-species.json 去重写 new-rows.json")
    a = ap.parse_args()
    print("提示：EX 与部分旗舰卡来自人工精选层，不在本脚本产出内。")
    if a.expand:
        ccs = a.only or NEW_CCS
        build(*collect(ccs, resume=True), expand=True, ccs=ccs)
    else:
        build(*collect(a.only or list(PLACES)))
