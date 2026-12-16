#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Extract the complete Debug Tools text inventory from WorldBox resources.assets.

Read-only on the game installation. Produces:
  inventory/debug_texts.json
  inventory/debug_texts.md
"""
from __future__ import annotations

import collections
import hashlib
import html
import io
import json
import os
import re
import sys
import time
from datetime import datetime, timezone

import UnityPy
from UnityPy.helpers.TypeTreeGenerator import TypeTreeGenerator

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

GAME_DATA = r"D:\steam\steamapps\common\worldbox\worldbox_Data"
PROJECT = r"D:\DS Bot\worldbox-debug-cn"
ENUM_IL = os.path.join(PROJECT, "analysis", "il_DebugOption.txt")
OUT_DIR = os.path.join(PROJECT, "inventory")
CACHE_DIR = os.path.join(PROJECT, "tools", "tmp")
os.makedirs(OUT_DIR, exist_ok=True)
os.makedirs(CACHE_DIR, exist_ok=True)

RESOURCES = os.path.join(GAME_DATA, "resources.assets")
GGM_ASSETS = os.path.join(GAME_DATA, "globalgamemanagers.assets")
GGM = os.path.join(GAME_DATA, "globalgamemanagers")
MANAGED = os.path.join(GAME_DATA, "Managed")

T0 = time.time()


def log(*a):
    print("[%6.1fs]" % (time.time() - T0), *a, flush=True)


def sha256_file(path, limit=None):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while True:
            b = f.read(4 * 1024 * 1024)
            if not b:
                break
            h.update(b)
            if limit is not None:
                limit -= len(b)
                if limit <= 0:
                    break
    return h.hexdigest()


def parse_enum(il_path):
    items = []
    text = open(il_path, encoding="utf-8").read()
    for m in re.finditer(r"FIELD static DebugOption (\w+) = (\d+)", text):
        items.append((m.group(1), int(m.group(2))))
    return items


# ----------------------------------------------------------------------------
# 1. Load assets
# ----------------------------------------------------------------------------
log("loading assets...")
env = UnityPy.load(RESOURCES)
sf = next(iter(env.files.values()))
OBJ = {o.path_id: o for o in env.objects}
log("resources loaded:", len(OBJ), "objects, unity", sf.unity_version)

ggm_scripts_env = UnityPy.load(GGM_ASSETS)
scripts = {}
for o in ggm_scripts_env.objects:
    if o.type.name == "MonoScript":
        try:
            scripts[o.path_id] = o.read_typetree()
        except Exception as e:
            scripts[o.path_id] = {"m_ClassName": "?", "m_AssemblyName": "?", "m_Namespace": "", "_error": str(e)}
log("MonoScripts (globalgamemanagers.assets):", len(scripts))

gen = TypeTreeGenerator(sf.unity_version)
gen.load_local_dll_folder(MANAGED)
env.typetree_generator = gen
log("TypeTreeGenerator ready")

# script class lookup
SCRIPT_BY_CLASS = collections.defaultdict(list)
for pid, s in scripts.items():
    SCRIPT_BY_CLASS[s.get("m_ClassName", "?")].append(pid)


def script_class(fid, spid):
    if fid == 1:
        s = scripts.get(spid)
        if s:
            return s.get("m_ClassName", "?")
    return "?local:%s:%s" % (fid, spid)


# ----------------------------------------------------------------------------
# 2. Basic object maps
# ----------------------------------------------------------------------------
gos = {}
for o in env.objects:
    if o.type.name == "GameObject":
        d = o.read_typetree()
        gos[o.path_id] = {
            "name": d["m_Name"],
            "active": bool(d["m_IsActive"]),
            "layer": d["m_Layer"],
            "tag": d["m_Tag"],
            "components": [c["component"]["m_PathID"] for c in d["m_Component"]],
        }

trans = {}
for o in env.objects:
    if o.type.name in ("Transform", "RectTransform"):
        d = o.read_typetree()
        trans[o.path_id] = {
            "go": d["m_GameObject"]["m_PathID"],
            "father": d["m_Father"]["m_PathID"],
            "children": [c["m_PathID"] for c in d["m_Children"]],
            "kind": "RectTransform" if o.type.name == "RectTransform" else "Transform",
        }
go2t = {v["go"]: k for k, v in trans.items()}
log("GameObjects:", len(gos), "Transforms:", len(trans))

heads = {}
comps_by_go = collections.defaultdict(list)
for o in env.objects:
    if o.type.name != "MonoBehaviour":
        continue
    h = o.parse_monobehaviour_head()
    cls = script_class(h.m_Script.m_FileID, h.m_Script.m_PathID)
    rec = {
        "go": h.m_GameObject.m_PathID,
        "enabled": bool(h.m_Enabled),
        "file_id": h.m_Script.m_FileID,
        "script_pid": h.m_Script.m_PathID,
        "name": h.m_Name,
        "class": cls,
    }
    heads[o.path_id] = rec
    comps_by_go[rec["go"]].append((o.path_id, cls, rec["enabled"]))
log("MonoBehaviours:", len(heads))

# ----------------------------------------------------------------------------
# 3. Locate panel root + hierarchy
# ----------------------------------------------------------------------------
root_go = None
root_udw_pid = None
for pid, h in heads.items():
    if h["class"] == "UiDebugWindow":
        root_go = h["go"]
        root_udw_pid = pid
        break
if root_go is None:
    raise SystemExit("UiDebugWindow not found")
log("UiDebugWindow component", root_udw_pid, "-> root GO", root_go, repr(gos[root_go]["name"]))

root_t = go2t[root_go]
root_paths = {}


def walk_paths(tid, prefix=""):
    go = trans[tid]["go"]
    path = prefix + "/" + gos[go]["name"] if prefix else gos[go]["name"]
    root_paths[go] = path
    for c in trans[tid]["children"]:
        if c in trans:
            walk_paths(c, path)


walk_paths(root_t)
root_set = set(root_paths)
log("panel GO subtree:", len(root_set))


def kids_of(go):
    t = go2t.get(go)
    if not t:
        return []
    return [trans[c]["go"] for c in trans[t]["children"] if c in trans]


def subtree_go(go):
    out = []
    stack = [go]
    while stack:
        g = stack.pop()
        out.append(g)
        stack.extend(reversed(kids_of(g)))
    return out


def find_go_by_path(path):
    for go, p in root_paths.items():
        if p == path:
            return go
    return None


def relative_path(go, base_go):
    p = root_paths[go]
    bp = root_paths[base_go]
    return p[len(bp):] or "/"


# ----------------------------------------------------------------------------
# 4. Read Text / UiDebugButton / reference components under root
# ----------------------------------------------------------------------------
texts = {}
for pid, h in heads.items():
    if h["class"] == "Text" and h["go"] in root_set:
        d = OBJ[pid].read_typetree()
        fd = d.get("m_FontData") or {}
        texts[pid] = {
            "text_id": pid,
            "go_id": h["go"],
            "go_name": gos[h["go"]]["name"],
            "go_active": gos[h["go"]]["active"],
            "path": root_paths[h["go"]],
            "component": "UnityEngine.UI.Text",
            "enabled": h["enabled"],
            "text": d.get("m_Text", ""),
            "font_size": fd.get("m_FontSize"),
            "font_style": fd.get("m_FontStyle"),
            "font_pptr": fd.get("m_Font") or {},
        }
log("Text components under root:", len(texts))

# Font catalog (local Font assets + the external sharedassets0.assets font used by Info titles)
font_catalog = {}
for o in env.objects:
    if o.type.name == "Font":
        try:
            fd = o.read_typetree()
        except Exception:
            continue
        font_catalog[o.path_id] = {
            "path_id": o.path_id, "file": "resources.assets", "name": fd.get("m_Name"),
            "font_names": fd.get("m_FontNames"), "fallback_fonts": [x.get("m_PathID") for x in (fd.get("m_FallbackFonts") or [])],
            "font_data_bytes": fd.get("m_FontData", {}).get("bytes") if isinstance(fd.get("m_FontData"), dict) else None,
            "texture_pptr": fd.get("m_Texture"),
        }
external_font_files = {}
try:
    ext_env = UnityPy.load(os.path.join(GAME_DATA, "sharedassets0.assets"))
    for o in ext_env.objects:
        if o.type.name == "Font":
            try:
                fd = o.read_typetree()
            except Exception:
                continue
            external_font_files[o.path_id] = {
                "path_id": o.path_id, "file": "sharedassets0.assets (m_FileID=4)", "name": fd.get("m_Name"),
                "font_names": fd.get("m_FontNames"), "fallback_fonts": [x.get("m_PathID") for x in (fd.get("m_FallbackFonts") or [])],
                "texture_pptr": fd.get("m_Texture"),
            }
except Exception as e:
    log("sharedassets0 font probe failed:", e)
for pid, t in texts.items():
    fp = t.pop("font_pptr") or {}
    fid = fp.get("m_FileID", 0)
    fpid = fp.get("m_PathID")
    info = font_catalog.get(fpid) if fid == 0 else (external_font_files.get(fpid) if fid == 4 else None)
    t["font"] = {"file_id": fid, "path_id": fpid, "name": info.get("name") if info else None, "file": info.get("file") if info else None}
# font_usage is computed after roles are assigned below

text_by_go = collections.defaultdict(list)
for pid, t in texts.items():
    text_by_go[t["go_id"]].append(pid)

udbs = {}
for pid, h in heads.items():
    if h["class"] == "UiDebugButton" and h["go"] in root_set:
        d = OBJ[pid].read_typetree()
        udbs[pid] = {
            "udb_id": pid,
            "go_id": h["go"],
            "go_name": gos[h["go"]]["name"],
            "go_active": gos[h["go"]]["active"],
            "enabled": h["enabled"],
            "path": root_paths[h["go"]],
            "text_id": d.get("text", {}).get("m_PathID"),
            "button_id": d.get("button", {}).get("m_PathID"),
            "icon_on_id": d.get("iconOn", {}).get("m_PathID"),
            "button_on_id": d.get("button_on", {}).get("m_PathID"),
            "button_off_id": d.get("button_off", {}).get("m_PathID"),
        }
udb_by_go = {u["go_id"]: p for p, u in udbs.items()}
log("UiDebugButton components under root:", len(udbs))

REF_CLASSES = ("TipButton", "LocalizedText", "CenterTipCaller", "UiDebugButtonBatchSize", "WindowMetaTab")
refs_by_go = collections.defaultdict(list)
refs_by_pid = {}
for pid, h in heads.items():
    if h["class"] in REF_CLASSES and h["go"] in root_set:
        try:
            d = OBJ[pid].read_typetree()
        except Exception as e:
            d = {"_error": str(e)}
        refs_by_go[h["go"]].append({"pid": pid, "class": h["class"], "data": d})
        refs_by_pid[pid] = {"class": h["class"], "go": h["go"], "data": d}
log("TipButton/LocalizedText/etc refs under root:", len(refs_by_pid))

# ----------------------------------------------------------------------------
# 5. Localization TextAssets (en + zh-cn locales use "cz" in this build)
# ----------------------------------------------------------------------------
log("reading ResourceManager locale map...")
env_ggm = UnityPy.load(GGM)
rm_obj = next(o for o in env_ggm.objects if o.type.name == "ResourceManager")
container = rm_obj.read_typetree()["m_Container"]
locale_paths = {}
for k, v in container:
    if k.startswith("locales/"):
        locale_paths[k] = v["m_PathID"]
log("locale resource entries:", len(locale_paths))

locales = {}
for lc in ("en", "cz"):
    vals = {}
    files = {}
    for k, pid in sorted(locale_paths.items()):
        parts = k.split("/")
        if len(parts) == 3 and parts[1] == lc:
            if pid not in OBJ:
                continue
            d = OBJ[pid].read_typetree()
            name = d.get("m_Name", parts[2])
            files[parts[2]] = {"path": k, "path_id": pid, "name": name, "chars": len(d.get("m_Script") or "")}
            try:
                j = json.loads(d.get("m_Script") or "{}")
            except Exception:
                continue
            for kk, vv in j.items():
                vals[kk] = (parts[2], vv, pid)
    locales[lc] = {"values": vals, "files": files}
log("locale keys en:", len(locales["en"]["values"]), "cz:", len(locales["cz"]["values"]))

# sanity: metadata of key locale files
locale_meta = {}
for lc in ("en", "cz"):
    for fn in ("debug", "ui_tips", "meta_languages"):
        if fn in locales[lc]["files"]:
            f = locales[lc]["files"][fn]
            if fn == "meta_languages":
                d = OBJ[f["path_id"]].read_typetree()
                try:
                    f = dict(f)
                    f["language_name"] = json.loads(d["m_Script"]).get("language_name")
                except Exception:
                    pass
            locale_meta["%s/%s" % (lc, fn)] = f


def loc_lookup(key):
    r = {}
    for lc in ("en", "cz"):
        v = locales[lc]["values"].get(key)
        r[lc] = None if v is None else v[1]
        r[lc + "_file"] = None if v is None else v[0]
        r[lc + "_textasset_path_id"] = None if v is None else v[2]
    return r


# ----------------------------------------------------------------------------
# 6. Enum / DebugOption
# ----------------------------------------------------------------------------
enum_items = parse_enum(ENUM_IL)
enum_map = dict(enum_items)
log("DebugOption enum names:", len(enum_items))

# ----------------------------------------------------------------------------
# 7. Build tabs (WindowMetaTab + tabs right)
# ----------------------------------------------------------------------------
tabs_go = find_go_by_path("debug/Background/Tabs")
tabs = []
tab_by_go = {}
tab_elements_by_tab = {}
if tabs_go is not None:
    for idx, tgo in enumerate(kids_of(tabs_go), 1):
        tname = gos[tgo]["name"]
        comps = comps_by_go.get(tgo, [])
        wmt = None
        tip = None
        ltxt = None
        for r in refs_by_go.get(tgo, []):
            if r["class"] == "WindowMetaTab":
                wmt = r
            elif r["class"] == "TipButton":
                tip = r
            elif r["class"] == "LocalizedText":
                ltxt = r
        # label Text under the tab (usually a child named Text)
        label_tid = None
        for g in subtree_go(tgo):
            if g in text_by_go:
                label_tid = text_by_go[g][0]
                break
        rec = {
            "order": idx,
            "key": tname,
            "go_id": tgo,
            "go_active": gos[tgo]["active"],
            "path": root_paths[tgo],
            "components": [{"pid": p, "class": c, "enabled": e} for p, c, e in comps],
            "label_text_id": label_tid,
            "label_prefab_text": texts.get(label_tid, {}).get("text") if label_tid else None,
            "is_spacer": wmt is None and tip is None,
        }
        if ltxt is not None:
            rec["label_localized_key"] = ltxt["data"].get("key")
            rec["label_localized_key_resolved"] = loc_lookup(rec["label_localized_key"]) if rec.get("label_localized_key") else None
        if tip is not None:
            rec["tip_button_id"] = tip["pid"]
            rec["tip_textOnClick"] = tip["data"].get("textOnClick")
            rec["tip_resolved"] = loc_lookup(rec["tip_textOnClick"]) if rec.get("tip_textOnClick") else None
        if wmt is not None:
            wd = wmt["data"]
            rec["window_meta_tab_id"] = wmt["pid"]
            elems = []
            for pptr in wd.get("tab_elements", []):
                tp = pptr.get("m_PathID")
                gg = trans.get(tp, {}).get("go")
                elems.append({"transform_path_id": tp, "go_id": gg, "go_name": gos.get(gg, {}).get("name"), "path": root_paths.get(gg)})
            rec["tab_elements"] = elems
            tab_elements_by_tab[tname] = elems
            calls = (wd.get("tab_action") or {}).get("m_PersistentCalls", {}).get("m_Calls", [])
            if calls:
                c = calls[0]
                rec["action"] = {
                    "target_path_id": c.get("m_Target", {}).get("m_PathID"),
                    "target_type": c.get("m_TargetAssemblyTypeName"),
                    "method": c.get("m_MethodName"),
                    "mode": c.get("m_Mode"),
                    "int_argument": (c.get("m_Arguments") or {}).get("m_IntArgument"),
                    "call_state": c.get("m_CallState"),
                }
        tabs.append(rec)
        tab_by_go[tgo] = rec
else:
    log("WARNING: Tabs GO not found")
log("Tabs:", [(t["key"], len(t.get("tab_elements", []))) for t in tabs])

# Right-side tabs
right_tabs_go = find_go_by_path("debug/Tabs Right")
right_tabs = []
if right_tabs_go is not None:
    for idx, tgo in enumerate(kids_of(right_tabs_go), 1):
        comps = comps_by_go.get(tgo, [])
        tip = None
        ltxt = None
        for r in refs_by_go.get(tgo, []):
            if r["class"] == "TipButton":
                tip = r
            elif r["class"] == "LocalizedText":
                ltxt = r
        label_tid = None
        for g in subtree_go(tgo):
            if g in text_by_go:
                label_tid = text_by_go[g][0]
                break
        rec = {
            "order": idx,
            "key": gos[tgo]["name"],
            "go_id": tgo,
            "go_active": gos[tgo]["active"],
            "path": root_paths[tgo],
            "components": [{"pid": p, "class": c, "enabled": e} for p, c, e in comps],
            "label_text_id": label_tid,
            "label_prefab_text": texts.get(label_tid, {}).get("text") if label_tid else None,
        }
        if tip is not None:
            rec["tip_button_id"] = tip["pid"]
            rec["tip_textOnClick"] = tip["data"].get("textOnClick")
            rec["tip_textOnClickDescription"] = tip["data"].get("textOnClickDescription")
            rec["tip_resolved"] = loc_lookup(rec["tip_textOnClick"]) if rec.get("tip_textOnClick") else None
            rec["tip_description_resolved"] = loc_lookup(rec["tip_textOnClickDescription"]) if rec.get("tip_textOnClickDescription") else None
        if ltxt is not None:
            rec["label_localized_key"] = ltxt["data"].get("key")
        right_tabs.append(rec)
log("Right tabs:", [r["key"] for r in right_tabs])

# ----------------------------------------------------------------------------
# 8. Section records
# ----------------------------------------------------------------------------
content_go = find_go_by_path("debug/Background/Scroll View/Viewport/Content")
if content_go is None:
    raise SystemExit("Content GO not found")
content_children = kids_of(content_go)
log("Content direct children:", [(g, gos[g]["name"]) for g in content_children])

# section membership per tab (by GO id)
section_tabs = collections.defaultdict(list)
for t in tabs:
    for e in t.get("tab_elements", []):
        if e.get("go_id") is not None:
            section_tabs[e["go_id"]].append(t["key"])


def component_list_for_go(go):
    return [{"pid": p, "class": c, "enabled": e} for p, c, e in comps_by_go.get(go, [])]


def collect_udbs_in(go):
    out = []
    for g in subtree_go(go):
        if g in udb_by_go:
            out.append(udb_by_go[g])
    return out


def build_section(cgo):
    key = gos[cgo]["name"]
    sub = subtree_go(cgo)
    sub_set = set(sub)
    sec_texts = [pid for pid in texts if texts[pid]["go_id"] in sub_set]
    title_id = None
    counter_id = None
    for tid in sec_texts:
        if texts[tid]["go_name"] == "TEXT_TITLE":
            title_id = tid
        elif texts[tid]["go_name"] == "TEXT_COUNTER":
            counter_id = tid
    if title_id is None and key == "content_catch":
        title_id = sec_texts[0] if sec_texts else None
    raw_title = texts[title_id]["text"] if title_id else ""
    name, sep, desc = raw_title.partition("\n")
    if not sep:
        desc = ""

    grid = None
    for c in kids_of(cgo):
        if gos[c]["name"] == "Grid":
            grid = c
            break
    buttons = []
    non_button_children = []
    btn_text_ids = set()
    if grid is not None:
        for order, child in enumerate(kids_of(grid), 1):
            ubds_here = collect_udbs_in(child)
            if ubds_here:
                # normally exactly one UDB component per tile
                for up in ubds_here:
                    u = udbs[up]
                    t = texts.get(u["text_id"], {})
                    btn_text_ids.add(u["text_id"])
                    buttons.append({
                        "order": len(buttons) + 1,
                        "enum_name": u["go_name"],
                        "enum_value": enum_map.get(u["go_name"]),
                        "enum_found": u["go_name"] in enum_map,
                        "go_id": u["go_id"],
                        "go_name": u["go_name"],
                        "go_active": u["go_active"],
                        "path": u["path"],
                        "udb_id": up,
                        "text_id": u["text_id"],
                        "prefab_text": t.get("text"),
                        "prefab_text_enabled": t.get("enabled"),
                        "runtime_text_before_patch": u["go_name"],
                        "prefab_text_matches_camel_spaced": t.get("text") == re.sub(r"(?<!^)(?=[A-Z])", " ", u["go_name"]),
                        "tooltip_key": None,
                        "button_component_id": u["button_id"],
                    })
            else:
                cc = [c for _, c, _ in comps_by_go.get(child, [])]
                non_button_children.append({
                    "order": order,
                    "go_id": child,
                    "go_name": gos[child]["name"],
                    "go_active": gos[child]["active"],
                    "path": root_paths[child],
                    "components": cc,
                    "kind": "separator_or_spacer" if not any(x in cc for x in ("UiAutoTesterButton",)) else "legacy_autotester_button",
                })
    extra_texts = []
    for tid in sec_texts:
        if tid == title_id or tid == counter_id or tid in btn_text_ids:
            continue
        t = texts[tid]
        extra_texts.append({
            "text_id": tid,
            "go_id": t["go_id"],
            "go_name": t["go_name"],
            "relative_path": relative_path(t["go_id"], cgo),
            "text": t["text"],
            "enabled": t["enabled"],
            "go_active": t["go_active"],
        })
    # top-level structural children
    structure = []
    for c in kids_of(cgo):
        structure.append({
            "go_id": c, "go_name": gos[c]["name"], "go_active": gos[c]["active"],
            "children_count": len(kids_of(c)),
            "components": [x for _, x, _ in comps_by_go.get(c, [])],
        })
    return {
        "key": key,
        "go_id": cgo,
        "transform_id": go2t.get(cgo),
        "go_active": gos[cgo]["active"],
        "path": root_paths[cgo],
        "tabs": section_tabs.get(cgo, []),
        "title_text_id": title_id,
        "title_go_id": texts[title_id]["go_id"] if title_id else None,
        "title_go_name": texts[title_id]["go_name"] if title_id else None,
        "title_path": texts[title_id]["path"] if title_id else None,
        "title_text": raw_title,
        "name": name,
        "description": desc,
        "title_enabled": texts[title_id]["enabled"] if title_id else None,
        "counter_text_id": counter_id,
        "counter_text": texts[counter_id]["text"] if counter_id else None,
        "counter_enabled": texts[counter_id]["enabled"] if counter_id else None,
        "grid_go_id": grid,
        "button_count": len(buttons),
        "buttons": buttons,
        "non_button_children": non_button_children,
        "extra_texts": extra_texts,
        "structure": structure,
    }


section_records = {}
for c in content_children:
    if gos[c]["name"].startswith("content_"):
        section_records[c] = build_section(c)

# Primary 15: those referenced by the Main tab and carrying counters 1/15..15/15
main_tab = next((t for t in tabs if t["key"] == "Main"), None)
main_elem_gos = [e["go_id"] for e in (main_tab or {}).get("tab_elements", []) if e.get("go_id") is not None]
primary_pairs = []
for g in main_elem_gos:
    if g not in section_records:
        continue
    s = section_records[g]
    m = re.match(r"^(\d+)/(\d+)$", s.get("counter_text") or "")
    if m and m.group(2) == "15" and 1 <= int(m.group(1)) <= 15:
        primary_pairs.append((int(m.group(1)), g))
primary_pairs.sort()
primary = []
for idx, g in primary_pairs:
    s = section_records[g]
    s["is_primary"] = True
    s["index"] = idx
    primary.append(s)
primary_go = {s["go_id"] for s in primary}
extra_sections = []
for c in content_children:
    if c in section_records and c not in primary_go:
        s = section_records[c]
        s["is_primary"] = False
        s["index"] = None
        extra_sections.append(s)
log("primary sections:", len(primary), "extra content_* panels:", len(extra_sections))
if len(primary) != 15:
    log("WARNING: expected 15 primary sections, got", len(primary))

# Other content children (TopPart, runes_parent, space)
other_content_children = []
for c in content_children:
    if c in section_records:
        continue
    sub = subtree_go(c)
    tlist = []
    for g in sub:
        for tid in text_by_go.get(g, []):
            t = texts[tid]
            tlist.append({"text_id": tid, "go_id": g, "go_name": t["go_name"], "relative_path": relative_path(g, c),
                          "text": t["text"], "enabled": t["enabled"], "go_active": t["go_active"]})
    refs = []
    for g in sub:
        for r in refs_by_go.get(g, []):
            d = r["data"]
            if r["class"] == "CenterTipCaller":
                refs.append({"class": r["class"], "pid": r["pid"], "go_id": g, "path": root_paths[g],
                             "tip_title": d.get("tip_title"), "tip_id": d.get("tip_id"),
                             "tip_resolved": loc_lookup(d.get("tip_id")) if d.get("tip_id") else None})
    other_content_children.append({
        "key": gos[c]["name"], "go_id": c, "go_active": gos[c]["active"], "path": root_paths[c],
        "components": component_list_for_go(c), "texts": tlist, "refs": refs,
        "children": [{"go_id": x, "go_name": gos[x]["name"], "go_active": gos[x]["active"],
                      "components": [q for _, q, _ in comps_by_go.get(x, [])]} for x in kids_of(c)],
    })

# ----------------------------------------------------------------------------
# 9. Roles / semantic ids for every Text component under root
# ----------------------------------------------------------------------------
role_by_text = {}
semantic_by_text = {}
for tid in texts:
    role_by_text[tid] = "other"
    semantic_by_text[tid] = "static.%d" % tid

# panel title = direct child of Background named Title
panel_title_id = None
for g, p in root_paths.items():
    if p == "debug/Background/Title" and g in text_by_go:
        panel_title_id = text_by_go[g][0]
if panel_title_id:
    role_by_text[panel_title_id] = "panel_title"
    semantic_by_text[panel_title_id] = "panel.title"

for s in list(primary) + extra_sections:
    k = s["key"]
    if s["title_text_id"]:
        role_by_text[s["title_text_id"]] = "section_title"
        semantic_by_text[s["title_text_id"]] = "section.%s.title" % k
    if s["counter_text_id"]:
        role_by_text[s["counter_text_id"]] = "section_counter"
        semantic_by_text[s["counter_text_id"]] = "section.%s.counter" % k
    for b in s["buttons"]:
        tid = b["text_id"]
        role_by_text[tid] = "button_prefab_label"
        semantic_by_text[tid] = "button.%s" % b["enum_name"]
    for et in s["extra_texts"]:
        tid = et["text_id"]
        if k == "content_autotester":
            role_by_text[tid] = "legacy_autotester_label"
            semantic_by_text[tid] = "autotester.%s.%d" % (et["go_name"], tid)
        elif k in ("content_actors", "content_buildings"):
            role_by_text[tid] = "template_placeholder"
        elif k == "content_system" and et["go_name"].startswith("DebugBatchSize"):
            role_by_text[tid] = "runtime_batch_size_value"
            semantic_by_text[tid] = "section.content_system.batch_size_value"
        else:
            role_by_text[tid] = "other"

# refine roles for non-section texts
for tid, t in texts.items():
    if role_by_text[tid] != "other":
        continue
    p = t["path"]
    if "/Tabs/" in p or "/Tabs Right/" in p:
        role_by_text[tid] = "tab_label_placeholder"
        semantic_by_text[tid] = "placeholder.tab.%s" % t["go_name"]
    elif "/SortingTab" in p:
        role_by_text[tid] = "asset_sort_label_placeholder"
    elif p.endswith("/SearchField/InputBG/Placeholder"):
        role_by_text[tid] = "search_placeholder"
        semantic_by_text[tid] = "search.placeholder"
    elif "/BackButtonContainer/" in p or "/CloseBackground/" in p:
        role_by_text[tid] = "window_control_placeholder"
    elif "/Background/Debug/" in p:
        role_by_text[tid] = "progress_button_placeholder"
    elif "/content_actors/" in p or "/content_buildings/" in p:
        role_by_text[tid] = "template_placeholder"
    elif "/TopPart/" in p or "/runes_parent/" in p:
        role_by_text[tid] = "other_top_part"
    elif p.endswith("/ClickHitbox"):
        role_by_text[tid] = "hitbox_empty"

for tid, t in texts.items():
    t["role"] = role_by_text[tid]
    t["semantic_id"] = semantic_by_text[tid]
font_usage = collections.Counter((t["font"]["name"] or "?", t["role"]) for t in texts.values())

# ----------------------------------------------------------------------------
# 10. Localization references under root (TipButton / CenterTipCaller / LocalizedText)
# ----------------------------------------------------------------------------
PLACEHOLDER_KEYS = {"village_statistics_kingdom", "village_statistics_leader", "??????"}
loc_usage = collections.OrderedDict()
placeholder_refs = []
for go, rs in refs_by_go.items():
    for r in rs:
        cls = r["class"]
        d = r["data"]
        pairs = []
        if cls == "TipButton":
            pairs = [
                ("textOnClick", d.get("textOnClick")),
                ("textOnClickDescription", d.get("textOnClickDescription")),
                ("text_description_2", d.get("text_description_2")),
            ]
        elif cls == "CenterTipCaller":
            pairs = [("tip_id", d.get("tip_id"))]
        elif cls == "LocalizedText":
            pairs = [("key", d.get("key"))]
        for field, key in pairs:
            if not key:
                continue
            usage = {
                "path": root_paths[go], "go_id": go, "component": cls, "component_id": r["pid"], "field": field,
            }
            if cls == "LocalizedText" and key in PLACEHOLDER_KEYS:
                placeholder_refs.append(dict(usage, key=key, prefab_text=texts.get(text_by_go[go][0], {}).get("text") if go in text_by_go else None))
                continue
            if key not in loc_usage:
                rv = loc_lookup(key)
                loc_usage[key] = {
                    "key": key,
                    "en": rv["en"], "zh_cn": rv["cz"],
                    "en_source_file": rv["en_file"], "zh_cn_source_file": rv["cz_file"],
                    "en_textasset_path_id": rv["en_textasset_path_id"],
                    "zh_cn_textasset_path_id": rv["cz_textasset_path_id"],
                    "missing_in_en": rv["en"] is None,
                    "missing_in_zh_cn": rv["cz"] is None,
                    "usages": [],
                }
            loc_usage[key]["usages"].append(usage)

log("runtime localized keys referenced:", len(loc_usage), "missing zh:", sum(1 for v in loc_usage.values() if v["missing_in_zh_cn"]),
    "missing en:", sum(1 for v in loc_usage.values() if v["missing_in_en"]))

# locale debug file keys (for DebugTool windows and tab labels)
debug_locale_keys = {}
for key in sorted(set(locales["en"]["values"]) | set(locales["cz"]["values"])):
    if key in locales["en"]["values"] or key in locales["cz"]["values"]:
        pass
for key in list(locales["en"]["values"].keys()):
    en_v = locales["en"]["values"].get(key)
    cz_v = locales["cz"]["values"].get(key)
    # only keys coming from the debug file in either locale
    if (en_v and en_v[0] == "debug") or (cz_v and cz_v[0] == "debug"):
        debug_locale_keys[key] = {"en": en_v[1] if en_v else None, "zh_cn": cz_v[1] if cz_v else None,
                                  "en_file": en_v[0] if en_v else None, "zh_cn_file": cz_v[0] if cz_v else None,
                                  "missing_in_zh_cn": cz_v is None, "missing_in_en": en_v is None}

# ----------------------------------------------------------------------------
# 11. Enum coverage
# ----------------------------------------------------------------------------
panel_enum_usage = {}
for s in list(primary) + extra_sections:
    for b in s["buttons"]:
        panel_enum_usage[b["enum_name"]] = {
            "section_key": s["key"], "section_index": s["index"], "go_id": b["go_id"],
            "udb_id": b["udb_id"], "text_id": b["text_id"], "order": b["order"],
        }
enum_entries = []
enum_missing = []
for n, v in enum_items:
    e = {"name": n, "value": v, "in_panel": n in panel_enum_usage}
    if n in panel_enum_usage:
        e.update(panel_enum_usage[n])
    else:
        enum_missing.append({"name": n, "value": v})
    enum_entries.append(e)

# ----------------------------------------------------------------------------
# 12. Assemble JSON
# ----------------------------------------------------------------------------
all_texts_sorted = sorted(texts.values(), key=lambda t: t["path"])
top_components = component_list_for_go(root_go)
panel_meta = {
    "root_go_id": root_go,
    "root_go_name": gos[root_go]["name"],
    "root_path": root_paths[root_go],
    "root_components": top_components,
    "ui_debug_window_component_id": root_udw_pid,
    "title_go_id": texts[panel_title_id]["go_id"] if panel_title_id else None,
    "title_text_id": panel_title_id,
    "title_text": texts[panel_title_id]["text"] if panel_title_id else None,
    "title_path": texts[panel_title_id]["path"] if panel_title_id else None,
    "game_objects_in_subtree": len(root_set),
    "text_components_in_subtree": len(texts),
    "ui_debug_buttons_in_subtree": len(udbs),
    "primary_sections": len(primary),
    "extra_content_sections": len(extra_sections),
    "top_level_children": [{"go_id": g, "go_name": gos[g]["name"], "active": gos[g]["active"],
                            "components": [c for _, c, _ in comps_by_go.get(g, [])]} for g in kids_of(root_go)],
    "content_go_id": content_go,
    "content_path": root_paths[content_go],
}

resource_sha = sha256_file(RESOURCES)
dll_path = os.path.join(MANAGED, "Assembly-CSharp.dll")
data = {
    "schema_version": 1,
    "generated_at_utc": datetime.now(timezone.utc).isoformat(),
    "source": {
        "resources_assets": RESOURCES,
        "resources_assets_size": os.path.getsize(RESOURCES),
        "resources_assets_sha256": resource_sha,
        "assembly_csharp_dll": dll_path,
        "assembly_csharp_dll_sha256": sha256_file(dll_path),
        "unity_version": sf.unity_version,
        "enum_il": ENUM_IL,
    },
    "panel": panel_meta,
    "sections_primary": primary,
    "sections_extra": extra_sections,
    "other_content_children": other_content_children,
    "tabs": tabs,
    "right_tabs": right_tabs,
    "texts": all_texts_sorted,
    "runtime_localized_keys": list(loc_usage.values()),
    "placeholder_localized_refs": placeholder_refs,
    "enum_coverage": {
        "total": len(enum_items),
        "in_panel": len(panel_enum_usage),
        "missing_count": len(enum_missing),
        "missing": enum_missing,
        "entries": enum_entries,
    },
    "sources": {
        "fonts": {
            "note": "All translation-relevant Texts (panel title, section titles, counters, button labels) use Roboto: Roboto-Bold (path_id 7 in sharedassets0.assets, via m_FileID=4) or Roboto-Regular (resources.assets local path_id 10929). Both are Latin fonts without bundled CJK glyphs. A few placeholder Texts use the builtin default font (m_FileID=2, path_id 10102; name not resolved). NotoSansCJKsc-Bold (resources.assets Font path_id 10928) is the bundled CJK font used by LocalizedText. Chinese glyph rendering in Roboto Text components depends on Unity Legacy Text dynamic-font fallback and must be checked in-game; if tofu boxes appear, change m_FontData.m_Font of the translated Text components to 10928 (or set font at runtime).",
            "local_fonts": list(font_catalog.values()),
            "sharedassets0_fonts": list(external_font_files.values()),
            "cjk_font": {"path_id": 10928, "file": "resources.assets", "name": "NotoSansCJKsc-Bold"},
            "usage_by_role": [{"font": k[0], "role": k[1], "text_count": v} for k, v in sorted(font_usage.items(), key=lambda kv: (-kv[1], kv[0]))],
        },
        "static_prefab_text": {
            "object_type": "MonoBehaviour (UnityEngine.UI.Text, script path_id %s in globalgamemanagers.assets)" % (SCRIPT_BY_CLASS.get("Text") or ["?"])[0],
            "file": "resources.assets",
            "count_under_panel_root": len(texts),
            "note": "m_Text is serialized in each Text MonoBehaviour; button prefab labels are overwritten at runtime by UiDebugButton.Start with the GameObject name (enum name).",
        },
        "runtime_localized_text": {
            "mechanism": "TipButton.textOnClick / CenterTipCaller.tip_id / LocalizedText.key -> LocalizedTextManager -> Resources.LoadAll(\"locales/<lang>/*\") TextAssets mapped by ResourceManager in globalgamemanagers",
            "locale_code_zh_cn": "cz (locales/cz/meta_languages language_name = 中文(简体))",
            "locale_textassets": locale_meta,
            "debug_file_keys": debug_locale_keys,
            "missing_behavior": "LocalizedTextManager.getText returns the key itself when missing; dangling keys are missing from all locales/en/* and locales/cz/* TextAssets in this build.",
        },
        "code": {
            "UiDebugButton.Start_il": "IL_0011 callvirt get_name -> IL_0016 callvirt set_text (button text becomes transform.gameObject.name)",
            "UiDebugButton.Awake_il": "IL_001D call System.Enum.Parse on gameObject.name -> _debug_option (do not rename GameObjects)",
            "DebugBatchSize": "UiDebugButtonBatchSize component 204348 updates Text 247951.",
            "assembly_literal_search": "No literal 'Debug Tools', 'for general things' or 'Overlay Debug Text' string bytes in Assembly-CSharp.dll; those are prefab Text m_Text values.",
        },
    },
}

json_path = os.path.join(OUT_DIR, "debug_texts.json")
with open(json_path, "w", encoding="utf-8") as f:
    json.dump(data, f, ensure_ascii=False, indent=2)
log("wrote", json_path, os.path.getsize(json_path), "bytes")

# ----------------------------------------------------------------------------
# 13. Markdown
# ----------------------------------------------------------------------------
md = []
w = md.append


def esc(s):
    if s is None:
        return ""
    return str(s).replace("|", "\\|").replace("`", "\\`")


def code(s):
    if s is None:
        return ""
    s = str(s)
    if "`" in s:
        return "``" + s + "``"
    return "`" + s.replace("\n", "\\n") + "`"


def tcell(s):
    """Plain text for a Markdown table cell."""
    if s is None:
        return ""
    return esc(str(s).replace("\n", "\\n").replace("\r", ""))


def tcode(s):
    """Code span for a Markdown table cell (HTML escapes pipes/newlines safely)."""
    if s is None:
        return ""
    return "<code>" + html.escape(str(s), quote=False).replace("\n", "\\n").replace("|", "&#124;") + "</code>"


w("# WorldBox Debug Tools 文本清单")
w("")
w("- 生成时间（UTC）：%s" % data["generated_at_utc"])
w("- 来源：`resources.assets`（%s bytes，SHA-256 `%s`，Unity %s）" % (data["source"]["resources_assets_size"], resource_sha, sf.unity_version))
w("- 枚举来源：`analysis/il_DebugOption.txt`（%d 项）" % len(enum_items))
w("- 面板根对象：`debug`（GameObject path_id **%s**，Transform path_id **%s**），组件 `UiDebugWindow` path_id **%s**、`ScrollWindow` 等 %d 个组件。" % (root_go, go2t[root_go], root_udw_pid, len(top_components)))
w("- 根对象子树：**%d** 个 GameObject、**%d** 个 `UnityEngine.UI.Text` 组件、**%d** 个 `UiDebugButton` 组件。" % (len(root_set), len(texts), len(udbs)))
w("- 面板标题：`Debug Tools`（gameobject `Title` path_id %s，Text path_id **%s**，位于 `%s`）。" % (panel_meta["title_go_id"], panel_title_id, panel_meta["title_path"]))
w("- 标记约定：`Text path_id` 是 `UnityEngine.UI.Text` MonoBehaviour 的 path_id；`GO path_id` 是 GameObject 的 path_id；`UDB path_id` 是 `UiDebugButton` 组件的 path_id。")
w("")
w("## 1. 15 个主分区总览")
w("")
w("主分区 = Main 页签 `tab_elements` 中带 `1/15`…`15/15` 计数器的 15 个 `content_*` 区块（Main 还包含 TopPart 与 content_catch，见后文）。")
w("")
w("| # | 区块 key | 标题 / 名称 | 按钮数 | 所属页签 | 标题 Text path_id | 计数器 |")
w("|---|---|---|---:|---|---:|---|")
for s in primary:
    tabs_s = ", ".join(s["tabs"]) or "-"
    w("| %d | `%s` | %s | %d | %s | %s | %s |" % (
        s["index"], s["key"], esc(s["name"].replace("\n", " / ")), s["button_count"], esc(tabs_s),
        s["title_text_id"], esc(s["counter_text"] or "")))
w("")
w("按钮数合计：**%d**（15 个主分区）。全部 145 个 `UiDebugButton` 中另有 **%d** 个位于额外区块 `content_art`。" % (
    sum(s["button_count"] for s in primary), sum(s["button_count"] for s in extra_sections)))
w("")
w("> 注意：按钮的 prefab 静态文本是 `Fast Spawn` 这类带空格的英文，但 `UiDebugButton.Start()` 会用 `transform.gameObject.name`（即 `FastSpawn` 这类枚举名、不带空格）覆盖显示文本。因此运行时英文实际显示为枚举名，汉化按钮也应以 GameObject 名称为 key 在代码层替换，不能改 GameObject 名称（`Awake` 会 `Enum.Parse`）。")
w("")
w("## 2. 15 个主分区明细")
w("")
for s in primary:
    w("### %d. %s" % (s["index"], s["name"].split("\n")[0].rstrip()))
    w("")
    w("- 区块：`%s`（GO path_id **%s**，path `%s`）；所属页签：%s；按钮数 **%d**。" % (
        s["key"], s["go_id"], s["path"], ", ".join(s["tabs"]) or "-", s["button_count"]))
    w("- 标题+描述 Text：path_id **%s**，GO `%s` path_id **%s**，path `%s`。" % (
        s["title_text_id"], s["title_go_name"], s["title_go_id"], s["title_path"]))
    w("- 标题原文：%s" % code(s["title_text"]))
    w("- 名称：%s；描述：%s" % (code(s["name"]), code(s["description"]) if s["description"] else "（无）"))
    if s["counter_text_id"]:
        w("- 计数器 Text：path_id **%s**，%s（组件 enabled=%s）。" % (
            s["counter_text_id"], code(s["counter_text"]), s["counter_enabled"]))
    w("")
    if s["buttons"]:
        w("| 序 | GameObject / DebugOption 枚举名 | 枚举值 | prefab 文本 | Text path_id | UDB path_id | GO path_id |")
        w("|---:|---|---:|---|---:|---:|---:|")
        for b in s["buttons"]:
            w("| %d | `%s` | %s | %s | %s | %s | %s |" % (
                b["order"], b["enum_name"], b["enum_value"], esc(b["prefab_text"]), b["text_id"], b["udb_id"], b["go_id"]))
    else:
        w("（无 UiDebugButton 按钮）")
    w("")
    extras = s["extra_texts"]
    if extras:
        w("其它非按钮文本：")
        w("")
        for et in extras:
            w("- Text path_id **%s**，GO `%s` path_id %s（`%s`），enabled=%s，value=%s" % (
                et["text_id"], et["go_name"], et["go_id"], et["relative_path"], et["enabled"], code(et["text"])))
        w("")
    seps = [x for x in s["non_button_children"]]
    if seps:
        w("Grid 内非按钮子对象（顺序与预置分隔条）：" + "、".join(
            "`%s`(%s, GO %s)" % (x["go_name"], "+".join(x["components"]) or "无MonoBehaviour", x["go_id"]) for x in seps))
        w("")

w("## 3. 额外页签区块（非 15 个主分区）")
w("")
w("这些区块也在 `Content` 下，并可由其它页签的 `WindowMetaTab.tab_elements` 显示；`content_art` 含 4 个 `UiDebugButton`，其余没有 `UiDebugButton`。")
w("")
for s in extra_sections:
    w("### `%s` — %s" % (s["key"], s["name"].split("\n")[0].rstrip() if s["name"] else s["key"]))
    w("")
    w("- GO path_id **%s**；page `%s`；所属页签：%s；按钮数 **%d**。" % (s["go_id"], s["path"], ", ".join(s["tabs"]) or "-", s["button_count"]))
    if s["title_text_id"]:
        w("- 标题 Text path_id **%s**（GO `%s` path_id %s，enabled=%s）：%s" % (
            s["title_text_id"], s["title_go_name"], s["title_go_id"], s["title_enabled"], code(s["title_text"])))
        if s["description"]:
            w("- 名称：%s；描述：%s" % (code(s["name"]), code(s["description"])))
    if s["counter_text_id"]:
        w("- 计数器 Text path_id **%s**：%s（enabled=%s）" % (s["counter_text_id"], code(s["counter_text"]), s["counter_enabled"]))
    if s["buttons"]:
        w("")
        w("| 序 | GameObject / DebugOption 枚举名 | 枚举值 | prefab 文本 | Text path_id | UDB path_id | GO path_id |")
        w("|---:|---|---:|---|---:|---:|---:|")
        for b in s["buttons"]:
            w("| %d | `%s` | %s | %s | %s | %s | %s |" % (
                b["order"], b["enum_name"], b["enum_value"], esc(b["prefab_text"]), b["text_id"], b["udb_id"], b["go_id"]))
    if s["extra_texts"]:
        if s["key"] in ("content_actors", "content_buildings"):
            cnt = collections.Counter((e["go_name"], e["text"]) for e in s["extra_texts"])
            w("")
            w("- 模板占位文本（%d 个 Text 组件，重复模板块）：" % len(s["extra_texts"]))
            for (gn, tx), c in cnt.most_common():
                w("  - `%s` = %s ×%d" % (gn, code(tx), c))
            w("- 完整逐个 path_id 见 JSON `sections_extra[].extra_texts`。")
        else:
            w("")
            w("非按钮文本（%d 个）：" % len(s["extra_texts"]))
            for et in s["extra_texts"]:
                w("- Text path_id **%s**，GO `%s` path_id %s（`%s`），enabled=%s，value=%s" % (
                    et["text_id"], et["go_name"], et["go_id"], et["relative_path"], et["enabled"], code(et["text"])))
    w("")

w("### `Content` 下其它非 `content_*` 子对象")
w("")
for c in other_content_children:
    w("- `%s`（GO path_id **%s**，active=%s，path `%s`，组件 %s）" % (
        c["key"], c["go_id"], c["go_active"], c["path"], ", ".join(x["class"] for x in c["components"]) or "无"))
    for t in c["texts"]:
        w("  - Text path_id **%s**，GO `%s` path_id %s（`%s`），enabled=%s，value=%s" % (
            t["text_id"], t["go_name"], t["go_id"], t["relative_path"], t["enabled"], code(t["text"])))
    for r in c["refs"]:
        w("  - %s path_id **%s**：tip_title=%s tip_id=%s → en=%s / zh_cn=%s" % (
            r["class"], r["pid"], code(r.get("tip_title")), code(r.get("tip_id")),
            code((r.get("tip_resolved") or {}).get("en")), code((r.get("tip_resolved") or {}).get("cz"))))
w("")

w("## 4. 页签（Tabs）与层级结构")
w("")
w("根 `debug` 的 transform 直接子对象：")
for g in kids_of(root_go):
    w("- `%s`（GO path_id %s，active=%s，组件 %s）" % (gos[g]["name"], g, gos[g]["active"], ", ".join(c for _, c, _ in comps_by_go.get(g, [])) or "无"))
w("")
w("`Background` 的 transform 直接子对象：")
bg_go = find_go_by_path("debug/Background")
if bg_go:
    for g in kids_of(bg_go):
        w("- `%s`（GO %s，active=%s）" % (gos[g]["name"], g, gos[g]["active"]))
w("")
w("关键层级：`debug` → `Background` → `Scroll View` → `Viewport` → `Content` → `content_*` → `TitleBG`(TEXT_TITLE/TEXT_COUNTER) + `Grid` → 每个按钮 `UiDebugButton`（其子 `Text`，`UiDebugButton.text` 指向它）。`Tabs` 是 `Background` 的子对象；每个页签上的 `WindowMetaTab.tab_elements` 指向 `Content` 下要显示的区块（多个页签可复用同一个区块）。")
w("")
w("`Background/Tabs` 子项（顺序即页签顺序）：")
w("")
w("| # | 页签 key (GO 名) | GO path_id | 本地化 key | en | 中文（cz） | 点击动作 | 显示区块（tab_elements 的 GO 名） |")
w("|---:|---|---:|---|---|---|---|---|")
for t in tabs:
    tipkey = t.get("tip_textOnClick")
    rv = t.get("tip_resolved") or {}
    act = t.get("action") or {}
    act_s = "%s.%s" % ((act.get("target_type") or "").split(",")[0], act.get("method")) if act else ("(spacer)" if t["is_spacer"] else "-")
    elems = ", ".join((e.get("go_name") or "?") for e in t.get("tab_elements", []))
    w("| %d | `%s` | %s | %s | %s | %s | %s | %s |" % (
        t["order"], t["key"], t["go_id"], tcode(tipkey), tcode(rv.get("en")), tcode(rv.get("cz")), esc(act_s), esc(elems)))
w("")
w("右侧页签（`Tabs Right`）：")
w("")
w("| # | GO 名 | GO path_id | active | 提示 key | en | 中文 | 文本占位 |")
w("|---:|---|---:|---|---|---|---|---|")
for r in right_tabs:
    rv = r.get("tip_resolved") or {}
    w("| %d | `%s` | %s | %s | %s | %s | %s | %s |" % (
        r["order"], r["key"], r["go_id"], r["go_active"], tcode(r.get("tip_textOnClick")), tcode(rv.get("en")), tcode(rv.get("cz")),
        tcode(r.get("label_prefab_text"))))
w("")
w("页签标签注意：每个 `Tabs/*` 的 `Text` 静态值只是占位 `Stats`（对应 LocalizedText.key=`village_statistics_kingdom`）；运行时应由 `tab_debug_*` 本地化 key 或代码覆盖。`Tabs Right/*` 的显示文本同样以 `Stats` 占位。")
w("")

w("## 5. 面板内其它静态文本（Text 组件）")
w("")
w("以下为根子树内既非 15 个主分区按钮/标题、也非额外区块主要内容的 Text 组件（全部 327 个 Text 的完整列表见 JSON `texts`，每条含 role、semantic_id、path、go_id、text_id、enabled）。")
w("")
w("| Text path_id | path | GO active | Text enabled | role | value |")
w("|---:|---|---|---|---|---|")
for t in all_texts_sorted:
    if t["role"] in ("panel_title", "tab_label_placeholder", "asset_sort_label_placeholder", "search_placeholder",
                     "window_control_placeholder", "progress_button_placeholder", "other_top_part", "hitbox_empty"):
        w("| %s | `%s` | %s | %s | %s | %s |" % (t["text_id"], t["path"], t["go_active"], t["enabled"], t["role"], tcode(t["text"])))
w("")
w("面板标题 `Debug Tools`：Text path_id **%s**，GO `Title` path_id **%s**，`LocalizedText` 组件 216415（enabled=false，key=`??????`）不生效。未在 Assembly-CSharp 中找到 `Debug Tools` / `Overlay Debug Text` / `for general things` 的字符串字面量。" % (
    panel_title_id, panel_meta["title_go_id"]))
w("")

w("## 6. 运行时本地化文本（tooltip / 页签 / 占位符）")
w("")
w("这些文本不来自 `Text.m_Text`，而是组件保存的本地化 key，经 `LocalizedTextManager` 从 `Resources.LoadAll(\"locales/<lang>/*\")` 的 TextAsset（JSON）读取。简体中文对应 locale 代码 **`cz`**（`locales/cz/meta_languages` 的 `language_name` = `中文(简体)`）；`locales/ch` 是繁体。")
w("")
w("`locales/en/debug` TextAsset path_id **%s**；`locales/cz/debug` path_id **%s**；`locales/en/ui_tips` path_id **%s**；`locales/cz/ui_tips` path_id **%s**。" % (
    locale_meta.get("en/debug", {}).get("path_id"), locale_meta.get("cz/debug", {}).get("path_id"),
    locale_meta.get("en/ui_tips", {}).get("path_id"), locale_meta.get("cz/ui_tips", {}).get("path_id")))
w("")
w("| key | 来源文件 | en | 中文（cz） | 缺失 | 用到该 key 的组件数 |")
w("|---|---|---|---|---|---:|")
for k, v in loc_usage.items():
    flag = "zh 缺失" if v["missing_in_zh_cn"] else ("en 缺失" if v["missing_in_en"] else "")
    src = v["en_source_file"] or v["zh_cn_source_file"] or "（未找到定义）"
    w("| `%s` | %s | %s | %s | %s | %d |" % (
        k, src, tcode(v["en"]) if v["en"] is not None else "", tcode(v["zh_cn"]) if v["zh_cn"] is not None else "", flag, len(v["usages"])))
w("")
w("- 缺失说明：`actor`、`actor_description`、`building`、`building_description`、`idle_adult`、`idle_child`、`walk_adult`、`walk_child`、`swim_adult`、`swim_child`、`unban_all_signals`、`clear_all_achievements`、`clear_all_progress`、`unlock_all_progress`、`unlock_all_achievements`、`change_sex`、`random_kingdom_colors`、`random_skin_colors` 这 18 个 key 在当前 `locales/en/*` 和 `locales/cz/*` 全部 70 个 TextAsset 中均无定义。`LocalizedTextManager.getText` 找不到 key 时直接返回 key 本身，所以这些提示在英文/中文下都会显示原始 key（若运行时无别处 add）。")
w("- 上表只列“有实际使用”的 key；`LocalizedText` 的占位 key（`village_statistics_kingdom`、`village_statistics_leader`、`??????`）未计入，它们对应的静态占位文本见第 5 节和 JSON `placeholder_localized_refs`。")
w("- 每个 key 的完整组件级 usage（path、component path_id、字段）见 JSON `runtime_localized_keys[].usages`，共 %d 条引用。" % sum(len(v["usages"]) for v in loc_usage.values()))
w("")
w("`locales/{en,cz}/debug` 中所有 `tab_debug_*`、`dt_*` 等 39 个 key：")
w("")
w("| key | en | 中文（cz） | zh 缺失 |")
w("|---|---|---|---|")
for k, v in debug_locale_keys.items():
    w("| `%s` | %s | %s | %s |" % (k, tcode(v["en"]), tcode(v["zh_cn"]), "是" if v["missing_in_zh_cn"] else ""))
w("")

w("## 7. DebugOption（199 项）与面板按钮对照")
w("")
w("- 枚举总数：**%d**（值 0..%d，`il_DebugOption.txt`）。" % (len(enum_items), len(enum_items) - 1))
w("- 在 Debug Tools 面板 `UiDebugButton` 中出现：**%d** 个（145 个按钮，无重复；全部能在枚举中找到，且每个按钮 GameObject 名 == 枚举名）。" % len(panel_enum_usage))
w("- 未在面板中出现：**%d** 个。这些名字也不作为任何其它 GameObject 名出现在 `resources.assets` 的 49,768 个 GameObject 中。" % len(enum_missing))
w("")
w("未出现的 54 个枚举名：")
w("")
w("、".join("%s(= %d)" % (x["name"], x["value"]) for x in enum_missing))
w("")
w("完整 199 项逐项对照（值、是否出现、所在区块/GO/UDB/Text path_id）见 JSON `enum_coverage.entries`。")
w("")

w("## 8. 其他文本来源与备注")
w("")
w("- **静态 prefab Text**（`resources.assets`，`UnityEngine.UI.Text` MonoBehaviour，脚本 `Text` 在 `globalgamemanagers.assets` 的 MonoScript path_id %s）：15 个主分区标题/描述（同一 Text 内用 `\\n` 分行）、计数器、按钮 prefab 文本、额外区块文本、面板标题、占位标签。" % (SCRIPT_BY_CLASS.get("Text") or ["?"])[0])
w("- **运行时覆盖按钮文本**：`UiDebugButton.Start()` IL `get_name` → `set_text`，把按钮 `Text` 改为 GameObject 名（枚举名，无空格）。所以按钮 prefab 的 `Fast Spawn` 不是最终英文运行结果；按钮汉化必须在 `Start` 的 `set_text` 前注入字典翻译。`UiDebugButton.Awake()` 在 `Start` 之前用枚举名 `Enum.Parse`，不能改按钮 GameObject 名。")
w("- **运行时本地化 key**：页签标签、tooltip、搜索占位等来自 `TipButton` / `CenterTipCaller` / `LocalizedText` 组件字段，从 `resources.assets` 的 `TextAsset`（`locales/en/*`、`locales/cz/*` 等）读取；`globalgamemanagers` 的 `ResourceManager.m_Container` 保存 `locales/<lang>/<file>` → path_id 的映射。")
w("- **Debug Tools 相关但不在本面板的本地化**：`locales/*/debug` 里的 `dt_*`（DebugTool 窗口：Pause、Hide zeroes、Show averages 等）和 `button_debug_button`、`debug_avatars` 等；它们已存在于 `locales/cz/debug`，本清单只在 JSON `sources.runtime_localized_text.debug_file_keys` 完整收录。")
w("- **`DebugBatchSize`**：`content_system/Grid/DebugBatchSize/Text`（Text path_id 247951）静态值为 `128`，由 `UiDebugButtonBatchSize` 组件（path_id 204348）的 `updateText` 在运行时更新，不是普通标签。")
w("- **代码内字符串与其它资源文件**：`Assembly-CSharp.dll` 中未发现 `Debug Tools`、`for general things`、`Overlay Debug Text` 的 UTF-8/UTF-16 字面量；面板标题/分区标题/描述来自 prefab Text，而非 `ldstr`。`DebugConfig` 的少量 `ldstr` 是运行时日志/提示（如 premium disabled 提示），不是面板静态文字。对 `worldbox_Data` 全目录做 UTF-8/UTF-16 字面量扫描，`Debug Tools`、`for general things`、`Overlay Debug Text`、`Civ Cheats for debug/testing` 只在 `resources.assets` 命中，未出现在其它资源文件；`Search by asset id...` 的 13 次命中也在 `resources.assets`（prefab 占位 + 各语言 TextAsset）。")
w("- **无独立“描述”Text 组件**：每个分区只有 `TitleBG/TEXT_TITLE` 一个 Text，名称和描述以 `\\n` 分隔存于同一个 `m_Text`；本清单的 `name`/`description` 是拆分视图，翻译时请以 `title_text` 为准并保留换行结构。")
w("- **字体风险（重要）**：所有需要翻译的 Text（面板标题、分区标题、计数器、按钮标签）都用 Roboto：Roboto-Bold（sharedassets0.assets Font path_id 7，经 m_FileID=4 引用）或 Roboto-Regular（resources.assets Font path_id 10929）。Roboto 不含内置 CJK 字形；中文能否显示依赖 Unity Legacy Text 的动态字体回退（Windows 上可能回退到系统中文字体，但需进游戏实测）。另有少量模板/控件占位 Text 使用内置默认字体（m_FileID=2，path_id 10102，名称未解析）。游戏自带 `NotoSansCJKsc-Bold`（resources.assets Font path_id 10928，`LocalizedText` 在中文下使用它）。若实测出现方框/缺字，第二阶段需把被翻译 Text 的 `m_FontData.m_Font` 改为 10928（或运行时 `set_font`）。各 Text 的字体见 JSON `texts[].font` 与 `sources.fonts`。")
w("")

md_path = os.path.join(OUT_DIR, "debug_texts.md")
with open(md_path, "w", encoding="utf-8") as f:
    f.write("\n".join(md) + "\n")
log("wrote", md_path, os.path.getsize(md_path), "bytes")

# quick self-checks
assert len(primary) == 15
assert sum(s["button_count"] for s in primary) + sum(s["button_count"] for s in extra_sections) == len(udbs) == 145
assert all(b["enum_found"] for s in primary + extra_sections for b in s["buttons"])
log("OK: 15 primary sections,", len(udbs), "UiDebugButtons,", len(enum_missing), "enum names absent from panel")
