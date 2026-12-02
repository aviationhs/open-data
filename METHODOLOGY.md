# How an estimate is computed

The current version of this text, with the figures it produces, is at
https://aviationhs.org/methodology/. The constants are in `data/formula.json`.

1. **Distance.** Great circle between the two airports' coordinates, times `routing_factor`.
2. **Flight time.** Distance divided by the aircraft's cruise speed, plus `ground_allowance_hours`
   for taxi, climb and approach. Where the distance exceeds the aircraft's range, `fuel_stop_hours`
   are added.
3. **Billed time.** Flight time, but not less than `daily_minimum_hours`.
4. **Price.** (hourly rate × billed time + `per_leg_fees_usd`) × (1 + `federal_excise_tax`),
   computed for the low and the high end of the aircraft's rate band.
5. **Rounding.** To the nearest $100 below $10,000 and the nearest $500 above.

## Whether an aircraft fits a runway

The aircraft's takeoff field length is increased by `runway_allowance_per_1000ft_elevation` for
each 1,000 ft of field elevation and compared with the longest runway. A published wingspan limit
excludes an aircraft; a published weight limit below its maximum takeoff weight marks it restricted.

## What the estimate leaves out

Repositioning, crew overnights, de-icing, peak-date premiums, fuel surcharges billed as a
separate line, international charges, wind, and any load lighter than maximum takeoff weight.

An estimate is not a quote. A quote names the operator and the aircraft and is confirmed in
writing by the carrier.
