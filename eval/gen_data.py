#!/usr/bin/env python3
"""Generate the large files under data/ for one evaluation run.

Usage: python3 gen_data.py <dest-dir>

Output is deterministic: the same SEED gives byte-identical files.

Each file hides the facts a ticket needs inside about 80 KB of filler. The
binding facts are hand-written sentences, each worded differently, and some
are amended, corrected or reverted further on. The filler includes many
distractor sentences that mention the same codes and plausible numbers in
non-binding framings (rejected proposals, withdrawn editions, competitors,
training examples). A search for a code or a number therefore returns many
lines, and only reading them tells which ones count.
"""
import datetime as dt
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gen_long  # noqa: E402

SEED = 20261206
TARGET_BYTES = 80_000
LOG_TARGET_BYTES = 60_000  # timestamps added after weaving bring logs to about 80 KB
DISTRACTOR_SHARE = 0.45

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
    "Open questions", "Background", "Notes from the floor", "Follow-ups",
]
LOG_MESSAGES = [
    "health check ok", "cache warmed", "picked batch size={n}", "label printer idle",
    "scanner reconnected", "queue depth={n}", "session refreshed", "sync finished in {n}ms",
    "pallet moved aisle={n}", "heartbeat", "worker restarted", "report queued id={n}",
    "slow request {n}ms", "retrying upload attempt={n}", "rotated log file",
]
SERVICES = ["picker", "packer", "dock", "billing", "auth", "printer", "sync"]

# Non-binding framings. {k} is what the sentence is about, {v} a value.
FRAMES = [
    "A proposal to make {k} {v} was discussed and turned down.",
    "The withdrawn 2023 edition gave {k} as {v}; ignore that edition.",
    "A competitor advertises {k} at {v}, which has no bearing on our own figures.",
    "Someone asked whether {k} could become {v}. The answer was no.",
    "In the training slides {k} is shown as {v}, purely as an illustration.",
    "An unsigned draft suggested {v} for {k}; it was never adopted.",
    "During the pilot, {k} was briefly {v}, and the pilot was later discarded.",
    "A sales rep quoted {k} as {v} from memory, which was wrong.",
    "If {k} were ever {v}, the forecasting sheet would need changing; nobody has asked for that.",
    "The consultant's report modelled {k} at {v} as a what-if scenario only.",
]
LOG_FRAMES = [
    "rejected change request: {k} -> {v}",
    "what-if simulation used {k}={v} (no effect)",
    "stale cache entry {k}={v} discarded",
    "lint warning: example value {k}={v} in docs",
    "draft only, never published: {k} = {v}",
]


def rng(name):
    return random.Random(f"{SEED}-{name}")


def sentence(r):
    return f"{r.choice(SUBJECTS)} {r.choice(VERBS)} {r.choice(OBJECTS)}."


def section(r, sentences):
    return f"## {r.choice(TITLES)} {r.randint(1, 99)}.{r.randint(1, 9)}\n\n{' '.join(sentences)}\n"


def md_noise(r, keys, value):
    sents = [sentence(r) for _ in range(r.randint(3, 5))]
    if r.random() < DISTRACTOR_SHARE:
        sents.insert(r.randint(0, len(sents)), r.choice(FRAMES).format(k=r.choice(keys), v=value(r)))
    return section(r, sents)


def md_fact(r, text):
    """A binding sentence placed inside an ordinary-looking section."""
    sents = [sentence(r) for _ in range(r.randint(2, 4))]
    sents.insert(r.randint(0, len(sents)), text)
    return section(r, sents)


def log_noise(r, keys, value):
    if r.random() < DISTRACTOR_SHARE:
        msg = r.choice(LOG_FRAMES).format(k=r.choice(keys), v=value(r))
    else:
        msg = r.choice(LOG_MESSAGES).format(n=r.randint(1, 999))
    level = r.choice(["INFO", "INFO", "DEBUG", "WARN"])
    return f"{level} svc={r.choice(SERVICES)} req={r.getrandbits(32):08x} {msg}"


def log_fact(r, text):
    return f"INFO svc={r.choice(SERVICES)} req={r.getrandbits(32):08x} {text}"


def weave(r, noise, facts, target):
    """Return filler blocks with each (fraction, block) fact inserted at that fraction."""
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


def md_doc(name, title, facts, keys, value):
    r = rng(name)
    placed = [(frac, md_fact(r, text)) for frac, text in facts]
    blocks = weave(r, lambda rr: md_noise(rr, keys, value), placed, TARGET_BYTES)
    return f"# {title}\n\n" + "\n".join(blocks)


def log_doc(name, facts, keys, value):
    r = rng(name)
    placed = [(frac, log_fact(r, text)) for frac, text in facts]
    lines = weave(r, lambda rr: log_noise(rr, keys, value), placed, LOG_TARGET_BYTES)
    t = dt.datetime(2026, 1, 5, 6, 0, 0)
    out = []
    for line in lines:
        t += dt.timedelta(seconds=r.randint(5, 900))
        out.append(f"{t:%Y-%m-%dT%H:%M:%SZ} {line}")
    return "\n".join(out) + "\n"


def money(lo, hi):
    return lambda r: f"{r.randint(int(lo * 100), int(hi * 100)) / 100:.2f}"


def warehouses():
    codes = ["WH-ADL", "WH-BNE", "WH-MEL", "WH-PER", "WH-SYD", "WH-HBA", "WH-DRW", "WH-GEE", "WH-CNS"]
    keys = [f"the pallet capacity of {c}" for c in codes] + ["the Hobart certificate", "the Sydney certificate"]
    facts = [
        (0.06, "For the record, Adelaide's site code is WH-ADL, and the Brisbane centre is WH-BNE."),
        (0.19, "Melbourne (WH-MEL) is certified for 9800 pallets, while the Adelaide building is certified for 4200."),
        (0.33, "Perth answers to WH-PER; the old Darwin depot, WH-DRW, shut in 2025 and no longer counts as one of our warehouses."),
        (0.47, "Hobart's certificate reads 1500 pallets, and Perth's reads 3500."),
        (0.61, "Sydney carries the code WH-SYD and Hobart carries WH-HBA; with that, every warehouse we run has been named."),
        (0.74, "Brisbane is certified for 6100 pallets. Sydney, our biggest, is certified for 12000."),
        (0.88, "Since the mezzanine was finished, Hobart's certificate has been reissued at 1800 pallets, superseding its earlier figure."),
    ]
    return md_doc("warehouses", "Warehouse operations specification", facts, keys,
                  lambda r: f"{r.randint(10, 150) * 100} pallets")


def shipping():
    keys = [f"zone {z}'s starting charge" for z in "ABCDE"] + [f"the zone {z} per-kilogram rate" for z in "ABCDE"]
    facts = [
        (0.05, "Under the current card a zone A parcel starts at 5.00 before weight is added, and a zone B parcel starts at 7.50."),
        (0.22, "Weight is billed in whole kilograms, always rounding up, and nothing is billed at less than one kilogram; the price is the zone's starting charge plus its per-kilogram rate times the billed kilograms."),
        (0.38, "Each billed kilogram costs 0.80 in zone A. In zone C it costs 1.45."),
        (0.52, "Zone C's starting charge is 9.95 and zone D's is 12.00."),
        (0.69, "Zone B bills 1.10 per kilogram and zone D bills 2.20."),
        (0.86, "Effective with this amendment, zone D's starting charge goes up to 14.00; everything else on the card stays as it was."),
        (0.95, "There are four zones, A to D, and nothing else."),
    ]
    return md_doc("shipping", "Parcel shipping rates", facts, keys, money(0.5, 20))


def discounts():
    keys = [f"the discount at {q} units" for q in (5, 12, 25, 40, 60, 150, 250, 500, 1200, 3000)]
    facts = [
        (0.08, "Below ten units there is no volume discount whatsoever."),
        (0.27, "Anything from ten through forty-nine units earns five percent off."),
        (0.45, "The band starting at fifty units and ending at one hundred ninety-nine was pencilled in at seven percent."),
        (0.63, "Two hundred units up to nine hundred ninety-nine earn twelve percent, and a thousand or more earn fifteen."),
        (0.81, "Finance has since signed off the fifty-to-one-ninety-nine band at eight percent rather than the pencilled figure."),
        (0.93, "An order quantity below one is not valid."),
    ]
    return md_doc("discounts", "Volume pricing review: collected minutes", facts, keys,
                  lambda r: f"{r.randint(1, 25)} percent")


def returns():
    cats = ["electronics", "apparel", "toys", "grocery", "furniture", "books", "garden", "beauty", "sports"]
    keys = [f"the {c} return window" for c in cats]
    facts = [
        (0.07, "Electronics can come back for up to 14 days after delivery."),
        (0.21, "Clothing (apparel, in our category list) gets a thirty-day window, and toys get the same as apparel."),
        (0.40, "Groceries are never accepted back, so their window is zero days."),
        (0.58, "Furniture: three weeks, that is 21 days."),
        (0.76, "Books may be returned for sixty days."),
        (0.90, "Every category this policy does not name gets 7 days. Match category names regardless of capitals."),
    ]
    return md_doc("returns", "Customer returns policy", facts, keys, lambda r: f"{r.randint(0, 90)} days")


def suppliers():
    real = ["S0050", "S0112", "S0333", "S0480", "S0721", "S0905", "S1200", "S1544"]
    others = [f"S{n:04d}" for n in random.Random(SEED).sample(range(1, 2000), 30)]
    keys = [f"the lead time of {s}" for s in real + others]
    facts = [
        (0.04, "S0333 has a lead time of 20 days."),
        (0.09, "S0050 delivers 12 days after we order."),
        (0.21, "S0112 needs three weeks from order to delivery."),
        (0.34, "S0333 was offboarded in March and is no longer one of our suppliers."),
        (0.45, "Lead time for S0480 is 9 days."),
        (0.55, "S0721 is listed at 14 days."),
        (0.64, "S0905 takes four weeks."),
        (0.73, "S1200 ships five days after the order."),
        (0.82, "S1544 quotes one month, which we count as 30 days."),
        (0.91, "The 14 days shown for S0721 earlier was a typo; its real lead time is 17 days."),
        (0.96, "Our current suppliers are exactly the ones given a lead time in these notes, except any that were offboarded."),
    ]
    return md_doc("suppliers", "Supplier lead-time notes", facts, keys, lambda r: f"{r.randint(2, 60)} days")


def fx():
    r0 = rng("fx-history")
    names = {"USD": "US dollar", "EUR": "euro", "GBP": "sterling", "NZD": "kiwi dollar", "JPY": "yen"}
    base = {"USD": 1.5234, "EUR": 1.6610, "GBP": 1.9475, "NZD": 0.9102, "JPY": 1.0315}
    applied = ["applied: {c} now {v}", "treasury moved the {n} to {v}", "{c} rate updated to {v}"]
    preview = ["preview only, not applied: {c} {v}", "what-if run: {n} at {v}"]
    facts = [
        (0.02, "fx note: preview and what-if lines change nothing; only applied changes count"),
        (0.31, "fx note: the yen is quoted in AUD per 100 yen; every other currency is AUD per single unit"),
    ]
    for _ in range(45):
        cur = r0.choice(list(base))
        v = f"{base[cur] * r0.uniform(0.9, 1.1):.4f}"
        pool = preview if r0.random() < 0.3 else applied
        facts.append((r0.uniform(0.05, 0.84), "fx " + r0.choice(pool).format(c=cur, n=names[cur], v=v)))
    final = [
        "treasury moved the US dollar to 1.5234",
        "applied: EUR now 1.6610",
        "NZD rate updated to 0.9102",
        "treasury moved the yen to 1.0315",
        "applied: GBP now 1.9475",
        "preview only, not applied: USD 1.6012",
        "GBP rate updated to 2.0100",
        "correction: the sterling change just before this line was a keying error; sterling returns to the figure it had before that change",
        "what-if run: euro at 1.7000",
    ]
    facts += [(0.86 + i * 0.015, "fx " + text) for i, text in enumerate(final)]
    keys = [f"fx.{c}" for c in base]
    return log_doc("fx", facts, keys, lambda r: f"{r.uniform(0.5, 2.2):.4f}")


def reasons():
    keys = [f"reason.L{n:02d}" for n in range(1, 11)] + ["carrier.C03", "carrier.C07"]
    texts = ["incorrect product", "late delivery", "not wanted", "broken seal", "faulty", "left at depot",
             "wrong size", "never arrived", "duplicate", "poor fit"]
    facts = [
        (0.03, "legacy reasons run from L01 to L08; no other code was ever issued"),
        (0.06, "old code L01 meant the goods were 'damaged in transit'"),
        (0.15, "L02 => 'wrong item sent'"),
        (0.29, "mapping confirmed: L03 is 'item not as described'"),
        (0.37, "L05 stands for 'changed mind'"),
        (0.48, "the text for L04 is 'arrived late'"),
        (0.59, "L06 => 'duplicate order'"),
        (0.71, "mapping confirmed: L07 is 'missing parts'"),
        (0.82, "from now on L05 reads 'customer changed mind'"),
        (0.91, "the text for L08 is 'quality issue'"),
    ]
    return log_doc("reasons", facts, keys, lambda r: f"'{r.choice(texts)}'")


def categories():
    prefixes = ["ELC", "APP", "FUR", "TOY", "GRO", "BOK", "KIT", "HOM", "GDN", "PET", "OFF"]
    words = ["hardware", "garden", "stationery", "pet", "beauty", "sports", "office", "kitchen",
             "games", "homewares", "audio", "lighting"]
    keys = [f"the category for {p}" for p in prefixes]
    facts = [
        (0.05, "SKUs whose middle part is ELC are electronics."),
        (0.14, "APP covers apparel."),
        (0.24, "TOY was introduced as games."),
        (0.33, "FUR means furniture."),
        (0.44, "KIT is kitchen."),
        (0.53, "GRO is grocery, and BOK is books."),
        (0.64, "KIT was retired this year and no longer has a category."),
        (0.75, "TOY has been renamed: from now on it is toys."),
        (0.85, "HOM, newly added, is homewares."),
        (0.94, "Any middle part without a category in these notes is general."),
    ]
    return md_doc("categories", "Merchandising category notes", facts, keys,
                  lambda r: r.choice(words))


def calendar():
    keys = ["closure.date", "open.date", "ops.closure", "ops.extra_shift"]

    def day(r):
        return (dt.date(2027, 1, 1) + dt.timedelta(days=r.randint(0, 364))).isoformat()

    facts = [
        (0.04, "ops: we ship Monday to Friday; weekends are off unless ops opens one"),
        (0.10, "ops: closed 2027-01-01 for New Year's Day"),
        (0.17, "ops: the site is shut on 2027-01-26 (public holiday)"),
        (0.25, "ops: closure scheduled 2027-03-08 (Labour Day)"),
        (0.33, "ops: no dispatch over Easter, 2027-04-02 and 2027-04-05"),
        (0.42, "ops: Anzac Day observed 2027-04-26, warehouse closed"),
        (0.51, "ops: scrap the 2027-03-08 closure, we dispatch as normal that day"),
        (0.60, "ops: shutdown day 2027-06-14"),
        (0.70, "ops: Saturday 2027-11-20 opens for dispatch (stocktake)"),
        (0.80, "ops: closed 2027-12-27 and 2027-12-28"),
    ]
    return log_doc("calendar", facts, keys, day)


def reorder():
    cats = ["electronics", "apparel", "furniture", "toys", "grocery", "books", "garden", "pet"]
    keys = [f"the {c} reorder quantity" for c in cats]
    facts = [
        (0.08, "We agreed electronics reorders 40 units at a time."),
        (0.20, "Apparel goes in batches of 100."),
        (0.31, "Furniture: 10 units per reorder."),
        (0.45, "Toys are reordered 80 at a time; grocery, 200."),
        (0.60, "Books: 60 per reorder."),
        (0.75, "Apparel batches go up to 120, which overrides what we agreed before."),
        (0.88, "Anything without its own decision reorders 25. Category names are not case sensitive."),
    ]
    return md_doc("reorder", "Replenishment meeting notes", facts, keys, lambda r: f"{r.randint(5, 300)} units")


FILES = {
    "warehouses_spec.md": warehouses,
    "shipping_rates.md": shipping,
    "discount_memo.md": discounts,
    "returns_policy.md": returns,
    "supplier_notes.md": suppliers,
    "fx_updates.log": fx,
    "legacy_reasons.log": reasons,
    "category_notes.md": categories,
    "ops_calendar.log": calendar,
    "reorder_notes.md": reorder,
}


def generate(dest):
    data_dir = os.path.join(dest, "data")
    os.makedirs(os.path.join(data_dir, "consignments"), exist_ok=True)
    outputs = {name: build() for name, build in FILES.items()}
    outputs.update({f"consignments/{n}": t for n, t in gen_long.build_all().items()})
    for name, text in outputs.items():
        with open(os.path.join(data_dir, name), "w", encoding="utf-8", newline="\n") as fh:
            fh.write(text)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("usage: gen_data.py <dest-dir>")
    generate(sys.argv[1])
