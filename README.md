# ZPL II, GS1-128 & Amazon FBA Thermal Label Specifications Dataset (2026)

Open, MIT-licensed engineering reference tables, ZPL II sample templates, and a zero-dependency Python 3 validator for warehouse shipping labels, Amazon FBA FNSKU barcodes, and GS1-128 SSCC-18 pallet labels across **203 DPI (`8 dpmm`)**, **300 DPI (`12 dpmm`)**, and **600 DPI (`24 dpmm`)** Zebra-compatible thermal printers.

- **Interactive Browser-Local ZPL Viewer & FBA 30-Up Sheet Tool (Zero Server Upload):** [TradeProfit Studio — ZPL Label Workbench](https://tradeprofit.windseed.app/tools/zpl-label-workbench)
- **Cross-Border Margin, Tariff & Logistics Suite:** [TradeProfit Studio](https://tradeprofit.windseed.app/)
- **License:** MIT (free for commercial WMS, 3PL, ERP, e-commerce prep, and developer documentation use)

---

## Repository Contents

| Path | Format | Description |
| :--- | :---: | :--- |
| `data/zebra-dpi-label-dimensions.json` | JSON | Exact dot dimensions at 203/300/600 DPI and 8/12/24 dpmm for 11 thermal & sheet formats, plus printhead X-dimension pitch tables and exact Avery 5160 30-up US Letter geometry. |
| `data/zebra-dpi-label-dimensions.csv` | CSV | Flat spreadsheet export of all 11 standard shipping, carton, FBA, and Avery 5160 label formats. |
| `data/zpl2-command-reference.json` | JSON | Structured reference of 22 core ZPL II commands (`^XA` through `^PQ`) including syntax, parameter bounds, DPI dependency flags, examples, and production pitfalls. |
| `data/fba-fnsku-and-gs1-barcode-specs.json` | JSON | Amazon FBA FNSKU barcode & quiet-zone rules, ISO/IEC 15417 Code 128 module math, 2026 cost-per-1,000-labels benchmarks, GS1-128 SSCC-18 AI `(00)` structure, and ANSI/ISO 15416 print grade thresholds. |
| `examples/ups-4x6-shipping.zpl` | ZPL II | 203 DPI (`812×1218`) synthetic 4×6 carrier-style commercial ground parcel label using `^FR` reverse header and Code 128 tracking barcode. |
| `examples/amazon-fba-fnsku-225x125.zpl` | ZPL II | 203 DPI (`457×254`) Amazon FBA FNSKU label with `0.41"` quiet zones, `^BY2` (`9.85 mil`), wrapped `^FB` title, and condition line. |
| `examples/gs1-128-pallet-4x6.zpl` | ZPL II | 203 DPI (`812×1218`) GS1-128 SSCC-18 pallet label with verified Mod-10 check digit (`006141411234567890`), FNC1 `>;>8` encoding, `^BY4` (`0.500 mm`), and 280-dot bar height. |
| `examples/qr-asset-2x1.zpl` | ZPL II | 203 DPI (`406×203`) warehouse bin & IT hardware QR asset tag using `^BQN,2,5` and `^FDMA,...^FS`. |
| `scripts/zpl_spec_validator.py` | Python 3 | Zero-dependency CLI that validates all dataset files (`--self-test`), computes/verifies GS1 Mod-10 check digits, checks Code 128 quiet-zone fit, and scales ZPL coordinates between 203, 300, and 600 DPI. |

---

## Quick Reference: Zebra Thermal Label Dimensions (203 / 300 / 600 DPI)

| Format | Physical Size | 203 DPI (`^PW×^LL`) | 300 DPI (`^PW×^LL`) | 600 DPI (`^PW×^LL`) | Safe `^BY` (203 / 300) |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **4×6 in Shipping** | `101.6 × 152.4 mm` | `812 × 1218` | `1200 × 1800` | `2400 × 3600` | `^BY2` / `^BY3` |
| **4×6 in GS1-128 Pallet** | `101.6 × 152.4 mm` | `812 × 1218` | `1200 × 1800` | `2400 × 3600` | `^BY4` / `^BY6` |
| **100×150 mm Metric A6** | `3.94 × 5.91 in` | `799 × 1199` (`800×1200` @ 8 dpmm) | `1181 × 1772` (`1200×1800` @ 12 dpmm) | `2362 × 3543` | `^BY2` / `^BY3` |
| **102×152 mm Metric 4×6** | `4.02 × 5.98 in` | `815 × 1215` (`816×1216` @ 8 dpmm) | `1205 × 1795` (`1224×1824` @ 12 dpmm) | `2409 × 3591` | `^BY2` / `^BY3` |
| **4×2 in Carton / Bin** | `101.6 × 50.8 mm` | `812 × 406` | `1200 × 600` | `2400 × 1200` | `^BY2` / `^BY3` |
| **2.25×1.25 in FBA FNSKU** | `57.15 × 31.75 mm` | `457 × 254` | `675 × 375` | `1350 × 750` | `^BY2` / `^BY3` |
| **2×1 in Compact FBA / QR** | `50.8 × 25.4 mm` | `406 × 203` | `600 × 300` | `1200 × 600` | `^BY2` / `^BY3` |
| **Avery 5160 Cell (30-Up)** | `2.625 × 1.0 in` | `533 × 203` | `788 × 300` | `1575 × 600` | Laser 600+ DPI PDF @ 100% |

### Avery 5160 30-Up US Letter Sheet Exact Geometry (`8.5 × 11.0 in`)

- **Grid:** `3 columns × 10 rows` (`30 labels / sheet`)
- **Label Cell:** `2.625 in × 1.000 in` (`189 pt × 72 pt` at 72 pt/in)
- **Margins:** Top `0.500 in` (`36 pt`), Bottom `0.500 in` (`36 pt`), Left `0.1875 in` (`13.5 pt`), Right `0.1875 in` (`13.5 pt`)
- **Horizontal Pitch & Gutter:** `2.750 in` pitch (`198 pt`), `0.125 in` gutter (`9 pt`) — exact sum `0.1875 + 3×2.625 + 2×0.125 + 0.1875 = 8.5000 in`
- **Vertical Pitch & Gap:** `1.000 in` pitch (`72 pt`), `0.000 in` gap — exact sum `0.500 + 10×1.000 + 0.500 = 11.0000 in`

---

## Why Naive 203 → 300 DPI Scaling Breaks Barcodes

Thermal barcodes are printed in integer printhead dot multiples (`^BYw`):

- **Amazon FBA FNSKU (`X003K9P2L7`, 10 chars = 145 Code 128 modules):**
  - At **203 DPI**, `^BY2` produces a **`9.85 mil` (`0.250 mm`)** X-dimension (`290 dots` = `1.43 in` wide), leaving `0.41 in` quiet zones on a `2.25×1.25 in` roll.
  - Sending the exact same ZPL to a **300 DPI** printer keeps `^BY2`, shrinking the X-dimension to **`6.67 mil` (`0.169 mm`)**—below the `10 mil` (`0.254 mm`) safe scan floor. Upgrading to `^BY3` restores **`10.00 mil` (`0.254 mm`)** (`435 dots` = `1.45 in`).
- **GS1-128 SSCC-18 Pallet Label (`(00) 006141411234567890`, 20 digits in Code 128C + FNC1 = 156 modules):**
  - GS1 General Specifications require a minimum **`0.495 mm` (`19.5 mil`)** X-dimension and **`32 mm` (`1.26 in`)** bar height on logistics labels.
  - At **203 DPI**, `^BY4` hits **`0.500 mm` (`19.70 mil`)** (`624 dots` wide; `94 dots` = `11.76 mm` quiet zone per side on 4×6 stock).
  - Multiplying `4 × (300/203) = 5.91` and rounding down or choosing `^BY5` at **300 DPI** yields only **`0.423 mm` (`16.67 mil`)**, failing GS1 pallet inspection. You **must** step up to **`^BY6`** (`0.508 mm` / `20.00 mil`).

---

## Python 3 Validator & DPI Scaler Usage

Requires Python 3.9+ with standard library only (zero third-party packages):

```bash
# Run full dataset, GS1 check-digit, quiet-zone, and example ZPL self-test
python3 scripts/zpl_spec_validator.py --self-test

# Compute GS1 Modulo-10 check digit for a 17-digit SSCC base
python3 scripts/zpl_spec_validator.py --check-sscc 00614141123456789

# Validate an 18-digit SSCC
python3 scripts/zpl_spec_validator.py --check-sscc 006141411234567890

# Check whether an FBA FNSKU fits a 2.25 in roll at 300 DPI with ^BY3
python3 scripts/zpl_spec_validator.py --fit-check X003K9P2L7 2.25 300 3 B

# Scale a 203 DPI ZPL label template cleanly to 300 DPI (protects ^BY X-dimension via ceil)
python3 scripts/zpl_spec_validator.py --scale-zpl examples/gs1-128-pallet-4x6.zpl 203 300
```

Want to preview ZPL code, inspect quiet zones, convert 203/300/600 DPI labels, or generate Avery 5160 30-up FBA PDF sheets directly in your browser without sending customer addresses or tracking numbers to a third-party server? Open the interactive [ZPL Label Workbench](https://tradeprofit.windseed.app/tools/zpl-label-workbench).

---

## Sources & Official References

All specifications, barcode rules, and dimensional thresholds in this dataset were cross-checked against official standards and carrier documentation:

1. **GS1 General Specifications (Official Standard Portal):** [https://ref.gs1.org/standards/genspecs/](https://ref.gs1.org/standards/genspecs/)
2. **GS1 Application Identifiers Registry (AI `00` SSCC-18, `01` GTIN-14, `10`, `17`, `37`, `420`):** [https://ref.gs1.org/ai/](https://ref.gs1.org/ai/)
3. **Amazon Seller Central — Use an Amazon Barcode (FNSKU) to Track Inventory:** [https://sellercentral.amazon.com/help/hub/reference/external/G200141490](https://sellercentral.amazon.com/help/hub/reference/external/G200141490)
4. **Amazon Seller Central — FBA Product Barcode & Labeling Requirements:** [https://sellercentral.amazon.com/help/hub/reference/external/G201100910](https://sellercentral.amazon.com/help/hub/reference/external/G201100910)
5. **Amazon Seller Central — FBA Packaging and Prep Requirements:** [https://sellercentral.amazon.com/help/hub/reference/external/G200141500](https://sellercentral.amazon.com/help/hub/reference/external/G200141500)
6. **USPS PostalPro — Intelligent Mail Package Barcode (IMpb) Specifications:** [https://postalpro.usps.com/shipping/impb](https://postalpro.usps.com/shipping/impb)
7. **UPS Official Label Guide (Thermal & Laser 4×6 Shipping Specifications, PDF):** [https://www.ups.com/assets/resources/webcontent/en_US/UPS_Label_Guide.pdf](https://www.ups.com/assets/resources/webcontent/en_US/UPS_Label_Guide.pdf)
8. **UPS Support — Print Shipping Labels (Thermal Printer Guidelines):** [https://www.ups.com/us/en/support/shipping-support/print-shipping-labels.page](https://www.ups.com/us/en/support/shipping-support/print-shipping-labels.page)
9. **Zebra Technologies Official Developer GitHub Organization:** [https://github.com/ZebraDevs](https://github.com/ZebraDevs)
10. **Zebra Support Community & ZPL II Knowledge Base:** [https://supportcommunity.zebra.com/s/](https://supportcommunity.zebra.com/s/)
11. **ISO/IEC 15417 — Information Technology — Code 128 Barcode Symbology Specification (iTeh Standards Catalog):** [https://standards.iteh.ai/catalog/standards/iso/780c17f7-5e1e-44ec-a6c9-3962e0871001/iso-iec-15417-2007](https://standards.iteh.ai/catalog/standards/iso/780c17f7-5e1e-44ec-a6c9-3962e0871001/iso-iec-15417-2007)
12. **ShipEngine Official Documentation — Carrier Shipping Label Formats (PDF / PNG / ZPL):** [https://www.shipengine.com/docs/labels/create-a-label/](https://www.shipengine.com/docs/labels/create-a-label/)

---

## More Open Datasets & WindSeed All-Access Pro

- **[2026 Verified 500 Paid Micro-SaaS Database](https://windseed.app/niche-database?from=gh-zpl-dataset)** — Live pricing tiers, billing models & backlink signals (25-row free preview + CSV/JSON).
- **[2026 Verified 300 Paid Chrome Extensions & iOS Apps](https://windseed.app/app-niches-database?from=gh-zpl-dataset)** — Paid extensions & US paid iOS apps with 60 under-4.2★ opportunity gaps.
- **[WindSeed All-Access Pro ($19/mo or $74.25/yr)](https://windseed.app/pricing?from=gh-zpl-dataset)** — Unlocks Pro exports across 128 local web tools plus both 2026 CSV databases ($12 one-time standalone each).
