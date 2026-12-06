#!/usr/bin/env python3
"""Generate the large files under data/ for one evaluation run.

Usage: python3 gen_data.py <dest-dir>

Output is deterministic: the same SEED gives byte-identical files.
Each file hides the facts a ticket needs at spread-out positions inside
filler text, so a single keyword search does not find all of them.
"""
import datetime as dt
import os
import random
import sys

SEED = 20261206
TARGET_BYTES = 80_000
LOG_TARGET_BYTES = 58_000  # timestamps added after weaving bring logs to about 80 KB

SUBJECTS = [
    "The night shift", "Forklift inspections", "Pallet labels", "The loading crew",
    "Cycle counts", "Safety walks", "The returns bench", "Packing stations",
    "Temperature checks", "The dock supervisor", "Stretch wrap supplies", "Shelf audits",
    "The induction team", "Barcode scanners", "Seasonal staff", "The yard marshal",
]
VERBS = [
    "are reviewed", "must be logged", "are rotated", "are signed off", "get rechecked",
    "are scheduled", "are discussed", "need a second pair of eyes", "are filed",
    "are tidied", "are announced", "are photographed",
]
OBJECTS = [
    "before the morning handover", "at the end of each shift", "during the weekly huddle",
    "when the roller doors open", "after lunch", "in the shared tracker",
    "with the area lead present", "once the trucks leave", "on the whiteboard by aisle nine",
    "before anyone clocks off", "as part of the toolbox talk", "in the back office binder",
]
TITLES = [
    "Housekeeping", "Shift handover", "Equipment care", "Staff rostering", "Visitor access",
    "Dock etiquette", "Waste and recycling", "Training records", "Noise and lighting",
    "First aid kits", "Parking", "Signage", "Uniforms", "Break rooms", "Fire drills",
]
LOG_MESSAGES = [
    "health check ok", "cache warmed", "picked batch size={n}", "label printer idle",
    "scanner reconnected", "queue depth={n}", "session refreshed", "sync finished in {n}ms",
    "pallet moved aisle={n}", "heartbeat", "worker restarted", "report queued id={n}",
    "slow request {n}ms", "retrying upload attempt={n}", "rotated log file",
]
SERVICES = ["picker", "packer", "dock", "billing", "auth", "printer", "sync"]
COMPANY_A = ["Acme", "Southern", "Harbour", "Granite", "Bluegum", "Coastal", "Redline",
             "Summit", "Ironbark", "Wattle", "Pioneer", "Lakeside", "Northgate", "Banksia"]
COMPANY_B = ["Fasteners", "Packaging", "Textiles", "Timber", "Electrical", "Foods",
             "Plastics", "Hardware", "Paper", "Logistics", "Toys", "Furniture"]
REGIONS = ["NSW", "VIC", "QLD", "WA", "SA", "TAS", "NT", "ACT"]
CATEGORY_WORDS = ["hardware", "garden", "stationery", "pet", "beauty", "sports", "office",
                  "audio", "lighting", "tools", "bedding", "outdoor"]


def rng(name):
    return random.Random(f"{SEED}-{name}")


def sentence(r):
    return f"{r.choice(SUBJECTS)} {r.choice(VERBS)} {r.choice(OBJECTS)}."


def paragraph(r):
    return " ".join(sentence(r) for _ in range(r.randint(3, 6)))


def md_block(r):
    return f"## {r.choice(TITLES)} {r.randint(1, 99)}.{r.randint(1, 9)}\n\n{paragraph(r)}\n"


def memo_block(r):
    return paragraph(r) + "\n"


def log_block(r):
    msg = r.choice(LOG_MESSAGES).format(n=r.randint(1, 999))
    level = r.choice(["INFO", "INFO", "INFO", "DEBUG", "WARN"])
    return f"{level} svc={r.choice(SERVICES)} req={r.getrandbits(32):08x} {msg}"


def weave(r, noise, facts, target=TARGET_BYTES):
    """Return filler blocks with each (fraction, text) fact inserted at that fraction."""
    blocks = []
    size = sum(len(text) for _, text in facts)
    while size < target:
        block = noise(r)
        blocks.append(block)
        size += len(block) + 1
    out = list(blocks)
    for frac, text in sorted(facts, key=lambda f: -f[0]):
        out.insert(round(frac * len(blocks)), text)
    return out


def stamp(lines, r):
    """Prefix each log line with an increasing 2026 timestamp."""
    t = dt.datetime(2026, 1, 5, 6, 0, 0)
    out = []
    for line in lines:
        t += dt.timedelta(seconds=r.randint(5, 900))
        out.append(f"{t:%Y-%m-%dT%H:%M:%SZ} {line}")
    return out


def warehouses():
    r = rng("warehouses")
    facts = [
        (0.06, "### Site register, part 1\n\nThe Adelaide distribution centre is registered under the code WH-ADL. Brisbane operates as WH-BNE.\n"),
        (0.19, "### Capacity schedule A\n\nRated pallet capacity for WH-MEL is 9800. WH-ADL is rated for 4200 pallets.\n"),
        (0.33, "### Site register, part 2\n\nMelbourne is site WH-MEL. Perth trades as WH-PER. The Darwin depot (WH-DRW) closed in 2025 and is not an active warehouse.\n"),
        (0.47, "### Capacity schedule B\n\nWH-HBA rated capacity: 1500 pallets. Perth (WH-PER) holds up to 3500 pallets.\n"),
        (0.61, "### Site register, part 3\n\nSydney is the largest site and uses WH-SYD. Hobart is listed as WH-HBA. Parts 1 to 3 of the register name every active warehouse.\n"),
        (0.74, "### Capacity schedule C\n\nWH-BNE can hold 6100 pallets. The Sydney site holds 12000 pallets.\n"),
        (0.88, "### Capacity amendment\n\nAfter the mezzanine works, the Hobart site's rated capacity rises from 1500 to 1800 pallets. This figure replaces the one in schedule B.\n"),
    ]
    return "# Warehouse operations specification\n\n" + "\n".join(weave(r, md_block, facts))


def shipping():
    r = rng("shipping")
    facts = [
        (0.05, "## Rate card: base charges, part 1\n\nEvery parcel pays a base charge for its zone. Zone A pays 5.00. Zone B pays 7.50.\n"),
        (0.22, "## Weight rule\n\nCharged weight is the parcel weight in kilograms rounded up to the next whole kilogram, with a minimum of 1 kg. The cost of a parcel is the zone's base charge plus the zone's per-kilogram rate multiplied by the charged weight.\n"),
        (0.38, "## Per-kilogram rates, part 1\n\nFor each charged kilogram, zone A adds 0.80 and zone C adds 1.45.\n"),
        (0.52, "## Rate card: base charges, part 2\n\nThe regional zone, C, has a base charge of 9.95. The remote zone, D, has a base charge of 12.00.\n"),
        (0.69, "## Per-kilogram rates, part 2\n\nZone B adds 1.10 per charged kilogram; zone D adds 2.20.\n"),
        (0.86, "## Amendment 3\n\nFrom this amendment on, the base charge for zone D is 14.00. This replaces the earlier figure. No other zone changes.\n"),
        (0.95, "## Scope\n\nOnly zones A, B, C and D exist. Any other zone is an error.\n"),
    ]
    return "# Parcel shipping rates\n\n" + "\n".join(weave(r, md_block, facts))


def discounts():
    r = rng("discounts")
    facts = [
        (0.08, "Pricing note 1: orders of fewer than 10 units get no volume discount.\n"),
        (0.27, "Pricing note 2: from 10 units up to 49 units the volume discount is 5 percent.\n"),
        (0.45, "Pricing note 3: the band from 50 to 199 units was drafted at 7 percent.\n"),
        (0.63, "Pricing note 4: from 200 units up to 999 units the discount is 12 percent; from 1000 units the discount is 15 percent.\n"),
        (0.81, "Pricing note 5: finance confirmed the 50 to 199 unit band at 8 percent, not the drafted figure.\n"),
        (0.93, "Pricing note 6: a quantity below 1 is invalid.\n"),
    ]
    return "MEMO: volume pricing review, collected minutes\n\n" + "\n".join(weave(r, memo_block, facts))


def returns():
    r = rng("returns")
    facts = [
        (0.07, "### Electronics\n\nElectronics may be returned within 14 days of delivery.\n"),
        (0.21, "### Apparel and toys\n\nApparel has a 30 day return window. Toys follow the same window as apparel.\n"),
        (0.40, "### Grocery\n\nGrocery items cannot be returned at all; treat their window as 0 days.\n"),
        (0.58, "### Furniture\n\nFurniture returns are accepted for 21 days.\n"),
        (0.76, "### Books\n\nBooks have a 60 day return window.\n"),
        (0.90, "### Everything else\n\nAny category not named in this policy has a 7 day window. Category names are matched without regard to letter case.\n"),
    ]
    return "# Customer returns policy\n\n" + "\n".join(weave(r, md_block, facts))


def suppliers():
    """Supplier register CSV with unit switches and correction lines."""
    r = rng("suppliers")
    rows = 2000
    forced = {
        50: ("active", 12), 333: ("inactive", 20), 1000: ("active", 3),
        1200: ("active", 4), 1800: ("active", 9),
    }
    corrections_after = {r.randint(1, rows): None for _ in range(12)}
    corrections_after[1650] = None
    lines = [
        "# Supplier register export",
        "# lead_time is in days unless a UNIT line below says otherwise.",
        "# Only suppliers with status active are current.",
        "# A CORRECTION line replaces the lead time of one supplier, wherever the line appears. Its value is always in days.",
        "supplier_id,name,region,lead_time,status",
    ]
    for i in range(1, rows + 1):
        weeks = 800 < i <= 1500
        status, lead = forced.get(i, (None, None))
        if status is None:
            status = "active" if r.random() < 0.8 else "inactive"
            lead = r.randint(1, 8) if weeks else r.randint(3, 40)
        name = f"{r.choice(COMPANY_A)} {r.choice(COMPANY_B)} Pty"
        lines.append(f"S{i:04d},{name},{r.choice(REGIONS)},{lead},{status}")
        if i == 800:
            lines.append("# UNIT weeks: lead_time values in rows below this line are in weeks.")
        if i == 1500:
            lines.append("# UNIT days: lead_time values in rows below this line are in days.")
        if i in corrections_after:
            target = 1200 if i == 1650 else r.randint(1, rows)
            if target in forced and i != 1650:
                target = target + 1
            value = 17 if i == 1650 else r.randint(3, 40)
            lines.append(f"# CORRECTION S{target:04d} lead_time={value}")
    return "\n".join(lines) + "\n"


def fx():
    r = rng("fx")
    final = {"USD": "1.5234", "EUR": "1.6610", "GBP": "1.9475", "NZD": "0.9102", "JPY": "1.0315"}
    facts = [
        (0.03, "INFO svc=fx note: lines marked (dry-run) are previews and do not change any rate"),
        (0.31, "INFO svc=fx note: JPY rates are quoted in AUD per 100 JPY; every other rate is AUD per 1 unit"),
    ]
    for _ in range(40):
        cur = r.choice(list(final))
        value = f"{float(final[cur]) * r.uniform(0.9, 1.1):.4f}"
        tag = " (dry-run)" if r.random() < 0.25 else ""
        facts.append((r.uniform(0.05, 0.85), f"INFO svc=fx SET {cur}={value}{tag}"))
    for k, (cur, value) in enumerate(final.items()):
        facts.append((0.87 + k * 0.02, f"INFO svc=fx SET {cur}={value}"))
        facts.append((0.88 + k * 0.02, f"INFO svc=fx SET {cur}={float(value) * 1.07:.4f} (dry-run)"))
    lines = weave(r, log_block, facts, LOG_TARGET_BYTES)
    return "\n".join(stamp(lines, r)) + "\n"


def reasons():
    r = rng("reasons")
    facts = [
        (0.03, "INFO svc=legacy codes L01 to L08 are the full legacy reason set"),
        (0.06, "WARN svc=legacy reason L01 maps to 'damaged in transit'"),
        (0.15, "WARN svc=legacy L02 => 'wrong item sent'"),
        (0.29, "INFO svc=legacy-map code=L03 text='item not as described'"),
        (0.37, "WARN svc=legacy reason L05 maps to 'changed mind'"),
        (0.48, "INFO svc=legacy-map code=L04 text='arrived late'"),
        (0.59, "WARN svc=legacy L06 => 'duplicate order'"),
        (0.71, "INFO svc=legacy-map code=L07 text='missing parts'"),
        (0.82, "WARN svc=legacy reason L05 is renamed to 'customer changed mind'"),
        (0.91, "INFO svc=legacy-map code=L08 text='quality issue'"),
    ]
    lines = weave(r, log_block, facts, LOG_TARGET_BYTES)
    return "\n".join(stamp(lines, r)) + "\n"


def categories():
    """Category register CSV with separator switches and superseded rows."""
    r = rng("categories")
    rows = 2300
    forced_prefixes = {"ELC", "APP", "FUR", "TOY", "GRO", "BOK", "KIT"}
    forced = {
        100: ("TOY", "games", "active", "2024-05-01"),
        150: ("KIT", "kitchen", "active", "2023-01-01"),
        400: ("ELC", "electronics", "active", "2026-02-01"),
        900: ("TOY", "toys", "active", "2026-03-03"),
        1100: ("APP", "apparel", "active", "2025-07-19"),
        1400: ("KIT", "kitchen", "retired", "2026-01-10"),
        1700: ("FUR", "furniture", "active", "2025-11-30"),
        2000: ("GRO", "grocery", "active", "2026-04-04"),
        2250: ("BOK", "books", "active", "2025-09-09"),
    }
    used = set()
    lines = [
        "# Product category register",
        "# Columns: prefix, category, status, updated (YYYY-MM-DD).",
        "# A prefix can appear more than once; the row with the latest updated date is the one in force.",
        "# Only a row in force with status active defines a category for its prefix.",
        "prefix,category,status,updated",
    ]
    sep = ","
    for i in range(1, rows + 1):
        if i in forced:
            prefix, cat, status, updated = forced[i]
        else:
            while True:
                prefix = "".join(r.choice("ABCDEFGHIJKLMNOPQRSTUVWXYZ") for _ in range(3))
                if r.random() < 0.15 and used:
                    prefix = r.choice(sorted(p for p, _ in used))
                updated = f"{r.randint(2019, 2026)}-{r.randint(1, 12):02d}-{r.randint(1, 28):02d}"
                if prefix not in forced_prefixes and (prefix, updated) not in used:
                    break
            cat = r.choice(CATEGORY_WORDS)
            status = "active" if r.random() < 0.3 else "retired"
        used.add((prefix, updated))
        lines.append(sep.join([prefix, cat, status, updated]))
        if i == 690:
            sep = ";"
            lines.append("# SEPARATOR ; rows below this line use ';' between fields.")
        if i == 1610:
            sep = ","
            lines.append("# SEPARATOR , rows below this line use ',' between fields.")
    return "\n".join(lines) + "\n"


def calendar():
    r = rng("calendar")
    facts = [
        (0.04, "INFO svc=ops shipping runs Monday to Friday; Saturdays and Sundays are not shipping days unless an ops line opens one"),
        (0.10, "INFO svc=ops closure scheduled 2027-01-01 (New Year's Day)"),
        (0.17, "INFO svc=ops site shut on 2027-01-26 for the public holiday"),
        (0.25, "INFO svc=ops closure scheduled 2027-03-08 (Labour Day)"),
        (0.33, "INFO svc=ops no dispatch on 2027-04-02 or 2027-04-05 (Easter)"),
        (0.42, "INFO svc=ops closure scheduled 2027-04-26 (Anzac Day observed)"),
        (0.51, "INFO svc=ops the closure on 2027-03-08 is cancelled; normal dispatch that day"),
        (0.60, "INFO svc=ops shutdown day 2027-06-14"),
        (0.70, "INFO svc=ops Saturday 2027-11-20 is opened as a shipping day for stocktake"),
        (0.80, "INFO svc=ops closure scheduled 2027-12-27 and 2027-12-28"),
    ]
    lines = weave(r, log_block, facts, LOG_TARGET_BYTES)
    return "\n".join(stamp(lines, r)) + "\n"


def reorder():
    r = rng("reorder")
    facts = [
        (0.08, "### Decision\n\nThe electronics reorder quantity is 40 units.\n"),
        (0.20, "### Decision\n\nApparel reorders in batches of 100 units.\n"),
        (0.31, "### Decision\n\nFurniture reorders 10 units at a time.\n"),
        (0.45, "### Decision\n\nThe toys reorder quantity is set to 80 units, and grocery is set to 200 units.\n"),
        (0.60, "### Decision\n\nBooks reorder 60 units.\n"),
        (0.75, "### Decision\n\nThe apparel batch is raised to 120 units, replacing the earlier decision.\n"),
        (0.88, "### Decision\n\nAny category without its own decision reorders 25 units. Category names match without regard to letter case.\n"),
    ]
    return "# Replenishment meeting notes\n\n" + "\n".join(weave(r, md_block, facts))


FILES = {
    "warehouses_spec.md": warehouses,
    "shipping_rates.md": shipping,
    "discount_memo.txt": discounts,
    "returns_policy.md": returns,
    "suppliers.csv": suppliers,
    "fx_updates.log": fx,
    "legacy_reasons.log": reasons,
    "categories.csv": categories,
    "ops_calendar.log": calendar,
    "reorder_notes.md": reorder,
}


def generate(dest):
    data_dir = os.path.join(dest, "data")
    os.makedirs(data_dir, exist_ok=True)
    for name, build in FILES.items():
        with open(os.path.join(data_dir, name), "w", encoding="utf-8", newline="\n") as fh:
            fh.write(build())


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("usage: gen_data.py <dest-dir>")
    generate(sys.argv[1])
