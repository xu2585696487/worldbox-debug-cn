#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
第二轮审校的代码级校验：translations/ 下 4 个正式 JSON（不含 sample*.json）
  - JSON 可解析、UTF-8 无 BOM、buttons/static 均为非空字符串、条目数
  - 145 个按钮 key 集合 == inventory in_panel 集合（完全一致，无缺无多）
  - 37 个 static key 全部能对应 inventory 的 Text（Text path_id 或 semantic_id），
    且并集 == {panel.title} ∪ 20 个 section_title 的 semantic_id ∪ 16 个 legacy_autotester_label 的 text_id
  - \n 数量与英文原文一致；按钮不含换行；无首尾空白
  - 按钮长度（汉字=1，ASCII=0.5）：目标 ≤6，硬上限 8；>6 的列出，>8 计为失败
  - 禁用词 / 中英文空格 / 中文后接半角标点 扫描
输出 glossary/validation_result.json，并打印摘要。
"""
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
TRANS = ROOT / "translations"
INV = ROOT / "inventory" / "debug_texts.json"

FILES = ["general_overlay.json", "map_cursor.json", "civ_jobs.json", "system_misc.json"]
BANNED = ["像素", "演员", "怪物", "通用", "特性", "特征", "界面", "调试模式"]


def units(s: str) -> float:
    return sum(0.5 if ord(ch) < 128 else 1.0 for ch in s)


def main():
    inv = json.loads(INV.read_text(encoding="utf-8"))
    texts = inv["texts"]
    by_id = {str(t["text_id"]): t for t in texts}
    by_sem = {t["semantic_id"]: t for t in texts if t.get("semantic_id")}
    in_panel = {e["name"] for e in inv["enum_coverage"]["entries"] if e.get("in_panel")}
    n_in_panel = inv["enum_coverage"]["in_panel"]
    assert len(in_panel) == n_in_panel == 145, (len(in_panel), n_in_panel)

    # static key 允许是 Text path_id（数字）或 semantic_id；统一换算成 text_id 再比对
    def resolve_static_key(k):
        t = by_id.get(k) if k.isdigit() else by_sem.get(k)
        return (t, str(t["text_id"])) if t is not None else (None, None)

    expected_static = set()
    for t in texts:
        if t.get("role") in ("section_title", "legacy_autotester_label") or t.get("semantic_id") == "panel.title":
            expected_static.add(str(t["text_id"]))

    result = {"files": {}, "errors": [], "warnings": []}
    buttons, static, owner = {}, {}, {}
    for fn in FILES:
        p = TRANS / fn
        raw = p.read_bytes()
        info = {"size": len(raw), "has_bom": raw[:3] == b"\xef\xbb\xbf"}
        if info["has_bom"]:
            result["errors"].append(fn + ": 有 BOM")
        try:
            d = json.loads(raw.decode("utf-8"))
        except Exception as e:
            result["errors"].append(fn + ": JSON 解析失败 " + str(e))
            continue
        info["buttons"] = len(d.get("buttons", {}))
        info["static"] = len(d.get("static", {}))
        info["author"] = d.get("_meta", {}).get("author")
        result["files"][fn] = info
        for grp, dst in (("buttons", buttons), ("static", static)):
            for k, v in d.get(grp, {}).items():
                if k in dst:
                    result["errors"].append(f"{k}: 重复出现在 {owner[k]} 与 {fn}")
                owner[k] = fn
                dst[k] = v

    # ---------- buttons ----------
    missing = sorted(in_panel - set(buttons))
    extra = sorted(set(buttons) - in_panel)
    if missing:
        result["errors"].append("按钮缺 key: " + ", ".join(missing))
    if extra:
        result["errors"].append("按钮多出 key: " + ", ".join(extra))
    long_buttons, too_long = [], []
    for k, v in buttons.items():
        if not isinstance(v, str) or not v.strip():
            result["errors"].append(f"按钮 {k} 为空或非字符串")
            continue
        if v != v.strip():
            result["warnings"].append(f"按钮 {k} 首尾有空白: {v!r}")
        if "\n" in v:
            result["errors"].append(f"按钮 {k} 含换行")
        u = units(v)
        if u > 8:
            too_long.append({"key": k, "zh": v, "units": u})
        if u > 6:
            long_buttons.append({"key": k, "zh": v, "units": u})
        for b in BANNED:
            if b in v:
                result["errors"].append(f"按钮 {k} 含禁用词 {b!r}: {v!r}")
        for m in re.finditer(r"[\u4e00-\u9fff] +[A-Za-z0-9]|[A-Za-z0-9] +[\u4e00-\u9fff]", v):
            result["warnings"].append(f"按钮 {k} 中英文间有空格: {v!r}")
        for m in re.finditer(r"[\u4e00-\u9fff][,;!?]", v):
            result["warnings"].append(f"按钮 {k} 中文后接半角标点: {v!r}")
    if too_long:
        result["errors"].append("按钮超过硬上限 8: " + "; ".join(f"{x['key']}={x['zh']}({x['units']})" for x in too_long))

    # ---------- static ----------
    resolved = {}
    for k in static:
        t, canon = resolve_static_key(k)
        if t is None:
            result["errors"].append(f"static {k} 无法对应 inventory 的 Text/semantic")
        else:
            resolved[k] = canon
    seen_canon = {}
    for k, canon in resolved.items():
        if canon in seen_canon:
            result["errors"].append(f"static {k} 与 {seen_canon[canon]} 指向同一 Text（text_id {canon}）")
        seen_canon[canon] = k
    s_missing = sorted(expected_static - set(seen_canon))
    s_extra = sorted(set(seen_canon) - expected_static)
    if s_missing:
        result["errors"].append("static 缺 Text（按 text_id）: " + ", ".join(
            (by_id[x].get("semantic_id") or x) for x in s_missing))
    if s_extra:
        result["errors"].append("static 多出 Text（按 text_id）: " + ", ".join(s_extra))
    roles = {}
    for k, v in static.items():
        t = by_id.get(k) if k.isdigit() else by_sem.get(k)
        if t is None:
            continue
        role = t.get("role")
        roles[role] = roles.get(role, 0) + 1
        if not isinstance(v, str) or not v.strip():
            result["errors"].append(f"static {k} 为空或非字符串")
            continue
        if v != v.strip():
            result["warnings"].append(f"static {k} 首尾有空白")
        onl, nnl = t.get("text", "").count("\n"), v.count("\n")
        if onl != nnl:
            result["errors"].append(f"static {k} 换行数不一致: 原 {onl} / 译 {nnl}")
        for b in BANNED:
            if b in v:
                result["errors"].append(f"static {k} 含禁用词 {b!r}: {v[:60]!r}")
        if role != "legacy_autotester_label":
            for m in re.finditer(r"[\u4e00-\u9fff] +[A-Za-z0-9]|[A-Za-z0-9] +[\u4e00-\u9fff]", v):
                ctx = v[max(0, m.start() - 6):m.end() + 6]
                if "又名 SUStem" in ctx:
                    continue  # 审校确认允许：固定译名“系统——又名 SUStem”
                result["warnings"].append(f"static {k} 中英文间有空格: {ctx!r}")
        for m in re.finditer(r"[\u4e00-\u9fff][,;!?]", v):
            result["warnings"].append(f"static {k} 中文后接半角标点: {v!r}")

    result["summary"] = {
        "files": len(result["files"]),
        "buttons_total": len(buttons),
        "buttons_in_panel_expected": len(in_panel),
        "buttons_missing": len(missing),
        "buttons_extra": len(extra),
        "static_total": len(static),
        "static_expected": len(expected_static),
        "static_numeric_keys": sum(1 for k in static if k.isdigit()),
        "static_semantic_keys": sum(1 for k in static if not k.isdigit()),
        "static_roles": dict(sorted(roles.items())),
        "buttons_over_6_units": len(long_buttons),
        "buttons_over_8_units": len(too_long),
        "max_button_units": max((units(v) for v in buttons.values()), default=0),
        "errors": len(result["errors"]),
        "warnings": len(result["warnings"]),
    }
    result["buttons_over_6_units"] = sorted(long_buttons, key=lambda x: -x["units"])
    result["errors"] = list(dict.fromkeys(result["errors"]))
    result["warnings"] = list(dict.fromkeys(result["warnings"]))

    (HERE / "validation_result.json").write_text(json.dumps(result, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(result["summary"], ensure_ascii=False, indent=1))
    print("files:", json.dumps(result["files"], ensure_ascii=False))
    print("ERRORS:", len(result["errors"]))
    for e in result["errors"]:
        print("  E:", e)
    print("WARNINGS:", len(result["warnings"]))
    for w in result["warnings"]:
        print("  W:", w)
    print("buttons >6 units:")
    for x in result["buttons_over_6_units"]:
        print("   %-32s %s (%.1f)" % (x["key"], x["zh"], x["units"]))
    if result["errors"]:
        sys.exit(1)


if __name__ == "__main__":
    main()
