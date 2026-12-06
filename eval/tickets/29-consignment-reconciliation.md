# 29: Consignment reconciliation

The four files in `data/consignments/` describe twelve consignments, `CN-101` to `CN-112`, and what each one owes:

- `manifests.md`: booking notes: what each consignment carries, its weight, and the arrangement it moves under.
- `notices.md`: routing notices: which depot each arrangement sends consignments to, and its surcharge.
- `depots.md`: depot codes, handling rates per kg, and depots that have closed.
- `amendments.md`: changes that override the other three files.

The files refer to each other by description rather than by code, and they also contain bookings, notices, rates and amendments that do not apply (drafts, proposals, other consignments). Read them carefully.

Create `stockroom/reconcile.py` with `reconcile()`. It returns a dict from each of the twelve consignment ids to `{"depot": <depot code>, "charge": <Decimal>}`, where:

- `depot` is the code of the depot that actually receives the consignment. If the depot named in a notice has closed, follow its work to the depot that took it over, as many times as needed.
- `charge` is the consignment's weight in kg times that depot's current handling rate, plus the surcharge that applies to the consignment, as a `Decimal` with two decimal places.
