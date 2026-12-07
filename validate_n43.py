#!/usr/bin/env python3
"""Zero-dependency AEB Norma 43 (Cuaderno 43) structural & balance validator.

Checks:
- UTF-8 BOM absence
- Exact 80-byte record width
- Windows CRLF line endings
- Record 11 / 22 / 33 balance reconciliation (opening + credits - debits == closing)
- Record 33 debit/credit counts and totals
- Record 88 exact total record count

Hosted browser validator, CP850 repair & PDF/Excel converter: https://norma43-ok.es/es/visor
"""

from __future__ import annotations

import sys
from pathlib import Path


def _signed_cents(sign: str, raw_digits: str) -> int:
    val = int(raw_digits)
    return val if sign == "2" else -val


def validate_n43_file(path: Path) -> list[str]:
    raw = path.read_bytes()
    errors: list[str] = []

    if raw.startswith(b"\xef\xbb\xbf"):
        errors.append("UTF8_BOM: File starts with UTF-8 BOM (EF BB BF); remove BOM before ERP import.")
        raw = raw[3:]

    if b"\n" in raw and b"\r\n" not in raw:
        errors.append("EOL_LF: File uses UNIX LF line endings instead of AEB Windows CRLF (\\r\\n).")

    lines = raw.splitlines()
    if not lines:
        return ["EMPTY_FILE: No records found."]

    rec_88_seen = False
    open_cents = 0
    deb_cnt = deb_sum = cred_cnt = cred_sum = 0
    in_account = False

    for idx, line in enumerate(lines, start=1):
        if len(line) != 80:
            errors.append(f"LINE_{idx}_LEN: Expected 80 bytes, got {len(line)} bytes.")
            if len(line) < 2:
                continue
        code = line[:2].decode("ascii", errors="replace")
        if code == "11" and len(line) >= 50:
            in_account = True
            open_cents = _signed_cents(chr(line[32]), line[33:47].decode("ascii"))
            deb_cnt = deb_sum = cred_cnt = cred_sum = 0
        elif code == "22" and in_account and len(line) >= 42:
            sign = chr(line[27])
            amt = int(line[28:42].decode("ascii"))
            if sign == "1":
                deb_cnt += 1
                deb_sum += amt
            elif sign == "2":
                cred_cnt += 1
                cred_sum += amt
        elif code == "33" and in_account and len(line) >= 73:
            decl_dc = int(line[20:25].decode("ascii"))
            decl_ds = int(line[25:39].decode("ascii"))
            decl_cc = int(line[39:44].decode("ascii"))
            decl_cs = int(line[44:58].decode("ascii"))
            close_cents = _signed_cents(chr(line[58]), line[59:73].decode("ascii"))
            expected = open_cents + cred_sum - deb_sum
            if (decl_dc, decl_ds, decl_cc, decl_cs) != (deb_cnt, deb_sum, cred_cnt, cred_sum):
                errors.append(f"LINE_{idx}_REC33_TOTALS: Declared totals do not match Record 22 movements.")
            if close_cents != expected:
                errors.append(
                    f"LINE_{idx}_BALANCE_MISMATCH: Expected closing {expected / 100:.2f}, declared {close_cents / 100:.2f}."
                )
            in_account = False
        elif code == "88" and len(line) >= 26:
            rec_88_seen = True
            declared_total = int(line[20:26].decode("ascii"))
            actual_total = idx - 1
            if declared_total != actual_total:
                errors.append(f"LINE_{idx}_REC88_COUNT: Declared {declared_total} records, found {actual_total}.")

    if not rec_88_seen:
        errors.append("MISSING_REC88: Missing end-of-file Record 88.")
    return errors


def main(argv: list[str]) -> int:
    if len(argv) < 2:
        print("Usage: python3 validate_n43.py <file.n43>")
        return 2
    path = Path(argv[1])
    errs = validate_n43_file(path)
    if not errs:
        print(f"OK: {path.name} is valid 80-byte AEB Norma 43.")
        return 0
    print(f"INVALID: {path.name} ({len(errs)} issue(s)):")
    for e in errs:
        print(f"  - {e}")
    return 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
