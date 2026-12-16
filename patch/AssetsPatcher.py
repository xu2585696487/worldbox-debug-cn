#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Patch static Text.m_Text values and (optionally) the zh-CN locale TextAsset in a COPY of
WorldBox resources.assets - both changes are made in memory and written by ONE sf.save().

Usage:
  AssetsPatcher.py <resources.assets input> <static_map.json> <resources.assets output>
      [--locale-map locale_cz_map.json] [--game-data <worldbox_Data>] [--report report.json]

Inputs:
  static_map.json : { "<Text path_id>": "译文", ... }   (may be {} when a locale map is supplied)
  locale-map      : { "<locale key>": "译文", ... }     appended to TextAsset locales/cz/debug (path_id 9881)

Guarantees / checks:
  * the input file is only read; output is a new file;
  * locales/cz/debug is resolved through globalgamemanagers ResourceManager.m_Container and must
    resolve to resources.assets -> path_id 9881 (TextAsset "debug");
  * existing keys in that JSON are never overwritten: a collision aborts before saving;
  * existing keys/order are preserved and new keys are appended;
  * locales/en/debug (10813) and every other object are left untouched (verified by verify_assets.py).

Requires tools/pylibs (UnityPy 1.25.4 + TypeTreeGeneratorAPI 0.0.10) on PYTHONPATH.
"""
from __future__ import annotations

import argparse
import hashlib
import io
import json
import os
import sys
import time

import UnityPy
from UnityPy.helpers.TypeTreeGenerator import TypeTreeGenerator

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

DEFAULT_GAME_DATA = r"D:\steam\steamapps\common\worldbox\worldbox_Data"
EXPECTED_CZ_DEBUG_PID = 9881
CZ_DEBUG_RESOURCE_PATH = "locales/cz/debug"


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(4 * 1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def load_json_no_dups(path, label):
    """Load a JSON object and reject duplicate keys (json.loads would silently keep the last one)."""
    def hook(pairs):
        d = {}
        for k, v in pairs:
            if k in d:
                raise ValueError("duplicate JSON key %r in %s" % (k, label))
            d[k] = v
        return d
    with open(path, encoding="utf-8-sig") as f:
        obj = json.load(f, object_pairs_hook=hook)
    if not isinstance(obj, dict):
        raise SystemExit("%s must contain a JSON object" % label)
    return obj


def resolve_locale_resource(game_data, resource_path):
    """Resolve locales/<lang>/<file> through globalgamemanagers' ResourceManager.m_Container.

    Returns {resource_path, path_id, file_id, external, container_entries}. Validates that the PPtr's
    file id points to resources.assets and that the container has exactly one path_id for the path.
    """
    ggm = os.path.join(game_data, "globalgamemanagers")
    if not os.path.isfile(ggm):
        raise SystemExit("globalgamemanagers not found: " + ggm)
    env = UnityPy.load(ggm)
    sf = next(iter(env.files.values()))
    rm = next((o for o in env.objects if o.type.name == "ResourceManager"), None)
    if rm is None:
        raise SystemExit("ResourceManager not found in globalgamemanagers")
    container = rm.read_typetree().get("m_Container") or []
    hits = []
    for k, v in container:
        if k == resource_path:
            hits.append({"m_FileID": v.get("m_FileID"), "m_PathID": v.get("m_PathID")})
    pids = sorted({h["m_PathID"] for h in hits})
    if len(pids) != 1:
        raise SystemExit("ResourceManager container has %d distinct path_ids for %s: %s" % (len(pids), resource_path, pids))
    hit = hits[0]
    fid = hit["m_FileID"]
    if fid <= 0 or fid > len(sf.externals):
        raise SystemExit("invalid m_FileID %r for %s" % (fid, resource_path))
    external = sf.externals[fid - 1].path
    if os.path.basename(external).lower() != "resources.assets":
        raise SystemExit("%s does not point to resources.assets (m_FileID=%s -> %r)" % (resource_path, fid, external))
    return {
        "resource_path": resource_path,
        "path_id": pids[0],
        "file_id": fid,
        "external": external,
        "container_entries": len(hits),
    }


def open_env(path, game_data, need_typetree):
    env = UnityPy.load(path)
    ggm_assets = os.path.join(game_data, "globalgamemanagers.assets")
    if ggm_assets not in env.files:
        env.load_file(ggm_assets)
    sf = None
    for k, f in env.files.items():
        if os.path.basename(k).lower() == "resources.assets":
            sf = f
            break
    if sf is None:
        raise RuntimeError("resources.assets SerializedFile not found in environment")
    if need_typetree:
        gen = TypeTreeGenerator(sf.unity_version)
        gen.load_local_dll_folder(os.path.join(game_data, "Managed"))
        env.typetree_generator = gen
    return env, sf


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("resources_in")
    ap.add_argument("static_map")
    ap.add_argument("resources_out")
    ap.add_argument("--locale-map", default="")
    ap.add_argument("--game-data", default=os.environ.get("WORLDBOX_DATA", DEFAULT_GAME_DATA))
    ap.add_argument("--report", default="")
    args = ap.parse_args()

    t0 = time.time()
    game_data = os.path.abspath(args.game_data)

    smap_raw = load_json_no_dups(args.static_map, "static_map")
    targets = {}
    for k, v in smap_raw.items():
        try:
            pid = int(k)
        except Exception:
            raise SystemExit("static_map key is not a numeric Text path_id: %r" % (k,))
        if not isinstance(v, str) or not v:
            raise SystemExit("static_map[%s] must be a non-empty string" % k)
        targets[pid] = v

    locale_map = {}
    if args.locale_map:
        locale_raw = load_json_no_dups(args.locale_map, "locale-map")
        for k, v in locale_raw.items():
            if not isinstance(k, str) or not k:
                raise SystemExit("locale map keys must be non-empty strings")
            if not isinstance(v, str) or not v.strip():
                raise SystemExit("locale map[%r] must be a non-empty string" % k)
            locale_map[k] = v

    if not targets and not locale_map:
        raise SystemExit("both static_map and locale-map are empty; nothing to patch")

    env, sf = open_env(args.resources_in, game_data, need_typetree=True)
    objs = {o.path_id: o for o in env.objects}
    print("[AssetsPatcher] loaded %s: %d objects, unity %s (%.1fs)" % (args.resources_in, len(objs), sf.unity_version, time.time() - t0))

    # ---- static Text replacements ---------------------------------------------------------
    records = []
    for pid, new_text in targets.items():
        o = objs.get(pid)
        if o is None:
            raise SystemExit("target Text path_id %s not found in resources.assets" % pid)
        if o.type.name != "MonoBehaviour":
            raise SystemExit("target path_id %s is %s, not a Text MonoBehaviour" % (pid, o.type.name))
        tree = o.read_typetree()
        if "m_Text" not in tree:
            raise SystemExit("target path_id %s has no m_Text field (not UnityEngine.UI.Text?)" % pid)
        old_text = tree.get("m_Text", "")
        rec = {
            "text_path_id": pid,
            "old": old_text,
            "new": new_text,
            "old_byte_size": o.byte_size,
            "changed": old_text != new_text,
            "old_newline_count": old_text.count("\n"),
            "new_newline_count": new_text.count("\n"),
        }
        if rec["changed"]:
            tree["m_Text"] = new_text
            o.save_typetree(tree, nodes=o._get_typetree_node())
            rec["new_byte_size"] = o.byte_size
        else:
            rec["new_byte_size"] = o.byte_size
        records.append(rec)

    # ---- locale["cz"] additions to TextAsset locales/cz/debug (same save) -----------------
    locale_report = None
    if locale_map:
        res = resolve_locale_resource(game_data, CZ_DEBUG_RESOURCE_PATH)
        locale_pid = res["path_id"]
        if locale_pid != EXPECTED_CZ_DEBUG_PID:
            raise SystemExit("ResourceManager resolves %s to path_id %s, expected %s; refusing to patch (game data changed?)" % (
                CZ_DEBUG_RESOURCE_PATH, locale_pid, EXPECTED_CZ_DEBUG_PID))
        ta = objs.get(locale_pid)
        if ta is None or ta.type.name != "TextAsset":
            raise SystemExit("path_id %s resolved for %s is not a TextAsset in resources.assets" % (locale_pid, CZ_DEBUG_RESOURCE_PATH))
        ttree = ta.read_typetree()
        ta_byte_size_before = ta.byte_size
        if ttree.get("m_Name") != "debug":
            raise SystemExit("TextAsset %s (path_id %s) has m_Name=%r, expected 'debug'" % (CZ_DEBUG_RESOURCE_PATH, locale_pid, ttree.get("m_Name")))
        old_script = ttree.get("m_Script") or ""
        try:
            loc_obj = json.loads(old_script)
        except Exception as e:
            raise SystemExit("existing %s TextAsset is not valid JSON: %s" % (CZ_DEBUG_RESOURCE_PATH, e))
        if not isinstance(loc_obj, dict):
            raise SystemExit("existing %s JSON is not an object" % CZ_DEBUG_RESOURCE_PATH)
        orig_items = list(loc_obj.items())
        orig_keys = [k for k, _ in orig_items]
        roundtrip_identical = (json.dumps(loc_obj, ensure_ascii=False, indent=2) == old_script)
        collisions = [k for k in locale_map if k in loc_obj]
        if collisions:
            raise SystemExit("refusing to overwrite existing key(s) in %s: %s" % (CZ_DEBUG_RESOURCE_PATH, collisions))
        for k, v in locale_map.items():
            loc_obj[k] = v
        new_script = json.dumps(loc_obj, ensure_ascii=False, indent=2)
        # structural assertions before writing
        new_items = list(json.loads(new_script).items())
        if new_items[:len(orig_items)] != orig_items:
            raise SystemExit("internal error: original locale keys/order changed")
        if [k for k, _ in new_items[len(orig_items):]] != list(locale_map.keys()):
            raise SystemExit("internal error: appended locale keys differ from input order")
        ttree["m_Script"] = new_script
        ta.save_typetree(ttree, nodes=ta._get_typetree_node())
        locale_report = {
            "language": "cz",
            "resource_path": CZ_DEBUG_RESOURCE_PATH,
            "path_id": locale_pid,
            "container_resolved_path_id": locale_pid,
            "container_file_id": res["file_id"],
            "container_external": res["external"],
            "textasset_name": ttree.get("m_Name"),
            "added_count": len(locale_map),
            "original_key_count": len(orig_items),
            "final_key_count": len(orig_items) + len(locale_map),
            "original_keys": orig_keys,
            "added": [{"key": k, "value": v} for k, v in locale_map.items()],
            "original_order_preserved": True,
            "original_roundtrip_identical": roundtrip_identical,
            "script_chars_before": len(old_script),
            "script_chars_after": len(new_script),
            "byte_size_before": ta_byte_size_before,
            "byte_size_after": ta.byte_size,
        }
        print("[AssetsPatcher] locale %s: TextAsset path_id %s, keys %d -> %d, chars %d -> %d" % (
            CZ_DEBUG_RESOURCE_PATH, locale_pid, len(orig_items), len(orig_items) + len(locale_map), len(old_script), len(new_script)))

    out_dir = os.path.dirname(os.path.abspath(args.resources_out))
    os.makedirs(out_dir, exist_ok=True)
    data = sf.save()
    tmp = args.resources_out + ".tmp"
    with open(tmp, "wb") as f:
        f.write(data)
    os.replace(tmp, args.resources_out)
    print("[AssetsPatcher] wrote %s (%d bytes, %.1fs)" % (args.resources_out, len(data), time.time() - t0))

    report = {
        "input": os.path.abspath(args.resources_in),
        "input_sha256": sha256_file(args.resources_in),
        "output": os.path.abspath(args.resources_out),
        "output_size": len(data),
        "output_sha256": hashlib.sha256(data).hexdigest(),
        "static_map": os.path.abspath(args.static_map),
        "locale_map": os.path.abspath(args.locale_map) if args.locale_map else None,
        "targets": records,
        "changed_count": sum(1 for r in records if r["changed"]),
        "locale": locale_report,
    }
    if args.report:
        with open(args.report, "w", encoding="utf-8") as f:
            json.dump(report, f, ensure_ascii=False, indent=2)
    print("[AssetsPatcher] changed %d/%d target Text components; locale added %d key(s)" % (
        report["changed_count"], len(records), (locale_report or {}).get("added_count", 0)))
    for r in records:
        print("  text %s: %r -> %r (%d -> %d bytes)" % (
            r["text_path_id"], r["old"], r["new"], r["old_byte_size"], r["new_byte_size"]))
    if locale_report:
        for item in locale_report["added"]:
            print("  locale cz.%s = %r" % (item["key"], item["value"]))


if __name__ == "__main__":
    main()
