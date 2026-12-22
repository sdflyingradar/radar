How the stations on wind.html were chosen (Dec 2026). Run in order: windtest (model wind by height), windan (every station
against the free wind), windpick (ranking per launch), windfinal (live ones, four per launch), windmap (held-out test, writes
data/wind_stations.json; the launch limits `lim` are added by hand). Paths point at the workspace: `wd` = branch
`wind-data`, `hist` = branch `history`, `live.txt` = output of the "Wind stations live check" workflow.
