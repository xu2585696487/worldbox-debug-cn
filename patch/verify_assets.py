#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Verify a patched resources.assets against the original (static Texts + optional locale zh-CN patch).

Checks:
  1. UnityPy reload succeeds; object count / type counts unchanged.
  2. Raw bytes (SHA-1) of every object are unchanged except the static Text targets and
     TextAsset locales/cz/debug (path_id 9881, only when --locale-map is non-empty).
  3. Every targeted Text component, read back through its generated typetree after reload, equals the
     requested translation.
  4. Locale check (when --locale-map is given): resolves locales/cz/debug via ResourceManager.m_Container,
     verifies the JSON is valid, the original keys/order/values are unchanged, the requested new keys are
     appended with exact values, the total count is original + added, and locales/en/debug is byte-identical.
  5. Header / file stats are reported (UnityPy rewrites metadata and re-packs data, so offsets and
     metadata bytes will differ; this is expected and reported).

Usage:
  verify_assets.py <original resources.assets> <patched resources.assets> <static_map.json>
      [--locale-map locale_cz_map.json] [--game-data <worldbox_Data>] [--report report.json]
"""
from __future__ import annotations

import argparse
import collections
import gc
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
EN_DEBUG_RESOURCE_PATH = "locales/en/debug"


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(4 * 1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def load_json_no_dups(path, label):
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
    ggm = os.path.join(game_data, "globalgamemanagers")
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
    return {"resource_path": resource_path, "path_id": pids[0], "file_id": fid, "external": external}


def get_resources_file(env):
    return next(f for k, f in env.files.items() if os.path.basename(k).lower() == "resources.assets")


def read_textasset(path, pid):
    """Read TextAsset tree by path_id from a resources.assets file (no typetree generator needed)."""
    env = UnityPy.load(path)
    res = get_resources_file(env)
    try:
        o = res.objects[pid]
    except Exception:
        o = next(x for x in env.objects if x.path_id == pid and x.assets_file is res)
    d = o.read_typetree()
    return {"m_Name": d.get("m_Name"), "m_Script": d.get("m_Script") or ""}


def snapshot(path):
    env = UnityPy.load(path)
    res = get_resources_file(env)
    snap = {}
    counts = collections.Counter()
    for o in env.objects:
        if o.assets_file is not res:
            continue
        counts[o.type.name] += 1
        snap[o.path_id] = (o.type.name, o.byte_size, hashlib.sha1(o.get_raw_data()).digest())
    info = {
        "object_count": len(snap),
        "type_counts": dict(counts),
        "unity_version": res.unity_version,
        "header_version": res.header.version,
        "file_size": res.header.file_size,
        "metadata_size": res.header.metadata_size,
        "data_offset": res.header.data_offset,
    }
    del env
    gc.collect()
    return snap, info


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("original")
    ap.add_argument("patched")
    ap.add_argument("static_map")
    ap.add_argument("--locale-map", default="")
    ap.add_argument("--game-data", default=os.environ.get("WORLDBOX_DATA", DEFAULT_GAME_DATA))
    ap.add_argument("--report", default="")
    args = ap.parse_args()
    t0 = time.time()
    game_data = os.path.abspath(args.game_data)

    smap = {}
    for k, v in load_json_no_dups(args.static_map, "static_map").items():
        smap[int(k)] = v
    locale_map = {}
    if args.locale_map:
        locale_map = load_json_no_dups(args.locale_map, "locale-map")
        for k, v in locale_map.items():
            if not isinstance(v, str) or not v.strip():
                raise SystemExit("locale-map[%r] must be a non-empty string" % k)

    print("[verify_assets] snapshotting original...")
    snap_a, info_a = snapshot(args.original)
    print("[verify_assets] snapshotting patched...")
    snap_b, info_b = snapshot(args.patched)

    problems = []
    if set(snap_a) != set(snap_b):
        problems.append("object path_id set differs: only_orig=%d only_patched=%d" % (
            len(set(snap_a) - set(snap_b)), len(set(snap_b) - set(snap_a))))
    if info_a["type_counts"] != info_b["type_counts"]:
        problems.append("object type counts differ")
    diffs = []
    for pid in sorted(set(snap_a) & set(snap_b)):
        if snap_a[pid] != snap_b[pid]:
            diffs.append({
                "path_id": pid,
                "type": snap_a[pid][0],
                "old_byte_size": snap_a[pid][1],
                "new_byte_size": snap_b[pid][1],
            })

    # ---- locale checks (before/after readback) --------------------------------------------
    locale_report = None
    cz_pid = None
    en_pid = None
    if locale_map:
        cz_res = resolve_locale_resource(game_data, CZ_DEBUG_RESOURCE_PATH)
        en_res = resolve_locale_resource(game_data, EN_DEBUG_RESOURCE_PATH)
        cz_pid = cz_res["path_id"]
        en_pid = en_res["path_id"]
        en_info = {"resource_path": EN_DEBUG_RESOURCE_PATH, "path_id": en_pid, "file_id": en_res["file_id"], "external": en_res["external"]}
        if cz_pid != EXPECTED_CZ_DEBUG_PID:
            problems.append("%s resolved to path_id %s, expected %s" % (CZ_DEBUG_RESOURCE_PATH, cz_pid, EXPECTED_CZ_DEBUG_PID))
        orig_ta = read_textasset(args.original, cz_pid)
        pat_ta = read_textasset(args.patched, cz_pid)
        orig_en_ta = read_textasset(args.original, en_pid)
        pat_en_ta = read_textasset(args.patched, en_pid)
        try:
            orig_obj = json.loads(orig_ta["m_Script"])
            pat_obj = json.loads(pat_ta["m_Script"])
            json_valid = True
        except Exception as e:
            orig_obj, pat_obj, json_valid = {}, {}, False
            problems.append("locale JSON invalid: %s" % e)
        if json_valid and (not isinstance(orig_obj, dict) or not isinstance(pat_obj, dict)):
            json_valid = False
            problems.append("locale JSON root is not an object")
        orig_items = list(orig_obj.items()) if isinstance(orig_obj, dict) else []
        pat_items = list(pat_obj.items()) if isinstance(pat_obj, dict) else []
        orig_key_count = len(orig_items)
        added_keys = list(locale_map.keys())
        final_key_count = len(pat_items)
        collisions_orig = [k for k in added_keys if k in orig_obj] if isinstance(orig_obj, dict) else []
        orig_prefix_ok = pat_items[:orig_key_count] == orig_items
        appended_keys = [k for k, _ in pat_items[orig_key_count:]]
        appended_values = dict(pat_items[orig_key_count:])
        appended_order_ok = appended_keys == added_keys
        appended_values_ok = all(appended_values.get(k) == v for k, v in locale_map.items()) and len(appended_keys) == len(added_keys)
        count_ok = final_key_count == orig_key_count + len(added_keys)
        if not json_valid:
            pass
        if cz_pid != EXPECTED_CZ_DEBUG_PID:
            pass
        if pat_ta.get("m_Name") != "debug" or orig_ta.get("m_Name") != "debug":
            problems.append("TextAsset m_Name changed or not 'debug': orig=%r patched=%r" % (orig_ta.get("m_Name"), pat_ta.get("m_Name")))
        if collisions_orig:
            problems.append("locale keys already existed in original cz/debug: %s" % collisions_orig)
        if not orig_prefix_ok:
            problems.append("locale original keys/order/values were not preserved")
        if not appended_order_ok:
            problems.append("locale appended keys/order differ from locale-map: expected %s, got %s" % (added_keys, appended_keys))
        if not appended_values_ok:
            problems.append("locale appended key/value mismatch")
        if not count_ok:
            problems.append("locale key count mismatch: original %d + added %d != final %d" % (orig_key_count, len(added_keys), final_key_count))
        en_unchanged = orig_en_ta == pat_en_ta and en_pid not in {d["path_id"] for d in diffs}
        if not en_unchanged:
            problems.append("locales/en/debug (%s) changed" % en_pid)
        locale_report = {
            "language": "cz",
            "resource_path": CZ_DEBUG_RESOURCE_PATH,
            "path_id": cz_pid,
            "container_file_id": cz_res["file_id"],
            "container_external": cz_res["external"],
            "textasset_name": pat_ta.get("m_Name"),
            "json_valid": json_valid,
            "added_count": len(added_keys),
            "added_keys": added_keys,
            "original_key_count": orig_key_count,
            "final_key_count": final_key_count,
            "original_keys_order_preserved": orig_prefix_ok,
            "appended_order_matches": appended_order_ok,
            "appended_values_ok": appended_values_ok,
            "count_ok": count_ok,
            "collisions_with_original": collisions_orig,
            "script_chars_before": len(orig_ta["m_Script"]),
            "script_chars_after": len(pat_ta["m_Script"]),
            "english_debug": dict(en_info, unchanged=en_unchanged, m_Name=pat_en_ta.get("m_Name")),
        }
        if not en_unchanged and not any("locales/en/debug" in p for p in problems):
            problems.append("locales/en/debug (%s) changed" % en_pid)

    # ---- allowed diff set ----------------------------------------------------------------
    allowed = set(smap.keys())
    if locale_map and cz_pid is not None:
        allowed.add(cz_pid)
    unexpected = [d for d in diffs if d["path_id"] not in allowed]
    if unexpected:
        problems.append("non-target objects changed: %s" % unexpected[:10])
    if locale_map and cz_pid is not None:
        diff_ids = {d["path_id"] for d in diffs}
        if cz_pid not in diff_ids:
            problems.append("expected locales/cz/debug (%s) to change, but it is absent from object diffs" % cz_pid)
        if en_pid in diff_ids:
            problems.append("locales/en/debug (%s) is in object diffs" % en_pid)

    # ---- reload patched copy and read target Text values through generated typetrees -------
    env = UnityPy.load(args.patched)
    ggm_assets = os.path.join(game_data, "globalgamemanagers.assets")
    if ggm_assets not in env.files:
        env.load_file(ggm_assets)
    res = get_resources_file(env)
    gen = TypeTreeGenerator(res.unity_version)
    gen.load_local_dll_folder(os.path.join(game_data, "Managed"))
    env.typetree_generator = gen
    objs = {o.path_id: o for o in env.objects if o.assets_file is res}
    readback = {}
    for pid, expected in smap.items():
        if pid not in objs:
            readback[str(pid)] = {"ok": False, "error": "missing"}
            problems.append("target Text %s missing after reload" % pid)
            continue
        try:
            actual = objs[pid].read_typetree().get("m_Text")
        except Exception as e:
            readback[str(pid)] = {"ok": False, "error": "%s: %s" % (type(e).__name__, e)}
            problems.append("cannot read target Text %s: %s" % (pid, e))
            continue
        readback[str(pid)] = {"ok": actual == expected, "expected": expected, "actual": actual}
        if actual != expected:
            problems.append("readback mismatch for Text %s" % pid)

    header_a = {k: info_a[k] for k in ("object_count", "type_counts", "unity_version", "header_version", "file_size", "metadata_size", "data_offset")}
    header_b = {k: info_b[k] for k in ("object_count", "type_counts", "unity_version", "header_version", "file_size", "metadata_size", "data_offset")}
    if info_a["object_count"] != info_b["object_count"]:
        problems.append("object count differs")
    if info_a["unity_version"] != info_b["unity_version"] or info_a["header_version"] != info_b["header_version"]:
        problems.append("unity/header version differs")

    diff_ids = {d["path_id"] for d in diffs}
    report = {
        "ok": not problems,
        "problems": problems,
        "original": dict(info_a, path=os.path.abspath(args.original), sha256=sha256_file(args.original)),
        "patched": dict(info_b, path=os.path.abspath(args.patched), sha256=sha256_file(args.patched)),
        "size_delta": info_b["file_size"] - info_a["file_size"],
        "metadata_size_delta": info_b["metadata_size"] - info_a["metadata_size"],
        "data_offset_delta": info_b["data_offset"] - info_a["data_offset"],
        "object_diffs": diffs,
        "object_diff_count": len(diffs),
        "allowed_diff_ids": sorted(allowed),
        "static_diff_ids": sorted(p for p in diff_ids if p in smap),
        "locale_diff_ids": sorted(p for p in diff_ids if locale_map and p == cz_pid),
        "unexpected_diffs": unexpected,
        "readback": readback,
        "locale": locale_report,
    }
    if args.report:
        os.makedirs(os.path.dirname(os.path.abspath(args.report)), exist_ok=True)
        with open(args.report, "w", encoding="utf-8") as f:
            json.dump(report, f, ensure_ascii=False, indent=2)
    print("[verify_assets] ok=%s objects=%d diff_objects=%d (static=%d, locale=%d) size_delta=%+d metadata_delta=%+d data_offset_delta=%+d (%.1fs)" % (
        report["ok"], info_b["object_count"], len(diffs), len(report["static_diff_ids"]), len(report["locale_diff_ids"]),
        report["size_delta"], report["metadata_size_delta"], report["data_offset_delta"], time.time() - t0))
    for pid, r in readback.items():
        print("  Text %s: %s%s" % (pid, "OK" if r["ok"] else "FAIL", "" if r["ok"] else " " + str(r)))
    if locale_report:
        print("  Locale %s (path_id %s): keys %d -> %d, added=%d, original_order_preserved=%s, appended_values_ok=%s, json_valid=%s, en_debug_unchanged=%s" % (
            locale_report["resource_path"], locale_report["path_id"], locale_report["original_key_count"], locale_report["final_key_count"],
            locale_report["added_count"], locale_report["original_keys_order_preserved"], locale_report["appended_values_ok"],
            locale_report["json_valid"], locale_report["english_debug"]["unchanged"]))
    if problems:
        print("[verify_assets] PROBLEMS:")
        for p in problems:
            print("  -", p)
        sys.exit(1)


if __name__ == "__main__":
    main()
