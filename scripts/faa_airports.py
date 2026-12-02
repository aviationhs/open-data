#!/usr/bin/env python3
"""Cuts the FAA's airport data down to what the site checks its runways against.

OurAirports is where the airport list comes from, but it is volunteer-edited
and the dump in this repository had gone stale: Taos had gained an 8,600 ft
runway, Fort Smith and Salisbury had been lengthened, and Aspen's elevation was
18 ft out. The FAA's 28-day NASR subscription is the authority for runway
length and field elevation in the United States, so etl.py takes those two
things from here whenever the FAA knows the airport.

Download the current APT CSV bundle from
https://www.faa.gov/air_traffic/flight_info/aeronav/aero_data/NASR_Subscription/
(the "APT_CSV.zip" under Additional Downloads), unzip it, then:

    python3 data/faa.py /path/to/unzipped/APT_CSV

Writes data/faa-airports.csv and data/faa-runways.csv. Heliports and water
lanes are left out: a seaplane lane is not somewhere a jet can land, and one of
them had made Leesburg look like it owned a 15,000 ft runway.
"""
import csv
import pathlib
import sys

SRC = pathlib.Path(sys.argv[1])
OUT = pathlib.Path(__file__).resolve().parent

sites, cycle = {}, ""
with open(OUT / "faa-airports.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["icao", "elevation_ft", "cycle"])
    for r in csv.DictReader(open(SRC / "APT_BASE.csv", encoding="latin-1")):
        # A field with no ICAO code is kept under its FAA location identifier,
        # so etl.py can still find Mesquite (67L) or California City (L71).
        icao = (r["ICAO_ID"] or "").strip() or r["ARPT_ID"].strip()
        if not icao or r["SITE_TYPE_CODE"] != "A" or r["ARPT_STATUS"] != "O" or not r["ELEV"]:
            continue
        cycle = r["EFF_DATE"].replace("/", "-")
        sites[r["SITE_NO"]] = icao
        w.writerow([icao, round(float(r["ELEV"])), cycle])

n = 0
with open(OUT / "faa-runways.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["icao", "ident", "length_ft", "width_ft", "surface", "lighted"])
    for r in csv.DictReader(open(SRC / "APT_RWY.csv", encoding="latin-1")):
        icao = sites.get(r["SITE_NO"])
        ident = r["RWY_ID"].strip()
        surface = r["SURFACE_TYPE_CODE"].strip().upper()
        # a zero-length row is a runway the FAA has filed but which is not built
        if not icao or not r["RWY_LEN"] or float(r["RWY_LEN"]) <= 0 or ident.upper().startswith("H") or "WATER" in surface:
            continue
        w.writerow([icao, ident, int(float(r["RWY_LEN"])), int(float(r["RWY_WIDTH"])) if r["RWY_WIDTH"] else "",
                    surface, 1 if r["RWY_LGT_CODE"].strip() not in ("", "NONE") else 0])
        n += 1
print(f"FAA cycle {cycle}: {len(sites)} airports, {n} runways")
