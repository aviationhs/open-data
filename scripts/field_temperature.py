"""Mean daily maximum temperature by month, 2016-2025, for each airport in data/airports.csv.

Source: NASA POWER daily API (https://power.larc.nasa.gov/), parameter T2M_MAX.
POWER is a model on a grid of about 50 km, not an airport weather station.

Run: python3 scripts/field_temperature.py > data/field-temperature.csv
"""
import csv, json, sys, urllib.request

MONTHS = ["jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov", "dec"]
out = csv.writer(sys.stdout)
out.writerow(["icao"] + [f"mean_daily_high_c_{m}" for m in MONTHS])
for row in csv.DictReader(open("data/airports.csv")):
    url = ("https://power.larc.nasa.gov/api/temporal/daily/point?parameters=T2M_MAX&community=AG"
           f"&longitude={row['longitude']}&latitude={row['latitude']}&start=20160101&end=20251231&format=JSON")
    try:
        days = json.load(urllib.request.urlopen(url, timeout=120))["properties"]["parameter"]["T2M_MAX"]
    except Exception:
        continue
    sums, counts = [0.0] * 12, [0] * 12
    for day, value in days.items():
        if value is None or value < -90:
            continue
        sums[int(day[4:6]) - 1] += value
        counts[int(day[4:6]) - 1] += 1
    if all(counts):
        out.writerow([row["icao"]] + [round(sums[m] / counts[m], 2) for m in range(12)])
