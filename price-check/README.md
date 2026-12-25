# Supplier price check

Compare a store export with a supplier file before approving an update. The report flags new, missing and changed products. Missing rows require manual review. Nothing is uploaded or written to the store.

Run from this folder with Python 3.10+ (standard library only). On Windows replace python3 with py -3.

    python3 check.py before.csv after.csv report.csv
    python3 -m unittest -v

[Expected result](example.csv) · [Store](before.csv) · [Supplier](after.csv)

The demo changes SKU 001 from 10 to 11 and its stock from 3 to 0. SKU 003 disappears and 004 is new. SKU 002 is unchanged and omitted.

Input is UTF-8 CSV with exact headers sku,price,stock in this order, comma separator, decimal point, nonnegative prices in the same currency and nonnegative integer stock. Import SKU as text in spreadsheets to preserve leading zeroes. Keys are case-sensitive after trimming. Duplicate or blank keys, formula-like prefixes and invalid numeric values stop processing. Use a fresh output path each time. This sample reads both files into memory and expects a single supplier format.
