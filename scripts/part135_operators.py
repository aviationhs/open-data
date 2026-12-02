#!/usr/bin/env python3
"""Builds the directory of Part 135 certificate holders from two FAA files.

The FAA publishes, weekly, every operator certificated for on-demand charter
and every aircraft each one is authorised to fly:

    https://www.faa.gov/about/officeorg/headquartersoffices/avs/faa-certificated-aircraft-operators-legal-part-135-holders

That workbook names the aircraft only by registration and a type code. The
aircraft registry says what each registration is: maker, model, year, engine
type and seats.

    https://registry.faa.gov/database/ReleasableAircraft.zip  (MASTER.txt, ACFTREF.txt)

    python3 data/part135.py operators.xlsx MASTER.txt ACFTREF.txt

Writes app/src/data/operators.json. Two things are deliberately not carried
over. The registry lists the owner of each aircraft with a street address;
none of that is kept. And an operator is placed in a state only when the
registry shows an aircraft registered to the operator itself, because the
certificate list gives a district office code and nothing else: a state
guessed from where owners' holding companies are registered would be wrong.
"""
import collections
import csv
import json
import pathlib
import re
import sys

import openpyxl

XLSX, MASTER, ACFTREF = sys.argv[1:4]
OUT = pathlib.Path(__file__).resolve().parent.parent / "app" / "src" / "data" / "operators.json"

REGIONS = {
    "AL": "Alaskan", "CE": "Central", "EA": "Eastern", "GL": "Great Lakes",
    "NE": "New England", "NM": "Northwest Mountain", "SO": "Southern",
    "SW": "Southwest", "WP": "Western-Pacific",
}
US = set("AL AK AZ AR CA CO CT DE DC FL GA HI ID IL IN IA KS KY LA ME MD MA MI MN MS MO MT NE NV NH NJ "
         "NM NY NC ND OH OK OR PA RI SC SD TN TX UT VT VA WA WV WI WY PR VI GU".split())


def kind(type_acft, type_eng):
    if type_acft == "6":
        return "helicopter"
    if type_eng in ("4", "5"):
        return "jet"
    if type_eng in ("2", "3"):
        return "turboprop"
    if type_eng in ("1", "7", "8"):
        return "piston"
    return "other"


def norm(name):
    """A company name reduced to what identifies it, for matching the two files."""
    s = re.sub(r"[^A-Z0-9 ]", " ", name.upper())
    s = re.sub(r"\b(LLC|L L C|INC|INCORPORATED|CORP|CORPORATION|CO|COMPANY|LTD|LP|LLP|DBA)\b", " ", s)
    return re.sub(r"\s+", " ", s).strip()


def slugify(s):
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")


def tidy(s):
    return re.sub(r"\s+", " ", s or "").strip()


ref = {}
with open(ACFTREF, encoding="utf-8-sig") as f:
    for r in csv.reader(f):
        if len(r) > 8 and r[0] != "CODE":
            ref[r[0].strip()] = (tidy(r[1]), tidy(r[2]), r[3].strip(), r[4].strip(), r[8].strip())

wb = openpyxl.load_workbook(XLSX, read_only=True)
as_of = wb.properties.modified.strftime("%Y-%m-%d")
ws = wb[wb.sheetnames[0]]
ws.reset_dimensions()
rows = [r for r in list(ws.iter_rows(values_only=True))[1:] if r and len(r) >= 6 and r[3]]
wanted = {str(r[5]).strip().upper().lstrip("N") for r in rows if r[5]}

registry = {}
with open(MASTER, encoding="utf-8-sig") as f:
    for r in csv.reader(f):
        n = r[0].strip()
        if n in wanted:
            registry[n] = {"code": r[2].strip(), "year": r[4].strip(), "owner": norm(r[6]),
                           "city": tidy(r[9]).title(), "state": r[10].strip()}

ops = collections.OrderedDict()
for r in rows:
    cfr, office, dsgn, name, mms, reg = (tidy(str(x)) if x is not None else "" for x in r[:6])
    serial = tidy(str(r[6])) if len(r) > 6 and r[6] is not None else ""
    o = ops.setdefault(dsgn, {"name": name, "dsgn": dsgn, "cfr": set(), "office": office, "fleet": []})
    o["cfr"].add(cfr)
    reg = reg.upper()
    info = registry.get(reg.lstrip("N"))
    a = {"reg": reg, "type": mms, "serial": serial}
    if info:
        mfr, model, t_acft, t_eng, seats = ref.get(info["code"], ("", "", "", "", ""))
        a.update({"mfr": mfr, "model": model, "kind": kind(t_acft, t_eng)})
        if info["year"].isdigit() and int(info["year"]) > 1900:
            a["year"] = int(info["year"])
        if seats.isdigit() and int(seats) > 0:
            a["seats"] = int(seats)
        a["_owner"], a["_city"], a["_state"] = info["owner"], info["city"], info["state"]
    o["fleet"].append(a)

seen, out = set(), []
for o in ops.values():
    me = norm(o["name"])
    own = [a for a in o["fleet"] if a.get("_owner") == me and a.get("_state") in US]
    if own:
        state, _ = collections.Counter(a["_state"] for a in own).most_common(1)[0]
        city, _ = collections.Counter(a["_city"] for a in own if a["_state"] == state).most_common(1)[0]
        o["state"], o["city"] = state, city
    for a in o["fleet"]:
        for k in ("_owner", "_city", "_state"):
            a.pop(k, None)
    o["fleet"].sort(key=lambda a: (a.get("kind", "z"), a.get("model", a["type"]), a["reg"]))
    o["cfr"] = "/".join(sorted({p for c in o["cfr"] for p in c.split("/")}))
    o["region"] = REGIONS.get(o["office"][:2], "")
    slug = slugify(o["name"])
    if slug in seen or not slug:
        slug = f"{slug}-{o['dsgn'].lower()}".strip("-")
    seen.add(slug)
    o["slug"] = slug
    out.append(o)

out.sort(key=lambda o: o["name"].upper())
json.dump({"as_of": as_of, "source": "FAA Part 135 Operators and Aircraft list; FAA Aircraft Registry",
           "operators": out}, open(OUT, "w"), separators=(",", ":"))
n = sum(len(o["fleet"]) for o in out)
known = sum(1 for o in out for a in o["fleet"] if "kind" in a)
print(f"as of {as_of}: {len(out)} operators, {n} aircraft, {known} matched in the registry, "
      f"{sum(1 for o in out if 'state' in o)} operators placed in a state")
print(collections.Counter(a.get("kind", "unmatched") for o in out for a in o["fleet"]))
