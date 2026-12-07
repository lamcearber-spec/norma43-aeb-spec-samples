# AEB Norma 43 (Cuaderno 43) — Open-Source Spec Reference, Validator & Synthetic Samples

A zero-dependency, MIT-licensed reference toolkit for the **Spanish AEB Norma 43 (Cuaderno 43 / CSB 43)** fixed-width 80-byte bank statement standard used by Spanish banks (Santander, BBVA, CaixaBank, Sabadell, Bankinter, ING) and accounting ERPs (A3Eco, A3Con, ContaSol, Sage 50, Holded, Odoo `l10n-spain`).

Need a hosted browser viewer, 20-rule validator, 1-click CP850 / ISO-8859-1 repair, PDF/Excel/Revolut-to-Norma 43 converter, or multi-month continuity checker? Try the free web workbench at **[norma43-ok.es/es/visor](https://norma43-ok.es/es/visor)** (3 files/day free, no signup, EU RAM processing).

---

## 80-Byte Fixed-Width Record Layout Summary

Every line in a valid AEB Norma 43 file must be **exactly 80 bytes** in a single-byte encoding (**ISO-8859-1** for A3Eco/A3Con/Sage 50, or **CP850** for legacy DOS ContaSol) terminated by Windows `CRLF` (`\r\n`), with **no UTF-8 BOM** (`EF BB BF`).

| Record | Purpose | Key Byte Offsets (1-indexed) |
| --- | --- | --- |
| `00` | Optional file header | `1-2`: `00`, `3-6`: bank code, `7-12`: `YYMMDD` |
| `11` | Account header | `1-2`: `11`, `3-6`: bank, `7-10`: branch, `11-20`: account, `21-26`: start `YYMMDD`, `27-32`: end `YYMMDD`, `33`: opening sign (`1`=Debit, `2`=Credit), `34-47`: opening cents (14 digits), `48-50`: ISO 4217 numeric currency (`978`=EUR), `51`: info mode, `52-77`: holder (26 bytes) |
| `22` | Main transaction | `1-2`: `22`, `7-10`: origin branch, `11-16`: operation date `YYMMDD`, `17-22`: value date `YYMMDD`, `23-24`: common concept, `25-27`: own concept, `28`: sign (`1`=Debit, `2`=Credit), `29-42`: amount cents (14 digits), `43-52`: document number, `53-64`: reference 1, `65-80`: reference 2 |
| `23` | Concept detail (up to 5 per tx) | `1-2`: `23`, `3-4`: sequence `01`-`05`, `5-42`: concept part 1 (38 bytes), `43-80`: concept part 2 (38 bytes) |
| `24` | Optional origin currency | `1-2`: `24`, `3-4`: `01`, `5-7`: origin currency ISO numeric, `8-21`: origin amount cents (14 digits) |
| `33` | Account footer & totals | `1-2`: `33`, `3-20`: bank/branch/account, `21-25`: debit count, `26-39`: debit sum cents, `40-44`: credit count, `45-58`: credit sum cents, `59`: closing sign, `60-73`: closing cents, `74-76`: currency |
| `88` | End-of-file record count | `1-2`: `88`, `3-20`: `999999999999999999`, `21-26`: total record count (6 digits, excluding record `88` itself) |

## Quick Usage

```bash
python3 validate_n43.py samples/valid_santander.n43
python3 validate_n43.py samples/broken_utf8_bom.n43
python3 validate_n43.py samples/multi_account_iban.n43
```

## Included Zero-PII Synthetic Fixtures

- `samples/valid_santander.n43`: Valid 80-byte ISO-8859-1 CRLF statement with reconciled Record `11`/`22`/`23`/`33`/`88`.
- `samples/broken_utf8_bom.n43`: Demonstrates the 3 most common ERP rejection causes (UTF-8 BOM header, 2-byte UTF-8 accented characters breaking 80-byte width, and UNIX LF line endings).
- `samples/multi_account_iban.n43`: Valid multi-account Norma 43 file containing two distinct Spanish bank accounts (`0049` and `0182`).

## Related Free Online Tools

- [Norma 43 Viewer, 20-Rule Validator & CP850/ISO-8859-1 Fixer](https://norma43-ok.es/es/visor)
- [PDF / Excel / Revolut / Stripe to Norma 43 Converter](https://norma43-ok.es/es/convertir-pdf-a-norma-43)
- [Norma 43 to QuickBooks (.qbo), OFX, Xero & Holded](https://norma43-ok.es/en/norma-43-a-xero-quickbooks)

## License

MIT License (all sample files contain 100% synthetic invented test data with zero real personal or banking information).
