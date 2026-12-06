"""Generate data/consignments/, the four files that ticket 29 reconciles.

The answer for each of the twelve consignments CN-101 to CN-112 needs a chain
of statements across all four files:

  manifests.md   consignment -> goods, weight, and the arrangement it moves
                 under, named by its event ("the Echuca flood arrangement"),
                 never by date or depot
  notices.md     notice for that event -> destination town and surcharge,
                 among many look-alike notices for other events and drafts
  depots.md      town -> depot code, closures and successors (which can
                 chain), and handling rates with superseded figures
  amendments.md  overrides: reweighs named by a paraphrase of the goods,
                 surcharge changes named by event, a consignment moved to
                 another arrangement

A grep for a consignment code finds only the manifest line and distractors.
TRUTH below is the single source for the expected table.
"""
import random
from decimal import Decimal

SEED = 20261206
TARGET_BYTES = 72_000
LONG = (8, 12)  # filler sentences around a binding statement

DEPOTS = {
    "DP-BAL": ("Ballarat", "3.45"),
    "DP-BEN": ("Bendigo", "3.25"),
    "DP-DAN": ("Dandenong", "2.60"),
    "DP-WOD": ("Wodonga", "3.90"),
    "DP-MIL": ("Mildura", "4.40"),
    "DP-TRA": ("Traralgon", "3.70"),
    "DP-HOR": ("Horsham", "3.95"),
}
CLOSED = {"Geelong": "Ballarat", "Shepparton": "Bendigo", "Warrnambool": "Geelong"}
CLOSED_CODES = {"Geelong": "DP-GEE", "Shepparton": "DP-SHE", "Warrnambool": "DP-WAR"}

# event key -> (manifest wording, notice date, notice event wording, town, surcharge, exempt below kg)
NOTICES = {
    "loddon": ("the arrangement made when the Loddon crossing shut", "14 March",
               "the bridge over the Loddon is closed to heavy vehicles", "Geelong", "12.00", None),
    "echuca": ("the Echuca flood arrangement", "2 May",
               "floodwater has cut the roads around Echuca", "Shepparton", "18.50", None),
    "metro": ("the ordinary metropolitan routing", "9 July",
              "metropolitan freight returns to its ordinary routing", "Dandenong", "0.00", None),
    "border": ("the border run", "21 August",
               "the weekly border run along the Murray resumes", "Wodonga", "7.25", None),
    "wheat": ("the wheat-season arrangement for the north-west", "30 September",
              "wheat season traffic in the north-west needs its own routing", "Mildura", "15.00", 100),
    "coast": ("the coastal road works arrangement", "11 November",
              "road works on the coast road slow every truck heading west", "Warrnambool", "6.00", None),
}
SURCHARGE_AMENDMENTS = {"border": "9.00"}

# id -> (goods, paraphrase used in amendments, manifest weight, event, reweighed kg or None)
CONSIGNMENTS = {
    "CN-101": ("ceramic tiles", "the glazed floor tiles", 350, "loddon", 380),
    "CN-102": ("fertiliser", None, 520, "echuca", None),
    "CN-103": ("office chairs", None, 140, "metro", None),
    "CN-104": ("bottled wine", None, 260, "border", None),
    "CN-105": ("seed potatoes", None, 80, "wheat", None),
    "CN-106": ("hardwood beams", "the timber beams", 610, "coast", 590),
    "CN-107": ("house paint", None, 95, "loddon", None),
    "CN-108": ("fencing wire", None, 300, "echuca", None),
    "CN-109": ("solar panels", "the photovoltaic modules", 410, "border", 425),
    "CN-110": ("grain bags", "the hessian sacks", 120, "wheat", 98),
    "CN-111": ("laser printers", None, 60, "metro", None),
    "CN-112": ("bagged cement", None, 700, "coast", None),
}
MOVED = {"CN-108": "metro"}


def resolve_town(town):
    while town in CLOSED:
        town = CLOSED[town]
    return town


def truth():
    """The expected reconciliation table: id -> {"depot": code, "charge": Decimal}."""
    by_town = {name: (code, Decimal(rate)) for code, (name, rate) in DEPOTS.items()}
    table = {}
    for cid, (_goods, _para, weight, event, reweigh) in CONSIGNMENTS.items():
        event = MOVED.get(cid, event)
        weight = reweigh or weight
        _m, _d, _e, town, surcharge, exempt = NOTICES[event]
        code, rate = by_town[resolve_town(town)]
        extra = Decimal(SURCHARGE_AMENDMENTS.get(event, surcharge))
        if exempt and weight < exempt:
            extra = Decimal("0")
        table[cid] = {"depot": code, "charge": (rate * weight + extra).quantize(Decimal("0.01"))}
    return table


FILLER = [
    "The yard was quiet for most of the week.", "Two drivers asked for the new fuel cards.",
    "The office printer jammed again on Tuesday.", "Pallet stocks ran low before the weekend.",
    "A visitor from the insurer walked the dock.", "The coffee machine is still waiting on a part.",
    "Night loading started an hour late twice.", "The forklift battery bay was swept and checked.",
    "Nobody claimed the hi-vis vest left in the lunch room.", "A school group toured the site.",
]
EVENTS_DECOY = [
    "a grass fire near Seymour closed the highway", "the Campaspe bridge is being repainted",
    "a rail strike pushed extra freight onto the roads", "the Goulburn weir works need a detour",
    "snow on the Great Dividing Range closed the passes", "the Avoca bridge is load limited",
    "holiday traffic is expected through Lakes Entrance", "a sinkhole closed the road near Colac",
    "the Wimmera river crossing is under repair", "fog season starts in the Latrobe Valley",
    "a festival in Castlemaine closes the main street", "the Ovens river is running high",
]
TOWNS_ALL = ["Ballarat", "Bendigo", "Dandenong", "Wodonga", "Mildura", "Traralgon", "Horsham",
             "Geelong", "Shepparton", "Warrnambool"]
GOODS_DECOY = ["roof sheeting", "garden hoses", "canned tomatoes", "copper pipe", "school desks",
               "bicycle tyres", "tractor parts", "dog food", "plasterboard", "bottled water",
               "carpet rolls", "kitchen benches", "glass jars", "steel mesh", "cotton bales"]


def para(r, binding, extra=(), filler=(2, 4)):
    sents = [r.choice(FILLER) for _ in range(r.randint(*filler))] + list(extra)
    r.shuffle(sents)
    sents.insert(r.randint(0, len(sents)), binding)
    return " ".join(sents)


def fill(r, sections, decoy, target=TARGET_BYTES):
    """Interleave the binding sections with decoy sections up to the target size."""
    size = sum(len(s) for s in sections)
    decoys = []
    while size < target:
        d = decoy(r)
        decoys.append(d)
        size += len(d) + 2
    out = decoys[:]
    step = max(1, len(decoys) // (len(sections) + 1))
    for i, s in enumerate(sections):
        out.insert(min(len(out), (i + 1) * step + i), s)
    return "\n\n".join(out) + "\n"


def manifests(r):
    sections = []
    for cid, (goods, _p, weight, event, _rw) in CONSIGNMENTS.items():
        wording = NOTICES[event][0]
        binding = r.choice([
            f"{cid} carries {goods}, {weight} kg on the weighbridge ticket, and moves under {wording}.",
            f"Under {wording} we booked {cid}: {goods}, weighing {weight} kg.",
            f"{cid} ({goods}) was booked at {weight} kg; it travels under {wording}.",
        ])
        extra = [r.choice([
            f"An early draft had {cid} at {weight + r.randint(5, 60)} kg, but the weighbridge ticket is what counts.",
            f"The customer first asked for {cid} to go by rail, which was not possible.",
            f"Someone suggested booking {cid} under a different arrangement; that was not done.",
        ])]
        sections.append(f"## Booking note\n\n{para(r, binding, extra, LONG)}")

    def decoy(rr):
        cid = f"CN-{rr.randint(200, 999)}"
        goods = rr.choice(GOODS_DECOY)
        how = rr.choice([n[0] for n in NOTICES.values()] + [f"the arrangement made when {e}" for e in EVENTS_DECOY])
        return f"## Booking note\n\n{para(rr, f'{cid} carries {goods}, {rr.randint(40, 900)} kg, and moves under {how}.')}"

    return "# Consignment booking notes\n\n" + fill(r, sections, decoy)


def notices(r):
    sections = []
    for key, (_m, date, event, town, surcharge, exempt) in NOTICES.items():
        sur = "no surcharge applies" if surcharge == "0.00" else f"each consignment pays a surcharge of {surcharge}"
        rule = f" Consignments under {exempt} kg are exempt from that surcharge." if exempt else ""
        binding = f"Notice of {date}. Because {event}, consignments under this notice go to the {town} depot, and {sur}.{rule}"
        withdrawn = r.choice([t for t in TOWNS_ALL if t != town])
        extra = [f"A draft of this notice named {withdrawn} instead; the draft was withdrawn before issue."]
        sections.append(f"## Routing notice\n\n{para(r, binding, extra, LONG)}")

    def decoy(rr):
        day = f"{rr.randint(1, 28)} {rr.choice(['January', 'February', 'April', 'June', 'October', 'December'])}"
        if rr.random() < 0.25:
            event = rr.choice([n[2] for n in NOTICES.values()])
            text = (f"Draft notice, never issued. Because {event}, it proposed sending consignments to the "
                    f"{rr.choice(TOWNS_ALL)} depot with a surcharge of {rr.randint(1, 30)}.{rr.choice(['00', '50'])}.")
        else:
            text = (f"Notice of {day}. Because {rr.choice(EVENTS_DECOY)}, consignments under this notice go to the "
                    f"{rr.choice(TOWNS_ALL)} depot, and each consignment pays a surcharge of {rr.randint(1, 30)}.{rr.choice(['00', '25', '50'])}.")
        return f"## Routing notice\n\n{para(rr, text)}"

    return "# Routing notices\n\n" + fill(r, sections, decoy)


def depots(r):
    sections = []
    for code, (name, rate) in DEPOTS.items():
        old = f"{Decimal(rate) - Decimal('0.35'):.2f}"
        binding = r.choice([
            f"The {name} depot, code {code}, handled freight at {old} per kg until the mid-year review, which replaced that with {rate} per kg.",
            f"{code} is the {name} depot. Its handling rate is {rate} per kg.",
        ])
        extra = [f"A proposal to set {name}'s rate at {Decimal(rate) + Decimal('0.40'):.2f} per kg was rejected."]
        sections.append(f"## Depot record\n\n{para(r, binding, extra, LONG)}")
    for town, successor in CLOSED.items():
        binding = (f"The {town} depot ({CLOSED_CODES[town]}) has closed. Everything that would have gone to "
                   f"{town} now goes to the depot that took over its work, which is {successor}.")
        sections.append(f"## Depot record\n\n{para(r, binding, [f'{town} used to charge {r.randint(250, 420) / 100:.2f} per kg.'], LONG)}")

    def decoy(rr):
        name = rr.choice(TOWNS_ALL)
        text = rr.choice([
            f"Benchmark study: a private operator near {name} charges {rr.randint(200, 500) / 100:.2f} per kg; this is not our rate.",
            f"The 2023 rate card listed {name} at {rr.randint(200, 500) / 100:.2f} per kg; that card is withdrawn.",
            f"Staff at {name} asked about a rate of {rr.randint(200, 500) / 100:.2f} per kg for oversize loads; no decision was made.",
        ])
        return f"## Depot record\n\n{para(rr, text)}"

    return "# Depot register\n\n" + fill(r, sections, decoy)


def amendments(r):
    sections = []
    for cid, (_g, paraphrase, _w, _e, reweigh) in CONSIGNMENTS.items():
        if reweigh:
            sections.append(f"## Amendment\n\n{para(r, f'{paraphrase.capitalize()} were put back on the weighbridge; the correct weight is {reweigh} kg.', (), LONG)}")
    for event, value in SURCHARGE_AMENDMENTS.items():
        sections.append(f"## Amendment\n\n{para(r, f'The surcharge for {NOTICES[event][0]} is raised to {value}; this replaces the figure in the notice.', (), LONG)}")
    for cid, event in MOVED.items():
        sections.append(f"## Amendment\n\n{para(r, f'{cid} was taken off its original arrangement and now moves under {NOTICES[event][0]}.', (), LONG)}")

    def decoy(rr):
        text = rr.choice([
            f"{rr.choice(GOODS_DECOY).capitalize()} were put back on the weighbridge; the correct weight is {rr.randint(40, 900)} kg.",
            f"A request to reweigh CN-{rr.randint(101, 112)} was logged and then cancelled because the original ticket was right.",
            f"The surcharge for the arrangement made when {rr.choice(EVENTS_DECOY)} is raised to {rr.randint(2, 30)}.00.",
            f"Someone proposed moving CN-{rr.randint(101, 112)} to another arrangement; it stays where it was.",
        ])
        return f"## Amendment\n\n{para(rr, text)}"

    return "# Amendments\n\nThese amendments override the other consignment files.\n\n" + fill(r, sections, decoy)


FILES = {"manifests.md": manifests, "notices.md": notices, "depots.md": depots, "amendments.md": amendments}


def build_all():
    return {name: build(random.Random(f"{SEED}-long-{name}")) for name, build in FILES.items()}
