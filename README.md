# AviationHS open data

The data and the formula behind the charter estimates on [aviationhs.org](https://aviationhs.org),
published so that any figure on the site can be checked against its source.

AviationHS is an air charter broker (14 CFR Part 295), not an air carrier. Every price on the
site is an estimate computed from the tables here. The full statement of sources is the
[methodology page](https://aviationhs.org/methodology/).

## What is here

| File | Rows | What it is | Source |
|---|---|---|---|
| `data/airports.csv` | 847 | US airports: coordinates, elevation, runway count, longest runway | FAA NASR subscription, cycle of 26 November 2026 (2 rows from OurAirports) |
| `data/runways.csv` | 1,703 | Runways of those airports: length, width, surface | FAA NASR |
| `data/airport-limits.csv` | 3 | Published wingspan and weight limits the estimates test against | each airport authority, named in the row |
| `data/aircraft.csv` | 25 | Reference aircraft: range, cruise, wingspan, weights, cabin, takeoff field length | manufacturers' published figures |
| `data/part135-operators.csv` | 1,757 | Holders of an FAA Part 135 certificate | FAA Part 135 operators and aircraft list, 23 November 2026 |
| `data/part135-aircraft.csv` | 11,516 | Aircraft on those certificates: make, model, year, seats | the same list joined to the FAA aircraft registry |
| `data/taxes-and-fees.csv` | 11 | Federal taxes and published airport fees, each with its URL and date | IRS, CBP, airport authorities |
| `data/jet-fuel-monthly.csv` | 72 | US Gulf Coast kerosene-type jet fuel spot price, monthly | US Energy Information Administration, series EER_EPJK_PF4_RGC_DPG |
| `data/field-temperature.csv` | 697 | Mean daily high by month at each field, 2016 to 2025 | NASA POWER |
| `data/formula.json` | | The constants of the price formula | AviationHS; see METHODOLOGY.md |

## What is an assumption

Three things in these files are AviationHS's own judgement and not anyone's published figure:

- the hourly rate band of each aircraft (`assumed_rate_low_usd_per_hour`, `assumed_rate_high_usd_per_hour` in `aircraft.csv`);
- the constants in `formula.json` other than the federal excise tax;
- `military_by_name` in `airports.csv`, which classifies a field as military from its name alone.

## What is not here

Drive times, fixed-base operator listings and airline fares shown on the site come from Google
Maps and Google Flights and are not ours to redistribute. Other companies' published rates are
quoted on the site with links and are not copied here.

## Notes on the data

- `takeoff_field_length_ft` is the balanced field length for the jets and the takeoff distance for the turboprops, at sea level and maximum takeoff weight. The two are not the same measure.
- Range is the manufacturer's published range; the passenger load behind it differs by manufacturer.
- The FAA registry's owner names and addresses are not kept. A certificate holder appears with the aircraft on its certificate and nothing else.
- NASA POWER is a model on a grid of about 50 km. It understates afternoon temperatures at mountain airports.
- 847 airports are a chosen set, not every airport in the United States.

## Corrections

Open an issue or a pull request with a link to the primary source: an FAA, IRS or airport
authority page, or the manufacturer's own specification. Changes without a source are not merged.

## Licence

The tables compiled here are released under [CC BY 4.0](LICENSE). Figures taken from US
government sources are in the public domain; the licence covers the compilation, the reference
aircraft table and the documentation. Attribution: "AviationHS open data, aviationhs.org".
