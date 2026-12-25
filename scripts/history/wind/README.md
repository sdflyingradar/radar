How the stations on wind.html were chosen (Dec 2026). Run in order: windtest (model wind by height), windan (every station
against the free wind), windpick (ranking per launch), windfinal (live ones, four per launch), windmap (held-out test, writes
data/wind_stations.json; the launch limits `lim` are added by hand). Paths point at the workspace: `wd` = branch
`wind-data`, `hist` = branch `history`, `live.txt` = output of the "Wind stations live check" workflow.

## Second version (Dec 23)
- `driftall.py`: wind from circling in 2026 flights, the only measured free wind. Over 37 flown hours HRRR at that height reads 1.9 mph low; over 12 hours the club's Little Black sensor is within 1.8 mph (0.7 high).
- `spread.py`: each station on onshore and offshore hours separately.
- `windmap2.py`: writes `data/wind_stations.json`. Yardstick is the club launch sensor at Little Black and Horse, HRRR elsewhere; separate onshore/offshore tables.

## Third version (Dec 23): exposed stations only, raw readings, no model
- `exposed.py`: windy against neighbours, low gust factor. `venturi.py`: drops stations accelerated in one wind regime or whose direction is off or locked.
- Dropped for that: Banning Pass stations, Otay Mountain, Harrison Park, El Cap club sensor (direction ~60 deg off the area).
- Crestwood dropped later (its direction matched none of four Horse hours).
- The tables of `windmap.py` / `windmap2.py` are no longer used.
- Dec 23, later (`palomar.py`): Boucher Hill out (east-wind ratio 1.6 x west, direction 24-29 deg off), Poomacha in (1.74 / 2.30, 2-6 deg off, gust factor 1.84). Added Fruitvale for Valley Center and Miramar (KNKX; hourly).
- Dec 23 (`viejas_blossom.py`): Viejas in (1.35 / 1.42, no sign of a venturi), Ramona airport in for Simon Open Space (1.69 / 1.99, 8 km apart), Blossom Valley shown by request though partly sheltered (1.07 / 0.69). El Cap club sensor stays out (59 / 28 deg off).
- Dec 23 (`inland_warner.py`): Lake Mathews 881SE (1.47 / 1.75), Lakeview by Perris 265SE (1.30 / 1.87), French Valley airport KF70 (1.35 / 1.48) and Warners WARSD (1.68 / 1.89) in. Better but too late in the live feed (2-3 h): Lake Skinner and Lake Mathews RAWS, March ARB. The station named Warner Springs is only average (0.88 / 1.03).
- Dec 23 (`switch.py`): switching at Little Black, 2026. 21 offshore mornings, 10 turned west by 4 pm. Going calm (under 4 mph): 9 times, west after 7. Calm with the coast already west: 3 of 3. Shown as a note on live.html?lab.
- Dec 23 (`switch_features.py`, `switch_days.py`): a "Santa Ana" day with 10 kn or less at 850 hPa in the morning is tagged Switch day. 2026: 13 such days, none stayed offshore at Little Black (4 turned, 9 west all along); with more than 10 kn, 10 of 27 stayed offshore. The switching note on the live page was dropped.
- Dec 24 (`balloon_wind.py`, `balloon_compare.py`): first check against measured free wind, 325 Miramar balloons (4-5 pm, 2026) at each station's height. Chosen stations read about as strong as the balloon (median 0.92-1.02) against 0.48-0.69 for the rest, so the shelter filter works; but they follow its speed and direction no better than the rest. Doubtful: Ortega (1.48, faster on 62% of days), Warners (1.24), Hauser (1.14), Poomacha (r 0.13, direction within 45 deg on 42%). Boucher Hill does better than Poomacha (r 0.53, 70%). Only fair near Miramar; one time of day.
- Dec 25: no ground truth here: the balloon says little about ground and valley wind. The tests are hints; stations are picked by hand for a useful map. Boucher Hill back in, Poomacha out. Page text: "sheltered spots left out" (no venturi claim).
- Dec 25, added: Chihuahua Valley CHHSD (1.07 / 1.06, even in both winds; Sunshine Summit 42 deg off, Oak Grove stronger but NW two thirds of the time and 35 deg off, Sky Oaks best but not in the live feed), Anza Southeast SDAZE (1.55 / 1.18, gust factor 1.77; hourly and late, the RAWS Anza is 1.17 / 0.88 with 2.29), Hemet airport KHMT (1.62 / 1.08, gust factor 1.54; the utility stations in town 0.4-0.8 in east wind).
