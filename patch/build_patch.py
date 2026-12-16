#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Build the WorldBox Debug Tools Chinese patch into patch/out/.

Pipeline:
  translations/*.json + inventory/debug_texts.json
    -> out/button_map.tsv + out/static_map.json + out/locale_cz_map.json
    -> DllPatcher.exe       (Mono.Cecil: inject DebugToolsI18n + call in UiDebugButton.Start)
    -> AssetsPatcher.py     (UnityPy: replace static Text.m_Text AND append locale["cz"] to TextAsset 9881, one save)
    -> verification         (ILDumpPatched + RunPatchedHelper + verify_assets.py incl. locale check)
    -> out/build_manifest.json

Read-only on the game install. Does not deploy anything (apply.ps1 does that).
"""
from __future__ import annotations

import argparse
import collections
import datetime
import glob
import hashlib
import json
import locale
import os
import re
import shutil
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
PROJECT = os.path.dirname(HERE)
DEFAULT_GAME_DATA = r"D:\steam\steamapps\common\worldbox\worldbox_Data"
DEFAULT_TRANSLATIONS = os.path.join(PROJECT, "translations")
DEFAULT_INVENTORY = os.path.join(PROJECT, "inventory", "debug_texts.json")
DEFAULT_OUT = os.path.join(HERE, "out")
PYLIBS = os.path.join(PROJECT, "tools", "pylibs")
PYTHON = sys.executable

CECIL_DLL = os.path.join(PROJECT, "tools", "pkgs", "mono.cecil.0.11.6", "lib", "net40", "Mono.Cecil.dll")
CSC = r"C:\Windows\Microsoft.NET\Framework64\v4.0.30319\csc.exe"


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(4 * 1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def iso_now():
    return datetime.datetime.now(datetime.timezone.utc).isoformat()


def decode_console(b):
    if isinstance(b, str):
        return b
    for enc in ("utf-8", locale.getpreferredencoding(False) or "mbcs", "gbk", "mbcs"):
        try:
            return b.decode(enc)
        except Exception:
            continue
    return b.decode("utf-8", errors="replace")


def run(cmd, env=None, cwd=None, timeout=600):
    p = subprocess.run(cmd, env=env, cwd=cwd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=timeout)
    return p.returncode, decode_console(p.stdout or b"")


def child_env(extra=None):
    env = os.environ.copy()
    env["PYTHONPATH"] = PYLIBS + os.pathsep + env.get("PYTHONPATH", "")
    env["PYTHONIOENCODING"] = "utf-8"
    if extra:
        env.update(extra)
    return env


def tsv_escape(s):
    return s.replace("\\", "\\\\").replace("\t", "\\t").replace("\n", "\\n").replace("\r", "")


def load_translations(translations_dir, inv, allow_sample=True, exclude_sample=False):
    allowed_buttons = {e["name"] for e in inv["enum_coverage"]["entries"] if e.get("in_panel")}
    texts = {int(t["text_id"]): t for t in inv["texts"]}
    semantic = {}
    for tid, t in texts.items():
        sid = t.get("semantic_id")
        if sid:
            semantic.setdefault(sid, tid)
    # helper for ordering/validation
    button_meta = {}
    for si, s in enumerate(inv["sections_primary"] + inv["sections_extra"]):
        for b in s.get("buttons", []):
            button_meta[b["enum_name"]] = {
                "section_key": s["key"], "section_index": s.get("index"),
                "order": b["order"], "text_id": b["text_id"],
                "prefab_text": b.get("prefab_text"),
            }

    paths = sorted(glob.glob(os.path.join(translations_dir, "*.json")))
    files = []
    for p in paths:
        try:
            with open(p, encoding="utf-8-sig") as f:
                obj = json.load(f)
        except Exception as e:
            raise SystemExit("cannot parse translation file %s: %s" % (p, e))
        if not isinstance(obj, dict):
            raise SystemExit("translation file must contain a JSON object: %s" % p)
        meta = obj.get("_meta") or {}
        is_sample = bool(meta.get("sample")) or ("sample" in os.path.basename(p).lower())
        if is_sample and (exclude_sample or not allow_sample):
            continue
        files.append({"path": p, "name": os.path.basename(p), "obj": obj, "is_sample": is_sample})
    files.sort(key=lambda x: (0 if x["is_sample"] else 1, x["name"]))

    buttons = {}
    static = {}
    button_src = {}
    static_src = {}
    locale_map = {}
    locale_src = {}
    # Only the runtime-localization keys that are currently missing from the zh-CN (cz) locale are
    # accepted here; any other key is a typo/unknown key and fails the build.
    allowed_locale_keys = {k["key"] for k in inv.get("runtime_localized_keys", []) if k.get("missing_in_zh_cn")}
    warnings = []
    applied_log = []

    def apply_button(k, v, f):
        nonlocal buttons
        if k not in allowed_buttons:
            raise SystemExit("%s: unknown button key %r (must be one of the 145 panel DebugOption names)" % (f["name"], k))
        if not isinstance(v, str) or not v.strip():
            raise SystemExit("%s: button %r value must be a non-empty string" % (f["name"], k))
        if v != v.strip():
            warnings.append("%s: button %r has leading/trailing whitespace" % (f["name"], k))
        if k in buttons:
            applied_log.append("override button %s: %r (%s) -> %r (%s)" % (k, buttons[k], button_src[k], v, f["name"]))
        buttons[k] = v
        button_src[k] = f["name"]

    def resolve_static_key(k, f):
        if isinstance(k, str) and k in semantic:
            return semantic[k]
        if isinstance(k, str) and k.isdigit() and int(k) in texts:
            return int(k)
        raise SystemExit("%s: static key %r is neither a semantic_id nor a Text path_id in inventory" % (f["name"], k))

    def apply_static(k, v, f):
        tid = resolve_static_key(k, f)
        if not isinstance(v, str) or not v:
            raise SystemExit("%s: static[%r] value must be a non-empty string" % (f["name"], k))
        role = texts[tid].get("role")
        if role == "button_prefab_label":
            warnings.append("%s: static[%r] targets button prefab Text %s (%s); UiDebugButton.Start() overwrites it at runtime - use buttons[%s] instead" % (
                f["name"], k, tid, texts[tid].get("semantic_id"), texts[tid].get("semantic_id", "").split(".")[-1]))
        if role == "section_counter":
            warnings.append("%s: static[%r] targets section counter %s; counters are normally not translated" % (f["name"], k, tid))
        if tid in static:
            applied_log.append("override static %s: %r (%s) -> %r (%s)" % (tid, static[tid], static_src[tid], v, f["name"]))
        static[tid] = v
        static_src[tid] = f["name"]

    def apply_locale(lang, k, v, f):
        if lang != "cz":
            raise SystemExit("%s: unsupported locale %r (only 'cz' = Simplified Chinese is allowed)" % (f["name"], lang))
        if not isinstance(k, str) or k not in allowed_locale_keys:
            raise SystemExit("%s: unknown locale[cz] key %r (only the %d missing runtime-localization keys are accepted)" % (
                f["name"], k, len(allowed_locale_keys)))
        if not isinstance(v, str) or not v.strip():
            raise SystemExit("%s: locale[cz][%r] value must be a non-empty string" % (f["name"], k))
        if k in locale_map:
            applied_log.append("override locale cz.%s: %r (%s) -> %r (%s)" % (k, locale_map[k], locale_src[k], v, f["name"]))
        locale_map[k] = v
        locale_src[k] = f["name"]

    for f in files:
        obj = f["obj"]
        has_structured = ("buttons" in obj) or ("static" in obj) or ("static_texts" in obj) or ("locale" in obj)
        if has_structured:
            for k, v in (obj.get("buttons") or {}).items():
                apply_button(k, v, f)
            for k, v in (obj.get("static") or obj.get("static_texts") or {}).items():
                apply_static(k, v, f)
            loc = obj.get("locale")
            if loc is not None:
                if not isinstance(loc, dict):
                    raise SystemExit("%s: top-level 'locale' must be an object of the form {\"cz\": {key: text}}" % f["name"])
                for lang, kv in loc.items():
                    if not isinstance(kv, dict):
                        raise SystemExit("%s: locale[%r] must be an object {key: text}" % (f["name"], lang))
                    for k, v in kv.items():
                        apply_locale(lang, k, v, f)
            # root keys other than _meta/buttons/static/locale are ignored only if prefixed with "_"
            stray = [k for k in obj if k not in ("_meta", "buttons", "static", "static_texts", "locale") and not k.startswith("_")]
            if stray:
                warnings.append("%s: ignored top-level keys %s" % (f["name"], stray))
        else:
            # flat fallback: enum names -> buttons, path ids / semantic ids -> static
            for k, v in obj.items():
                if k.startswith("_"):
                    continue
                if k in allowed_buttons:
                    apply_button(k, v, f)
                elif (isinstance(k, str) and k in semantic) or (isinstance(k, str) and k.isdigit() and int(k) in texts):
                    apply_static(k, v, f)
                else:
                    raise SystemExit("%s: unrecognized flat translation key %r (not an in-panel DebugOption and not a Text id/semantic_id)" % (f["name"], k))

    ordered_buttons = sorted(buttons.keys(), key=lambda k: (
        0 if button_meta[k]["section_index"] is not None else 1,
        button_meta[k]["section_index"] if button_meta[k]["section_index"] is not None else 999,
        button_meta[k]["section_key"], button_meta[k]["order"], k))
    button_entries = []
    for k in ordered_buttons:
        m = button_meta[k]
        button_entries.append({
            "enum_name": k, "translation": buttons[k], "source_file": button_src[k],
            "section_key": m["section_key"], "section_index": m["section_index"], "order": m["order"],
            "prefab_text_id": m["text_id"], "prefab_text": m["prefab_text"],
        })
    static_entries = []
    for tid in sorted(static.keys(), key=lambda x: (texts[x]["path"])):
        t = texts[tid]
        static_entries.append({
            "text_id": tid, "semantic_id": t.get("semantic_id"), "role": t.get("role"),
            "path": t.get("path"), "old": t.get("text"), "new": static[tid], "source_file": static_src[tid],
        })
    locale_entries = []
    for k in locale_map:
        locale_entries.append({
            "language": "cz", "resource_path": "locales/cz/debug", "key": k,
            "translation": locale_map[k], "source_file": locale_src[k],
        })
    return {
        "files": files, "buttons": button_entries, "static": static_entries, "locale": locale_entries,
        "button_map": {e["enum_name"]: e["translation"] for e in button_entries},
        "static_map": {str(e["text_id"]): e["new"] for e in static_entries},
        "locale_cz_map": locale_map,
        "warnings": warnings, "applied_log": applied_log,
        "allowed_button_count": len(allowed_buttons),
        "allowed_locale_keys": sorted(allowed_locale_keys),
    }


def extract_method_block(il_text, method_name):
    lines = il_text.replace("\r\n", "\n").split("\n")
    start = None
    sig = re.compile(r"^  METHOD .*\b" + re.escape(method_name) + r"\(")
    for i, ln in enumerate(lines):
        if sig.search(ln):
            start = i
            break
    if start is None:
        return None
    end = len(lines)
    for j in range(start + 1, len(lines)):
        if lines[j].startswith("  METHOD "):
            end = j
            break
        if lines[j].startswith("TYPE "):
            end = j
            break
    return "\n".join(lines[start:end]).rstrip()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--translations-dir", default=DEFAULT_TRANSLATIONS)
    ap.add_argument("--inventory", default=DEFAULT_INVENTORY)
    ap.add_argument("--out-dir", default=DEFAULT_OUT)
    ap.add_argument("--game-data", default=os.environ.get("WORLDBOX_DATA", DEFAULT_GAME_DATA))
    ap.add_argument("--exclude-sample", action="store_true")
    args = ap.parse_args()
    t0 = time.time()
    out_dir = os.path.abspath(args.out_dir)
    os.makedirs(out_dir, exist_ok=True)
    game_data = os.path.abspath(args.game_data)
    resources_in = os.path.join(game_data, "resources.assets")
    managed = os.path.join(game_data, "Managed")
    dll_in = os.path.join(managed, "Assembly-CSharp.dll")
    for p in (args.inventory, resources_in, dll_in):
        if not os.path.isfile(p):
            raise SystemExit("missing input: " + p)

    with open(args.inventory, encoding="utf-8") as f:
        inv = json.load(f)
    tr = load_translations(args.translations_dir, inv, exclude_sample=args.exclude_sample)
    if not tr["button_map"]:
        raise SystemExit("no button translations found in " + args.translations_dir)
    print("[build] translation files: %s" % ", ".join("%s%s" % (f["name"], "(sample)" if f["is_sample"] else "") for f in tr["files"]))
    print("[build] buttons mapped: %d / %d panel buttons; static Texts mapped: %d; locale cz keys: %d" % (
        len(tr["button_map"]), tr["allowed_button_count"], len(tr["static_map"]), len(tr["locale_cz_map"])))
    for wmsg in tr["warnings"]:
        print("[build] WARN:", wmsg)
    for l in tr["applied_log"]:
        print("[build]", l)

    # --- write mapping files ---
    tsv_path = os.path.join(out_dir, "button_map.tsv")
    with open(tsv_path, "w", encoding="utf-8", newline="\n") as f:
        f.write("# DebugOption enum name\tChinese display text\n")
        for k in sorted(tr["button_map"].keys()):
            f.write("%s\t%s\n" % (k, tsv_escape(tr["button_map"][k])))
    static_map_path = os.path.join(out_dir, "static_map.json")
    with open(static_map_path, "w", encoding="utf-8", newline="\n") as f:
        json.dump(tr["static_map"], f, ensure_ascii=False, indent=2)
    locale_map_path = os.path.join(out_dir, "locale_cz_map.json")
    with open(locale_map_path, "w", encoding="utf-8", newline="\n") as f:
        json.dump(tr["locale_cz_map"], f, ensure_ascii=False, indent=2)

    # --- compile helper exes if missing ---
    for exe, src, extra in (
        ("DllPatcher.exe", "DllPatcher.cs", ["/r:" + CECIL_DLL]),
        ("ILDumpPatched.exe", "ILDumpPatched.cs", []),
        ("RunPatchedHelper.exe", "RunPatchedHelper.cs", []),
    ):
        exe_path = os.path.join(HERE, exe)
        src_path = os.path.join(HERE, src)
        if not os.path.isfile(exe_path) or os.path.getmtime(src_path) > os.path.getmtime(exe_path):
            cmd = [CSC, "/nologo", "/target:exe", "/out:" + exe_path] + extra + [src_path]
            rc, so = run(cmd)
            if rc != 0:
                print(so)
                raise SystemExit("failed to compile %s" % src)
            print("[build] compiled", exe)

    # --- patch DLL ---
    dll_out = os.path.join(out_dir, "Assembly-CSharp.dll")
    env_dll = child_env({"WB_MANAGED": managed})
    rc, so = run([os.path.join(HERE, "DllPatcher.exe"), dll_in, tsv_path, dll_out], env=env_dll)
    print(so.rstrip())
    if rc != 0 or not os.path.isfile(dll_out):
        raise SystemExit("DllPatcher failed (exit %s)" % rc)

    # --- verify DLL via ILDumpPatched (original vs patched) + runtime helper smoke test ---
    ildump = os.path.join(HERE, "ILDumpPatched.exe")
    rc_o, il_orig = run([ildump, "type", "UiDebugButton", "il"], env=child_env({"WB_MANAGED": managed, "WB_TARGET_DLL": dll_in}))
    rc_p, il_patched = run([ildump, "type", "UiDebugButton", "il"], env=child_env({"WB_MANAGED": managed, "WB_TARGET_DLL": dll_out}))
    if rc_o != 0 or rc_p != 0:
        print("ILDump original rc=%s patched rc=%s" % (rc_o, rc_p))
        print(il_patched[-2000:])
        raise SystemExit("ILDumpPatched could not read original/patched assembly")
    awake_o = extract_method_block(il_orig, "Awake")
    awake_p = extract_method_block(il_patched, "Awake")
    start_o = extract_method_block(il_orig, "Start")
    start_p = extract_method_block(il_patched, "Start")
    checks = {}
    checks["ildump_original_ok"] = rc_o == 0
    checks["ildump_patched_ok"] = rc_p == 0
    checks["awake_unchanged"] = awake_o is not None and awake_o == awake_p
    checks["awake_contains_enum_parse"] = bool(awake_p and "System.Enum.Parse" in awake_p)
    checks["start_original_no_helper"] = bool(start_o and "DebugToolsI18n" not in start_o)
    checks["start_has_helper_call"] = bool(start_p and start_p.count("DebugToolsI18n.GetDisplayName") == 1)
    checks["start_helper_before_set_text"] = bool(start_p and start_p.find("DebugToolsI18n.GetDisplayName") >= 0 and
                                                  start_p.find("DebugToolsI18n.GetDisplayName") < start_p.find("UI.Text.set_text"))
    rc_h, il_helper = run([ildump, "type", "DebugToolsI18n", "il"], env=child_env({"WB_MANAGED": managed, "WB_TARGET_DLL": dll_out}))
    checks["ildump_helper_ok"] = rc_h == 0 and "TYPE DebugToolsI18n" in il_helper and "METHOD static String GetDisplayName" in il_helper
    rc_run, run_out = run([os.path.join(HERE, "RunPatchedHelper.exe"), managed, dll_out, tsv_path], env=child_env())
    checks["runtime_helper_smoke_ok"] = rc_run == 0 and "OK:" in run_out
    print("[build] DLL verification:", json.dumps(checks, ensure_ascii=False))
    print("[build] runtime helper:", run_out.strip())
    if not all(checks.values()):
        raise SystemExit("DLL verification failed: %s" % {k: v for k, v in checks.items() if not v})
    with open(os.path.join(out_dir, "ildump_UiDebugButton_original.txt"), "w", encoding="utf-8") as f:
        f.write(il_orig)
    with open(os.path.join(out_dir, "ildump_UiDebugButton_patched.txt"), "w", encoding="utf-8") as f:
        f.write(il_patched)
    with open(os.path.join(out_dir, "ildump_DebugToolsI18n_patched.txt"), "w", encoding="utf-8") as f:
        f.write(il_helper)

    # --- patch resources.assets ---
    assets_out = os.path.join(out_dir, "resources.assets")
    assets_patch_report = os.path.join(out_dir, "assets_patch_report.json")
    assets_verify_report = os.path.join(out_dir, "assets_verify_report.json")
    if tr["static_map"] or tr["locale_cz_map"]:
        rc_a, so_a = run([PYTHON, os.path.join(HERE, "AssetsPatcher.py"), resources_in, static_map_path, assets_out,
                          "--locale-map", locale_map_path, "--game-data", game_data, "--report", assets_patch_report], env=child_env())
        print(so_a.rstrip())
        if rc_a != 0:
            raise SystemExit("AssetsPatcher failed (exit %s)" % rc_a)
        rc_v, so_v = run([PYTHON, os.path.join(HERE, "verify_assets.py"), resources_in, assets_out, static_map_path,
                          "--locale-map", locale_map_path, "--game-data", game_data, "--report", assets_verify_report], env=child_env(), timeout=900)
        print(so_v.rstrip())
        if rc_v != 0:
            raise SystemExit("verify_assets failed (exit %s)" % rc_v)
        with open(assets_verify_report, encoding="utf-8") as f:
            assets_verify = json.load(f)
        with open(assets_patch_report, encoding="utf-8") as f:
            assets_patch = json.load(f)
        changed_static = sum(1 for r in assets_patch.get("targets", []) if r.get("changed"))
        locale_info = assets_verify.get("locale") or {}
        locale_added = 1 if locale_info.get("added_count", 0) > 0 else 0
        expected_diff_count = changed_static + locale_added
        assets_checks = {
            "ok": assets_verify["ok"],
            "object_count": assets_verify["patched"]["object_count"],
            "object_diff_count": assets_verify["object_diff_count"],
            "expected_diff_count": expected_diff_count,
            "diff_count_matches": assets_verify["object_diff_count"] == expected_diff_count,
            "static_changed_count": changed_static,
            "unexpected_diff_count": len(assets_verify["unexpected_diffs"]),
            "readback_all_ok": all(v.get("ok") for v in assets_verify["readback"].values()),
            "file_size_delta": assets_verify["size_delta"],
            "metadata_size_delta": assets_verify["metadata_size_delta"],
            "data_offset_delta": assets_verify["data_offset_delta"],
            "locale": locale_info,
        }
        if not assets_checks["diff_count_matches"]:
            raise SystemExit("object diff count mismatch: expected %d (static changed %d + locale TextAsset %d), got %d" % (
                expected_diff_count, changed_static, locale_added, assets_verify["object_diff_count"]))
    else:
        # no static/locale translations: still emit a byte-identical copy so apply.ps1 has a complete file set
        shutil.copyfile(resources_in, assets_out)
        assets_checks = {"ok": True, "skipped": True, "note": "no static/locale translations; resources.assets copied unchanged"}
        print("[build] no static/locale translations; resources.assets copied unchanged")

    manifest = {
        "schema_version": 1,
        "generated_at_utc": iso_now(),
        "game_data": game_data,
        "translation_files": [{"file": f["name"], "sha256": sha256_file(f["path"]), "is_sample": f["is_sample"]} for f in tr["files"]],
        "base_original": {
            "resources_assets": {"path": resources_in, "size": os.path.getsize(resources_in), "sha256": sha256_file(resources_in)},
            "assembly_csharp_dll": {"path": dll_in, "size": os.path.getsize(dll_in), "sha256": sha256_file(dll_in)},
        },
        "mapping": {
            "button_count": len(tr["buttons"]),
            "static_count": len(tr["static"]),
            "locale_count": len(tr["locale"]),
            "locale_cz_keys": list(tr["locale_cz_map"].keys()),
            "buttons": tr["buttons"],
            "static": tr["static"],
            "locale": tr["locale"],
            "warnings": tr["warnings"],
            "override_log": tr["applied_log"],
        },
        "outputs": {
            "resources_assets": {"path": os.path.abspath(assets_out), "size": os.path.getsize(assets_out), "sha256": sha256_file(assets_out)},
            "assembly_csharp_dll": {"path": os.path.abspath(dll_out), "size": os.path.getsize(dll_out), "sha256": sha256_file(dll_out)},
            "button_map_tsv": {"path": os.path.abspath(tsv_path), "sha256": sha256_file(tsv_path)},
            "static_map_json": {"path": os.path.abspath(static_map_path), "sha256": sha256_file(static_map_path)},
            "locale_cz_map_json": {"path": os.path.abspath(locale_map_path), "sha256": sha256_file(locale_map_path)},
        },
        "verification": {
            "dll": checks,
            "runtime_helper_output": run_out.strip(),
            "assets": assets_checks,
            "ildump_patched_start": start_p,
            "ildump_awake_unchanged": checks["awake_unchanged"],
        },
    }
    manifest_path = os.path.join(out_dir, "build_manifest.json")
    with open(manifest_path, "w", encoding="utf-8", newline="\n") as f:
        json.dump(manifest, f, ensure_ascii=False, indent=2)
    print("[build] DONE in %.1fs" % (time.time() - t0))
    print("[build] out: %s" % os.path.abspath(assets_out))
    print("[build] dll: %s" % os.path.abspath(dll_out))
    print("[build] manifest: %s" % manifest_path)


if __name__ == "__main__":
    main()
