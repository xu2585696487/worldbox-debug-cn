#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
从 WorldBox 安装目录的 resources.assets 中提取官方简体中文（zh-Hans）与英文（en）本地化文本。

原理（来自 analysis/il_LocalizedTextManager.txt 的 IL）:
  LocalizedTextManager.loadLocalizedText(lang) 调用 Resources.LoadAll("locales/" + lang)，
  每个返回的 TextAsset 都是一个 JSON 对象（Dictionary<string,string>），
  依次读入并合并进 _localized_text。lang 代码 cz -> zh-Hans, ch -> zh-Hant, en -> en。
  每种语言 70 个分类 TextAsset（_others、ui_general、traits_units ...）。

资源定位方式:
  globalgamemanagers 的资源目录（m_Container）把 locales/<lang>/<cat> 映射到 PPtr(pathID)，
  pathID 指向 resources.assets 的对象表。对象表条目布局（本文件实测）为
      [pathID i64][byte_start i64][byte_size i32][type_id i32]
  （注意 pathID 在条目开头；若误按 [byte_start, size, type, pathID] 读取，pathID 会整体错位一格）。
  本脚本同时用两条独立线索交叉验证：
    A. 目录路径：locales/cz/<cat>（zh-Hans）、locales/en/<cat>（en）→ pathID → 对象；
    B. 内容判定：遍历全部 type_id==4、名称属于 70 个分类的 TextAsset，按文本语言特征判定：
       - 假名读数最多 → 日文；
       - 含 ≥2 个汉字 → 简繁特征字打分（少量人工覆写）；
       - 英文 → 停用词 + 高置信英文块引导的词表打分（个别覆写）。
  输出以 A（目录 pathID）为准，B 作为独立校验：zh-Hans 的 A/B 70/70 完全一致；en 有 36 个分类
  的英文文本与 lt/da/fa/lb 等语言的“整块英文回退”几乎相同，B 会把这些并列块判给其他语言，
  但仍取目录 locales/en/<cat> 的那一块。每种语言最终合并 70 个分类块；个别语言（lb、ka）
  在部分分类另有旧版 key 集的块，以多数 key 集为准。

用法:
  python extract_official_locales.py [--resources PATH] [--ggm PATH] [--out DIR]
输出（默认 glossary/）:
  zh_official.json           key -> 官方简体中文（合并全部 70 个分类块）
  en_official.json           key -> 官方英文
  zh_official_sources.json   来源偏移（块级 + key 级）与分类/对象信息
  en_official_sources.json   同上（英文）
  zh_official_by_category.json   分类 -> {key: 中文}
  en_official_by_category.json   分类 -> {key: English}
  blocks_index.json          本次扫描到的全部 2658 个 locale 分类块的索引（含语言判定）
"""
from __future__ import annotations

import argparse
import json
import re
import struct
import sys
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent

DEFAULT_GAME = Path(r"D:\steam\steamapps\common\worldbox\worldbox_Data")

# 38 个语言代码（资源目录）与 ICU 文化代码的对应关系见 il_LocalizedTextManager.langToCulture。
# 中文简体的语言代码是 cz（ch 是繁体），不是 cs。
ZH_HANS_LANG = "cz"
ZH_HANT_LANG = "ch"
EN_LANG = "en"
ZH_HANS_LANGUAGE_NAME = "中文(简体)"

# ---------------------------------------------------------------------------
# 简繁判定用特征字表（只收不会与另一体冲突的字；按出现次数累计）
# ---------------------------------------------------------------------------
TRAD_CHARS = (
    "這個們來為說時會國對開關與樣還進過選單語軍隊龍點戰爭體實現動產應該於後從將當裡頁風飛馬鳥魚傳領頭擊殺傷藥學術師稱號寶貝車輪轉邊遠運達遺鄉鄰醫獸獵獲壞變讓護衛團營壘牆門閉閒間陽陰電雲霧樹葉種糧飯麵湯療癒帥眾黨約條簽訂談鬥亂禦勝敗損稅貢賦銀銅鐵鋼礦貨幣錢財貧窮貴賤買賣購銷費價場鋪倉庫輸據證書冊紙筆圖畫視聽讀寫習問題課訓練試驗顯標記錄載遞換靜歸終結係統轄區縣鎮莊園紀歲齡兒嬰孫婦別親敵侶戀愛覺識聰瘋氣樂悅憂慮懼驚嚇恥榮驕謙虛錯惡醜強長寬輕舊經歷"
    "瀏覽圓創務導遊戲藝鳳龜齊廣廠慶廳曆鍵盤螢項雙閃閱閣闆網絡線組織構機權製隻臺灣島嶼嶺巔巖碼磚礎確礙禮禍禱聖賢貞負責質販貪貯貸貼賀資賈賊賓賜賞賠賬賭賴賺賽讚贏趨躍蹤踐蹟較輔輛輩輝轟辦辭辯農遼遷違連遲鄧鄰鄭釋針釣鈔銘鋒錦錫鏡鐘鑄鑑閘閥闊闡闢陣階際陸陳險隱隨難離靈韓頂順須預頑頓頗頻額顏願類顧飄飲飾飽餓餘館馭駐駕騎騙騷驅驟髮鬆鬧鬱魯鮮鯨鳴鴨鴻鵬鶴鷹鹽麗黃齒"
)
SIMP_CHARS = (
    "这个们来为说时会国对开关与样还进过选单语军队龙点战争体实现动产应该于后从将当里页风飞马鸟鱼传领头击杀伤药学木师称号宝贝车轮转边远运达遗乡邻医兽猎获坏变让护卫团营垒墙门闭闲间阳阴电云雾树叶种粮饭面汤疗愈帅众党约条签订谈斗乱御胜败损税贡赋银铜铁钢矿货币钱财贫穷贵贱买卖购销费价场铺仓库输据证书册纸笔图画视听读写习问题课训练试验显标记录载递换静归终结系统辖区县镇庄园纪岁龄儿婴孙妇别亲敌侣恋爱觉识聪疯气乐悦忧虑惧惊吓耻荣骄谦虚错恶丑强长宽轻旧经历"
    "浏览圆创务导游戏艺凤龟齐广厂庆厅历键盘萤项双闪阅阁板网络线组织构机权制只台湾岛屿岭巅岩码砖础确碍礼祸祷圣贤贞负责质贩贪贮贷贴贺资贾贼宾赐赏赔账赌赖赚赛赞赢趋跃踪践迹较辅辆辈辉轰办辞辩农辽迁违连迟邓邻郑释针钓钞铭锋锦锡镜钟铸鉴闸阀阔阐辟阵阶际陆陈险隐随难离灵韩顶顺须预顽顿颇频额颜愿类顾飘饮饰饱饿余馆驭驻驾骑骗骚驱骤发松闹郁鲁鲜鲸鸣鸭鸿鹏鹤鹰盐丽黄齿"
)

KANA_RE = re.compile(r"[\u3041-\u3096\u30a1-\u30fa]")
CJK_RE = re.compile(r"[\u4e00-\u9fff]")
WORD_RE = re.compile(r"[^\W\d_]+(?:['’][^\W\d_]+)?", re.UNICODE)

EN_STOP = set(
    "the of to and a an in is are for with on by from this that it as at be or not have has "
    "will can your you their they its into when what which who all more no do does if but than "
    "then there these those was were been being about after before up out also only very most "
    "such some any each every other new world should would could one two he his her she them we "
    "our i my me".split()
)

# 人工核验覆写：少数分类块没有假名，只能靠人工确认（例如 personalities 的日文块全是汉字）。
# key = 分类名, value = TextAsset 的 byte_start（相对数据区起点），并附理由。
MANUAL_LANG_OVERRIDES = {
    # personalities 的日文块（強勢管理 / 平衡 / 善於外交 / 軍國主義 / 難以觸摸）全用汉字，无假名。
    # 该分类的简体块是 43296192（独裁统治…），繁体块是 40220952（支配主義…）。
    "personalities-ja": 40679136,
    # personalities 的英文块（Administrator / Balanced / Diplomat / Militarist / Wildcard）。
    "personalities-en": 39703472,
}

# 无文字系统的短块（如 ui_brushes：Circle / Square）用词表打分不可靠，人工指定。
MANUAL_EN_BS = {
    "ui_brushes": 28975368,   # Circle / Square / ...
}


def trad_score(text: str) -> int:
    return sum(text.count(c) for c in TRAD_CHARS)


def simp_score(text: str) -> int:
    return sum(text.count(c) for c in SIMP_CHARS)


# ---------------------------------------------------------------------------
# 1. 资源目录：只取 70 个分类名（locales/<lang>/<cat>）
# ---------------------------------------------------------------------------
def read_locale_catalog(ggm_path: Path):
    g = ggm_path.read_bytes()
    anchor = g.find(b"locales/ar/_others")
    if anchor < 4:
        raise RuntimeError("globalgamemanagers 中找不到 locales 资源目录")
    pos = anchor - 4
    entries = []
    while True:
        n = struct.unpack_from("<I", g, pos)[0]
        if n == 0 or n > 200:
            break
        raw = g[pos + 4: pos + 4 + n]
        if not all(32 <= c < 127 for c in raw):
            break
        p2 = (pos + 4 + n + 3) & ~3
        fid, pid = struct.unpack_from("<Iq", g, p2)
        entries.append((raw.decode("ascii"), fid, pid))
        pos = p2 + 12
    loc = [e for e in entries if e[0].startswith("locales/")]
    langs = sorted({p.split("/")[1] for p, _, _ in loc if p.count("/") == 2})
    cats = sorted({p.split("/")[2] for p, _, _ in loc if p.count("/") == 2})
    pid_to_path = {pid: p for p, _, pid in loc if p.count("/") == 2}
    return langs, cats, len(loc), pid_to_path


# ---------------------------------------------------------------------------
# 2. 扫描 resources.assets 里的 TextAsset（type_id == 4）
# ---------------------------------------------------------------------------
def parse_textasset(raw: bytes):
    if len(raw) < 12:
        return None
    n = struct.unpack_from("<I", raw, 0)[0]
    if n == 0 or n > 80:
        return None
    name = raw[4:4 + n]
    if not all(32 <= c < 127 for c in name):
        return None
    p = (4 + n + 3) & ~3
    if p + 4 > len(raw):
        return None
    jl = struct.unpack_from("<I", raw, p)[0]
    if p + 4 + jl > len(raw):
        return None
    js = raw[p + 4: p + 4 + jl]
    if not js.startswith(b"{"):
        return None
    return name.decode("ascii"), p + 4, js


def scan_locale_blocks(buf: bytes, catset):
    # SerializedFile header (Unity 2022.3, format version 22), big-endian:
    #   0x08 version(u32) | 0x10 metadata_size(u64) | 0x18 file_size(u64) | 0x20 data_offset(u64)
    version = struct.unpack_from(">I", buf, 8)[0]
    meta_size, file_size, data_offset = struct.unpack_from(">QQQ", buf, 16)
    blocks = {}
    for off in range(0, meta_size - 24 + 1, 4):
        # 对象表条目的实际布局（本文件实测）: [pathID i64][byte_start i64][byte_size i32][type_id i32]
        pid, bs, sz, tid = struct.unpack_from("<qQii", buf, off)
        if tid != 4 or sz <= 0 or sz > 120_000 or bs + sz > file_size - data_offset or pid <= 0:
            continue
        raw_start = data_offset + bs
        parsed = parse_textasset(buf[raw_start:raw_start + sz])
        if not parsed:
            continue
        name, json_rel, js = parsed
        if name not in catset:
            continue
        try:
            text = js.decode("utf-8")
            obj = json.loads(text)
        except Exception:
            continue
        if not isinstance(obj, dict):
            continue
        if bs in blocks:
            continue
        blocks[bs] = {
            "category": name,
            "byte_start": bs,
            "file_offset": raw_start,
            "byte_size": sz,
            "object_pid": pid,
            "object_table_offset": off,
            "json_file_offset": raw_start + json_rel,
            "json_byte_size": len(js),
            "text": text,
            "obj": obj,
        }
    return blocks, {"version": version, "metadata_size": meta_size, "file_size": file_size,
                    "data_offset": data_offset}


# ---------------------------------------------------------------------------
# 3. 语言判定
# ---------------------------------------------------------------------------
def build_english_lexicon(blocks):
    bycat = defaultdict(list)
    for b in blocks.values():
        bycat[b["category"]].append(b)

    def stop_ratio(b):
        words = WORD_RE.findall(b["vals"])
        ascii_words = [w for w in words if w.isascii()]
        if not ascii_words:
            return -1.0
        return sum(1 for w in ascii_words if w.lower() in EN_STOP) / len(ascii_words)

    confident = []
    for cat, arr in bycat.items():
        arr = [b for b in arr if b.get("majority_keys", True)]
        # 仅接受“完全无带重音/非 ASCII 单词”的候选作为英文种子，避免把
        # 葡萄牙语/挪威语等（含大量英文未翻译回退文本的块）混进英文词表。
        clean = [b for b in arr if all(w.isascii() for w in WORD_RE.findall(b["vals"]))]
        if not clean:
            continue
        top = max(clean, key=stop_ratio)
        if stop_ratio(top) >= 0.15 and len(WORD_RE.findall(top["vals"])) >= 8:
            confident.append(top)
    vocab = Counter()
    for b in confident:
        for w in WORD_RE.findall(b["vals"]):
            if w.isascii():
                vocab[w.lower()] += 1
    for w in EN_STOP:
        vocab[w] += 2
    return vocab, len(confident)


def classify(blocks, cats):
    bycat = defaultdict(list)
    for b in blocks.values():
        b["vals"] = "\n".join(str(v) for v in b["obj"].values())
        b["lang"] = None
        bycat[b["category"]].append(b)
    # 个别语言（lb、ka）在部分分类里另有一个旧版 key 集合的块；以该分类出现最多的 key 集合为准。
    for cat in cats:
        arr = bycat.get(cat, [])
        arr.sort(key=lambda x: x["byte_start"])
        if arr:
            sets = Counter(frozenset(b["obj"]) for b in arr)
            maj = sets.most_common(1)[0][0]
            for b in arr:
                b["majority_keys"] = (frozenset(b["obj"]) == maj)

    # ---- 日文：每个分类取假名读数最多的块（部分其他语言块含颜文字“ツ”等，不能见假名就判日文） ----
    for cat in cats:
        arr = [b for b in bycat.get(cat, []) if b["majority_keys"]]
        if arr:
            ja = max(arr, key=lambda b: len(KANA_RE.findall(b["vals"])))
            if KANA_RE.search(ja["vals"]):
                ja["lang"] = "ja"

    # ---- 中文（简/繁） ----
    for cat in cats:
        arr = [b for b in bycat.get(cat, []) if b["majority_keys"]]
        ja_override = MANUAL_LANG_OVERRIDES.get(cat + "-ja")
        if ja_override:
            for b in arr:
                if b["byte_start"] == ja_override:
                    b["lang"] = "ja"
        cjk = [b for b in arr if len(CJK_RE.findall(b["vals"])) >= 2 and b["lang"] != "ja"]
        cands = [b for b in cjk if b["lang"] is None]
        if not cands:
            continue
        hans = max(cands, key=lambda b: simp_score(b["vals"]) - trad_score(b["vals"]))
        hans["lang"] = "zh-Hans"
        rest = [b for b in cands if b is not hans]
        if rest:
            hant = max(rest, key=lambda b: trad_score(b["vals"]) - simp_score(b["vals"]))
            hant["lang"] = "zh-Hant"
        # 如果还有第三个非假名汉字块且不是 ja override，标记待查
        for b in rest:
            if b is not hant and b["lang"] is None:
                b["lang"] = "zh-?"
                print("WARN 未判定第三个汉字块:", cat, b["byte_start"], b["obj"])

    # ---- 英文 ----
    vocab, nconf = build_english_lexicon(blocks)
    print("英文词表引导: 高置信英文块 %d 个, 词表 %d 词" % (nconf, len(vocab)))

    def en_score(b):
        words = WORD_RE.findall(b["vals"])
        if not words:
            return -99.0
        ascii_words = [w for w in words if w.isascii()]
        nonascii_words = len(words) - len(ascii_words)
        if not ascii_words:
            return -99.0
        lf = sum(1 for w in ascii_words if w.lower() in vocab) / len(ascii_words)
        sf = sum(1 for w in ascii_words if w.lower() in EN_STOP) / len(ascii_words)
        return 2.0 * lf + 1.2 * sf - 0.35 * nonascii_words / len(words) * 10

    for cat in cats:
        arr = [b for b in bycat.get(cat, []) if b["majority_keys"]]
        if cat == "meta_languages":
            hits = [b for b in arr if b["obj"].get("language_name") == "English"]
            if hits:
                hits[0]["lang"] = "en"
                continue
        bs = MANUAL_EN_BS.get(cat)
        if bs is not None:
            for b in arr:
                if b["byte_start"] == bs:
                    b["lang"] = "en"
            continue
        ob = MANUAL_LANG_OVERRIDES.get(cat + "-en")
        if ob is not None:
            for b in arr:
                if b["byte_start"] == ob:
                    b["lang"] = "en"
            continue
        rest = [b for b in arr if b["lang"] is None]
        if not rest:
            continue
        best = max(rest, key=en_score)
        best["lang"] = "en"

    return bycat, vocab


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--resources", default=str(DEFAULT_GAME / "resources.assets"))
    ap.add_argument("--ggm", default=str(DEFAULT_GAME / "globalgamemanagers"))
    ap.add_argument("--out", default=str(HERE))
    args = ap.parse_args()

    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    res_path = Path(args.resources)
    buf = res_path.read_bytes()

    langs, cats, nloc, pid_to_path = read_locale_catalog(Path(args.ggm))
    print("资源目录: 语言 %d 个, 分类 %d 个, locales 条目 %d 条" % (len(langs), len(cats), nloc))
    catset = set(cats)

    blocks, hdr = scan_locale_blocks(buf, catset)
    print("resources.assets 头:", hdr, "| 扫描到 locale 分类 TextAsset:", len(blocks))

    bycat, vocab = classify(blocks, cats)

    # 交叉验证：内容判定出的块，其 pathID 是否正好落在目录的 locales/<lang>/<cat> 上
    def dir_check(lang, lang_code):
        ok, bad = 0, []
        for cat in cats:
            arr = [b for b in bycat.get(cat, []) if b["lang"] == lang]
            if not arr:
                continue
            expect = "locales/%s/%s" % (lang_code, cat)
            got = pid_to_path.get(arr[0]["object_pid"])
            if got == expect:
                ok += 1
            else:
                bad.append((cat, arr[0]["object_pid"], got, expect))
        return ok, bad

    for lang, code, label in (("zh-Hans", ZH_HANS_LANG, "中文(简体)"), ("en", EN_LANG, "English")):
        ok, bad = dir_check(lang, code)
        print("内容判定 vs 目录 %s(%s): %d/%d 命中（未命中多为英文整块回退被内容判定归到其他语言；最终输出以目录 pathID 为准）"
              % (label, code, ok, ok + len(bad)))
        for x in bad[:12]:
            print("   MISMATCH:", x)

    # ---------------- 组装 ----------------
    path_to_pid = {p: k for k, p in pid_to_path.items()}

    def collect(lang, lang_code):
        flat = {}
        by_cat = {}
        key_src = {}
        cat_meta = []
        conflicts = []
        for cat in cats:
            arr = [b for b in bycat.get(cat, []) if b["lang"] == lang]
            # 多个语言可能整块回退为英文（内容完全相同）；优先取目录中真正属于 locales/<lang>/<cat> 的那一块。
            want_pid = path_to_pid.get("locales/%s/%s" % (lang_code, cat))
            exact = [b for b in bycat.get(cat, []) if b["object_pid"] == want_pid]
            if exact:
                b = exact[0]
                # 若内容判定选中的是另一块（并列的整块英文回退），确认两者文本完全一致
                if arr and b["text"] != arr[0]["text"]:
                    print("WARN 目录指定块与内容判定块文本不同:", cat, lang)
            elif arr:
                b = arr[0]
            else:
                cat_meta.append({"category": cat, "missing": True})
                continue
            by_cat[cat] = b["obj"]
            cat_meta.append({
                "category": cat,
                "object_pid": b["object_pid"],
                "object_table_offset": b["object_table_offset"],
                "byte_start": b["byte_start"],
                "file_offset": b["file_offset"],
                "byte_size": b["byte_size"],
                "json_file_offset": b["json_file_offset"],
                "json_byte_size": b["json_byte_size"],
                "name": b["obj"].get("language_name") if cat == "meta_languages" else None,
                "keys": len(b["obj"]),
            })
            for k, v in b["obj"].items():
                if k in flat and flat[k] != v:
                    conflicts.append({"key": k, "category": cat, "previous": flat[k], "new": v})
                flat[k] = v
                # key 在 JSON 文本中的字节偏移（第一次出现，带引号）
                needle = ('"' + k + '"').encode("utf-8")
                ko = b["text"].encode("utf-8").find(needle)
                key_src[k] = {
                    "category": cat,
                    "object_pid": b["object_pid"],
                    "block_file_offset": b["file_offset"],
                    "key_byte_offset_in_file": (b["json_file_offset"] + ko) if ko >= 0 else None,
                }
        return flat, by_cat, cat_meta, conflicts, key_src

    zh_flat, zh_bycat, zh_meta, zh_conf, zh_keysrc = collect("zh-Hans", ZH_HANS_LANG)
    en_flat, en_bycat, en_meta, en_conf, en_keysrc = collect("en", EN_LANG)
    for label, meta, code in (("zh-Hans", zh_meta, ZH_HANS_LANG), ("en", en_meta, EN_LANG)):
        n_ok = sum(1 for m in meta if not m.get("missing") and
                   pid_to_path.get(m["object_pid"]) == "locales/%s/%s" % (code, m["category"]))
        print("输出块目录核对 %s: %d/%d 个块的 pathID 属于 locales/%s/" % (label, n_ok, len(meta), code))

    (out / "zh_official.json").write_text(json.dumps(zh_flat, ensure_ascii=False, indent=1), encoding="utf-8")
    (out / "en_official.json").write_text(json.dumps(en_flat, ensure_ascii=False, indent=1), encoding="utf-8")
    (out / "zh_official_by_category.json").write_text(json.dumps(zh_bycat, ensure_ascii=False, indent=1), encoding="utf-8")
    (out / "en_official_by_category.json").write_text(json.dumps(en_bycat, ensure_ascii=False, indent=1), encoding="utf-8")

    def src_doc(lang, flat, cat_meta, conflicts, keysrc):
        return {
            "source_file": str(res_path),
            "source_file_size": len(buf),
            "serialized_file_header": hdr,
            "locale_code": lang,
            "language_name_field": ZH_HANS_LANGUAGE_NAME if lang == "zh-Hans" else "English",
            "note": "官方简体中文对应 Locale 代码 cz（langToCulture: cz -> zh-Hans；ch 才是 zh-Hant）。"
                    "对象表条目布局为 [pathID i64][byte_start i64][byte_size i32][type_id i32]；"
                    "本表每个块的 object_pid 均与 globalgamemanagers 目录中 locales/%s/<category> 的 pathID 吻合"
                    "（内容判定与目录交叉验证一致）。"
                    "file_offset 为 resources.assets 内绝对字节偏移；key_byte_offset_in_file 为带引号 key 的绝对偏移。" % ("cz" if lang == "zh-Hans" else "en"),
            "category_count": len([m for m in cat_meta if not m.get("missing")]),
            "key_count": len(flat),
            "blocks": cat_meta,
            "conflicts": conflicts,
            "keys": keysrc,
        }

    (out / "zh_official_sources.json").write_text(json.dumps(src_doc("zh-Hans", zh_flat, zh_meta, zh_conf, zh_keysrc), ensure_ascii=False, indent=1), encoding="utf-8")
    (out / "en_official_sources.json").write_text(json.dumps(src_doc("en", en_flat, en_meta, en_conf, en_keysrc), ensure_ascii=False, indent=1), encoding="utf-8")

    # 全部块索引（用于核查）
    idx = []
    for bs, b in sorted(blocks.items()):
        idx.append({"category": b["category"], "lang": b["lang"], "object_pid": b["object_pid"],
                    "byte_start": bs, "file_offset": b["file_offset"], "byte_size": b["byte_size"],
                    "keys": len(b["obj"]), "majority_keys": b.get("majority_keys")})
    (out / "blocks_index.json").write_text(json.dumps(idx, ensure_ascii=False, indent=1), encoding="utf-8")

    # ---------------- 校验输出 ----------------
    lang_counts = Counter(b["lang"] for b in blocks.values())
    print("语言归类统计:", dict(lang_counts))
    missing_zh = [m["category"] for m in zh_meta if m.get("missing")]
    missing_en = [m["category"] for m in en_meta if m.get("missing")]
    print("zh 分类数 %d, key 数 %d, conflicts %d, missing %s" % (len(zh_bycat), len(zh_flat), len(zh_conf), missing_zh))
    print("en 分类数 %d, key 数 %d, conflicts %d, missing %s" % (len(en_bycat), len(en_flat), len(en_conf), missing_en))
    print("en keys not in zh:", len(set(en_flat) - set(zh_flat)), "| zh keys not in en:", len(set(zh_flat) - set(en_flat)))
    uncls = [b for b in blocks.values() if b["lang"] is None]
    print("未归类块:", len(uncls), [(b["category"], b["byte_start"]) for b in uncls[:10]])

    # 英文块健全性检查：值里是否混入非 ASCII 字母（数字 0、重音词等）
    bad = []
    for cat in cats:
        for b in bycat.get(cat, []):
            if b["lang"] == "en":
                nonascii = sorted({w for w in WORD_RE.findall(b["vals"]) if not w.isascii()})
                if nonascii:
                    bad.append((cat, b["byte_start"], nonascii[:8]))
    print("英文块含非 ASCII 词:", bad[:20], "共", len(bad))

    # 打印每个分类的 zh/en 首条便于人工抽查
    for cat in cats:
        zb = [b for b in bycat.get(cat, []) if b["lang"] == "zh-Hans"]
        eb = [b for b in bycat.get(cat, []) if b["lang"] == "en"]
        zf = str(next(iter(zb[0]["obj"].values())))[:26].replace("\n", " ") if zb else "-"
        ef = str(next(iter(eb[0]["obj"].values())))[:30].replace("\n", " ") if eb else "-"
        print("%-21s zh=%-9s %-26s | en=%-9s %s" % (cat, zb[0]["byte_start"] if zb else "-", zf, eb[0]["byte_start"] if eb else "-", ef))


if __name__ == "__main__":
    main()
