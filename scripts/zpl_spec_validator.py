#!/usr/bin/env python3
"""
Zero-dependency ZPL II, GS1-128 SSCC-18, and Amazon FBA FNSKU specification validator
and DPI coordinate scaler.

License: MIT
Interactive browser-local tool: https://tradeprofit.windseed.app/tools/zpl-label-workbench
"""

from __future__ import annotations

import argparse
import csv
import json
import math
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
EXAMPLES_DIR = ROOT / "examples"


def gs1_check_digit(payload_without_check: str) -> str:
    """Compute GS1 Modulo-10 check digit (weights 3, 1 alternating from rightmost digit)."""
    if not payload_without_check.isdigit():
        raise ValueError(f"GS1 payload must be numeric, got: {payload_without_check!r}")
    total = 0
    for idx, ch in enumerate(reversed(payload_without_check)):
        weight = 3 if idx % 2 == 0 else 1
        total += int(ch) * weight
    return str((10 - (total % 10)) % 10)


def validate_gs1_number(full_number: str, expected_len: int) -> bool:
    """Return True if full_number has expected_len digits and a valid GS1 Mod-10 check digit."""
    if len(full_number) != expected_len or not full_number.isdigit():
        return False
    return full_number[-1] == gs1_check_digit(full_number[:-1])


def code128_modules(payload: str, subset: str = "B", has_fnc1: bool = False) -> int:
    """
    Compute ISO/IEC 15417 Code 128 bar module count (excluding quiet zones):
    - Start code: 11 modules
    - Optional FNC1 (GS1-128): 11 modules
    - Subset A/B: 11 modules per character
    - Subset C: 11 modules per 2 digits (must be even-length numeric)
    - Mod-103 check character: 11 modules
    - Stop pattern: 13 modules
    """
    modules = 11 + (11 if has_fnc1 else 0)
    if subset.upper() == "C":
        if not payload.isdigit() or len(payload) % 2 != 0:
            raise ValueError("Code 128C payload must be an even-length digit string.")
        modules += (len(payload) // 2) * 11
    elif subset.upper() in ("A", "B"):
        modules += len(payload) * 11
    else:
        raise ValueError(f"Unsupported subset: {subset}")
    modules += 11 + 13
    return modules


def barcode_fit_check(
    payload: str,
    label_width_in: float,
    dpi: int,
    by_dots: int,
    subset: str = "B",
    has_fnc1: bool = False,
    min_quiet_in: float = 0.25,
    min_x_mil: float = 9.8,
) -> dict:
    """Check whether a Code 128 / GS1-128 barcode fits a thermal label with compliant X-dim & quiet zone."""
    mods = code128_modules(payload, subset=subset, has_fnc1=has_fnc1)
    label_dots = round(label_width_in * dpi)
    bars_dots = mods * by_dots
    bars_in = bars_dots / dpi
    x_mil = (by_dots * 1000.0) / dpi
    x_mm = (by_dots * 25.4) / dpi
    side_margin_dots = (label_dots - bars_dots) / 2.0
    side_margin_in = side_margin_dots / dpi
    iso_quiet_in = (10 * by_dots) / dpi
    required_quiet_in = max(min_quiet_in, iso_quiet_in)

    return {
        "payload": payload,
        "subset": subset.upper(),
        "has_fnc1": has_fnc1,
        "modules": mods,
        "dpi": dpi,
        "by_dots": by_dots,
        "x_dimension_mil": round(x_mil, 2),
        "x_dimension_mm": round(x_mm, 3),
        "label_width_dots": label_dots,
        "bars_width_dots": bars_dots,
        "bars_width_in": round(bars_in, 3),
        "centered_side_margin_dots": round(side_margin_dots, 1),
        "centered_side_margin_in": round(side_margin_in, 3),
        "required_quiet_in": round(required_quiet_in, 3),
        "passes_x_dimension": x_mil >= min_x_mil,
        "passes_quiet_zone": side_margin_in >= required_quiet_in,
        "passes_all": (x_mil >= min_x_mil) and (side_margin_in >= required_quiet_in),
    }


def scale_zpl(zpl_text: str, from_dpi: int, to_dpi: int) -> str:
    """
    Scale dot-based ZPL II coordinates and dimensions from from_dpi to to_dpi.
    Note: ^BY is scaled using ceil() so barcode X-dimensions never drop below target floor;
    ^GFA raw bitmaps are NOT resampled by this lightweight text scaler.
    """
    ratio = to_dpi / from_dpi

    def sc(val: str) -> str:
        if not val or not val.lstrip("-").isdigit():
            return val
        return str(max(1, round(int(val) * ratio))) if int(val) > 0 else val

    def repl_pair(m: re.Match) -> str:
        cmd, a, b = m.group(1), m.group(2), m.group(3)
        rest = m.group(4) or ""
        return f"{cmd}{sc(a)},{sc(b)}{rest}"

    out = zpl_text
    # ^PW, ^LL
    out = re.sub(r"(\^(?:PW|LL))(\d+)", lambda m: f"{m.group(1)}{sc(m.group(2))}", out)
    # ^FOx,y[,z] and ^FTx,y[,z]
    out = re.sub(r"(\^(?:FO|FT))(\d+),(\d+)(,\d+)?", repl_pair, out)
    # ^A0o,h[,w]
    out = re.sub(
        r"(\^A0[NRIB]),(\d+)(?:,(\d+))?",
        lambda m: f"{m.group(1)},{sc(m.group(2))}" + (f",{sc(m.group(3))}" if m.group(3) else ""),
        out,
    )
    # ^CFf,h[,w]
    out = re.sub(
        r"(\^CF[A-Z0-9]),(\d+)(?:,(\d+))?",
        lambda m: f"{m.group(1)},{sc(m.group(2))}" + (f",{sc(m.group(3))}" if m.group(3) else ""),
        out,
    )
    # ^GBw,h,t[,c,r]
    out = re.sub(
        r"(\^GB)(\d+),(\d+),(\d+)",
        lambda m: f"{m.group(1)}{sc(m.group(2))},{sc(m.group(3))},{sc(m.group(4))}",
        out,
    )
    # ^FBwidth,lines,spacing,...
    out = re.sub(
        r"(\^FB)(\d+),(\d+),(-?\d+)",
        lambda m: f"{m.group(1)}{sc(m.group(2))},{m.group(3)},{sc(m.group(4))}",
        out,
    )
    # ^BYw[,r[,h]] — use ceil for module width w to protect barcode X-dimension floor!
    def repl_by(m: re.Match) -> str:
        w = max(1, math.ceil(int(m.group(1)) * ratio))
        r = m.group(2)
        h = m.group(3)
        res = f"^BY{w}"
        if r is not None:
            res += f",{r}"
        if h is not None:
            res += f",{sc(h)}"
        return res

    out = re.sub(r"\^BY(\d+)(?:,([0-9.]+))?(?:,(\d+))?", repl_by, out)
    # ^BCo,h,...
    out = re.sub(
        r"(\^BC[NRIB]),(\d+)",
        lambda m: f"{m.group(1)},{sc(m.group(2))}",
        out,
    )
    # ^BQa,b,c (magnification c clamped to 1..10)
    out = re.sub(
        r"(\^BQ[N]),([12]),(\d+)",
        lambda m: f"{m.group(1)},{m.group(2)},{min(10, max(1, round(int(m.group(3)) * ratio)))}",
        out,
    )
    return out


def run_self_test() -> int:
    checks = 0

    # 1. Verify JSON & CSV dimension datasets exist and match mathematically
    dim_json = json.loads((DATA_DIR / "zebra-dpi-label-dimensions.json").read_text(encoding="utf-8"))
    with (DATA_DIR / "zebra-dpi-label-dimensions.csv").open(encoding="utf-8") as f:
        dim_csv = list(csv.DictReader(f))
    assert len(dim_json["label_formats"]) == len(dim_csv) == 11, "Format row count mismatch"
    checks += 1

    for jrow, crow in zip(dim_json["label_formats"], dim_csv):
        assert jrow["format_id"] == crow["format_id"]
        assert jrow["dots_203_dpi"]["width"] == round(jrow["width_in"] * 203) == int(crow["dots_203_w"])
        assert jrow["dots_203_dpi"]["height"] == round(jrow["height_in"] * 203) == int(crow["dots_203_h"])
        assert jrow["dots_300_dpi"]["width"] == round(jrow["width_in"] * 300) == int(crow["dots_300_w"])
        assert jrow["dots_300_dpi"]["height"] == round(jrow["height_in"] * 300) == int(crow["dots_300_h"])
        assert jrow["dots_600_dpi"]["width"] == round(jrow["width_in"] * 600) == int(crow["dots_600_w"])
        assert jrow["dots_600_dpi"]["height"] == round(jrow["height_in"] * 600) == int(crow["dots_600_h"])
        checks += 6

    # 2. Verify Avery 5160 exact Letter geometry
    av = dim_json["avery_5160_30up_letter_geometry"]
    total_w = av["margins_in"]["left"] + av["grid"]["columns"] * av["label_in"]["width"] + (av["grid"]["columns"] - 1) * av["gutter_in"]["horizontal"] + av["margins_in"]["right"]
    total_h = av["margins_in"]["top"] + av["grid"]["rows"] * av["label_in"]["height"] + av["margins_in"]["bottom"]
    assert abs(total_w - 8.5) < 1e-9, f"Avery 5160 width sum mismatch: {total_w}"
    assert abs(total_h - 11.0) < 1e-9, f"Avery 5160 height sum mismatch: {total_h}"
    checks += 2

    # 3. Verify 22 core ZPL II commands
    zpl_ref = json.loads((DATA_DIR / "zpl2-command-reference.json").read_text(encoding="utf-8"))
    required_cmds = {"^XA", "^XZ", "^FO", "^FT", "^PW", "^LL", "^A0", "^CF", "^FD", "^FS", "^GB", "^GC", "^FR", "^FB", "^BY", "^BC", "^B3", "^BE", "^BU", "^BQ", "^GFA", "^PQ"}
    present_cmds = {c["command"] for c in zpl_ref["commands"]}
    assert required_cmds == present_cmds, f"Missing ZPL commands: {required_cmds - present_cmds}"
    checks += len(required_cmds)

    # 4. Verify GS1 check digits and Code 128 module fit checks
    assert validate_gs1_number("006141411234567890", 18)
    assert validate_gs1_number("10614141000422", 14)
    assert not validate_gs1_number("006141411234567899", 18)
    checks += 3

    fba_203 = barcode_fit_check("X003K9P2L7", 2.25, 203, 2, subset="B")
    assert fba_203["modules"] == 145 and fba_203["bars_width_dots"] == 290 and fba_203["passes_all"]
    fba_300_bad = barcode_fit_check("X003K9P2L7", 2.25, 300, 2, subset="B")
    assert not fba_300_bad["passes_x_dimension"]
    fba_300_ok = barcode_fit_check("X003K9P2L7", 2.25, 300, 3, subset="B")
    assert fba_300_ok["passes_all"]
    sscc_203 = barcode_fit_check("00006141411234567890", 4.0, 203, 4, subset="C", has_fnc1=True, min_quiet_in=0.197, min_x_mil=19.5)
    assert sscc_203["modules"] == 156 and sscc_203["bars_width_dots"] == 624 and sscc_203["passes_all"]
    sscc_300_bad = barcode_fit_check("00006141411234567890", 4.0, 300, 5, subset="C", has_fnc1=True, min_quiet_in=0.197, min_x_mil=19.5)
    assert not sscc_300_bad["passes_x_dimension"]
    sscc_300_ok = barcode_fit_check("00006141411234567890", 4.0, 300, 6, subset="C", has_fnc1=True, min_quiet_in=0.197, min_x_mil=19.5)
    assert sscc_300_ok["passes_all"]
    checks += 6

    # 5. Verify all 4 example .zpl files
    expected_examples = [
        "ups-4x6-shipping.zpl",
        "amazon-fba-fnsku-225x125.zpl",
        "gs1-128-pallet-4x6.zpl",
        "qr-asset-2x1.zpl",
    ]
    for name in expected_examples:
        txt = (EXAMPLES_DIR / name).read_text(encoding="utf-8")
        assert txt.strip().startswith("^XA") and txt.strip().endswith("^XZ"), f"Invalid ^XA/^XZ framing in {name}"
        assert "^PW" in txt and "^LL" in txt, f"Missing ^PW/^LL in {name}"
        checks += 2

    # Check SSCC-18 inside gs1-128-pallet-4x6.zpl uses FNC1 (>8) and valid check digit
    pallet_txt = (EXAMPLES_DIR / "gs1-128-pallet-4x6.zpl").read_text(encoding="utf-8")
    m = re.search(r"\^FD>;>800(\d{18})\^FS", pallet_txt)
    assert m and validate_gs1_number(m.group(1), 18), "Invalid SSCC-18 in gs1-128-pallet-4x6.zpl"
    checks += 1

    # Check DPI scaling preserves GS1 pallet X-dim floor (^BY4 @ 203 -> ^BY6 @ 300 via ceil)
    scaled_pallet = scale_zpl(pallet_txt, 203, 300)
    assert "^PW1200" in scaled_pallet and "^LL1800" in scaled_pallet and "^BY6,3," in scaled_pallet
    checks += 1

    print(f"SELF-TEST PASSED: {checks}/{checks} assertions verified.")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="ZPL II, GS1-128, and Amazon FBA thermal label spec validator & DPI scaler.")
    parser.add_argument("--self-test", action="store_true", help="Validate all JSON/CSV tables, GS1 check digits, and example ZPL files.")
    parser.add_argument("--check-sscc", metavar="DIGITS", help="Validate an 18-digit SSCC or compute check digit for a 17-digit base.")
    parser.add_argument("--fit-check", nargs=5, metavar=("PAYLOAD", "WIDTH_IN", "DPI", "BY_DOTS", "SUBSET"), help="Check Code 128 fit & quiet zone.")
    parser.add_argument("--scale-zpl", nargs=3, metavar=("ZPL_FILE", "FROM_DPI", "TO_DPI"), help="Scale ZPL coordinates between 203, 300, and 600 DPI.")
    args = parser.parse_args()

    if args.self_test:
        return run_self_test()
    if args.check_sscc:
        s = args.check_sscc.strip()
        if len(s) == 17:
            cd = gs1_check_digit(s)
            print(json.dumps({"base_17": s, "check_digit": cd, "sscc_18": s + cd}, indent=2))
            return 0
        if len(s) == 18:
            print(json.dumps({"sscc_18": s, "valid": validate_gs1_number(s, 18), "expected_check_digit": gs1_check_digit(s[:-1])}, indent=2))
            return 0
        print("Error: supply 17 digits (to compute check digit) or 18 digits (to validate).", file=sys.stderr)
        return 1
    if args.fit_check:
        payload, width_in, dpi, by_dots, subset = args.fit_check
        res = barcode_fit_check(payload, float(width_in), int(dpi), int(by_dots), subset=subset)
        print(json.dumps(res, indent=2))
        return 0 if res["passes_all"] else 2
    if args.scale_zpl:
        path, f_dpi, t_dpi = args.scale_zpl
        txt = Path(path).read_text(encoding="utf-8")
        print(scale_zpl(txt, int(f_dpi), int(t_dpi)))
        return 0

    parser.print_help()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
