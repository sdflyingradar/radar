"""The pressure-pattern score: the San Diego day score as predicted from the LAX-DAG pressure gradient alone.

A ridge regression on ~50 measures of each local day's hourly gradient (levels, size, hours in bands, slopes and
changes, jumpiness, a 24 h cycle fit, multi-day swing, time since the last Santa Ana), trained on every archived day
that has an observed gradient and a day score as the radar said it on the day. Writes data/pressure_score.json:
  {"YYYY-MM-DD": {"p": 2.9, "k": "test" | "fit" | "fc"}, ..., "_meta": {...}}
  test: a past day predicted by a model fitted without it (leave-one-out: an honest look back)
  fit:  a past day without its own score (not in training), from the model fitted on all
  fc:   a coming day, from the models' forecast gradient (their median), joined to the observed record
For looking at, beside the day score; it changes no score."""
import json
import math
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

import numpy as np

ROOT = Path(__file__).resolve().parents[1] / "data"
LA = ZoneInfo("America/Los_Angeles")


def hourly():
    """Observed gradient by UTC hour, then the models' median for the hours not yet observed."""
    obs = {k: float(v) for k, v in json.loads((ROOT / "gradient_obs.json").read_text())["hourly"].items()}
    g = json.loads((ROOT / "gradient.json").read_text())
    obs.update({k: float(v) for k, v in (g.get("obs") or {}).items()})
    fc = {}
    for m in (g.get("models") or {}).values():
        for k, v in (m.get("hourly") or {}).items():
            if v is not None:
                fc.setdefault(k, []).append(float(v))
    last = max(obs) if obs else ""
    out = dict(obs)
    for k, vs in fc.items():
        if k > last:
            out[k] = float(np.median(vs))
    return out, last


def day_hours(d):
    start = datetime.combine(d, datetime.min.time(), tzinfo=LA).astimezone(timezone.utc)
    return [(start + timedelta(hours=i)).strftime("%Y-%m-%dT%H") for i in range(24)]


def series(H, d, a=0, b=24, shift=0):
    hs = day_hours(d + timedelta(days=shift))[a:b]
    return np.array([H.get(h, np.nan) for h in hs], float)


def slope(y):
    t = np.arange(len(y), dtype=float)
    ok = ~np.isnan(y)
    if ok.sum() < 4:
        return np.nan
    return float(np.polyfit(t[ok], y[ok], 1)[0])


def features(H, d):
    x = series(H, d)
    ok = ~np.isnan(x)
    if ok.sum() < 18:
        return None
    v, hrs = x[ok], np.arange(24)[ok]
    mid = x[10:17][~np.isnan(x[10:17])]
    f = {}
    f["mean"], f["mid"], f["median"] = v.mean(), mid.mean() if len(mid) else np.nan, np.median(v)
    f["min"], f["max"], f["range"], f["std"] = v.min(), v.max(), v.max() - v.min(), v.std(ddof=1)
    f["iqr"] = np.percentile(v, 75) - np.percentile(v, 25)
    for hr in (0, 3, 6, 9, 12, 15, 18, 21):
        f[f"at{hr}"] = x[hr]
    f["absmean"], f["absmid"], f["absmin"], f["meanabs"] = abs(v.mean()), abs(f["mid"]), abs(v.min()), np.abs(v).mean()
    f["h_lt2"], f["h_lt4"], f["h_gt2"], f["h_win"] = (v < -2).sum(), (v < -4).sum(), (v > 2).sum(), (np.abs(v) <= 2).sum()
    f["win_share"] = (np.abs(mid) <= 2).mean() if len(mid) else np.nan
    f["slope"], f["slope_night"], f["slope_am"], f["slope_pm"] = slope(x), slope(x[0:7]), slope(x[6:13]), slope(x[12:19])
    f["chg_6_16"], f["chg_9_15"] = x[16] - x[6], x[15] - x[9]
    dv = np.diff(x)
    dv = dv[~np.isnan(dv)]
    f["rise_max"], f["drop_max"], f["jump"] = (dv.max(), dv.min(), np.abs(dv).mean()) if len(dv) else (np.nan,) * 3
    f["reversals"] = int((np.diff(np.sign(dv)) != 0).sum()) if len(dv) > 1 else np.nan
    t = hrs.astype(float)
    f["curv"] = np.polyfit(t, v, 2)[0]
    f["wobble"] = np.std(v - np.polyval(np.polyfit(t, v, 1), t))
    f["h_min"], f["h_max"] = hrs[np.argmin(v)], hrs[np.argmax(v)]
    A = np.c_[np.ones_like(t), np.sin(2 * np.pi * t / 24), np.cos(2 * np.pi * t / 24)]   # 24 h cycle, least squares
    c, *_ = np.linalg.lstsq(A, v, rcond=None)
    res = v - A @ c
    f["cyc_amp"], f["cyc_r2"] = math.hypot(c[1], c[2]), 1 - res.var() / v.var() if v.var() > 0 else np.nan
    f["cyc_peak"] = (math.degrees(math.atan2(c[1], c[2])) / 15) % 24
    pv = series(H, d, shift=-1)
    pv = pv[~np.isnan(pv)]
    if len(pv) >= 12:
        f["prev_mean"], f["prev_min"], f["chg_prev"] = pv.mean(), pv.min(), v.mean() - pv.mean()
        pe = series(H, d, 18, 24, -1)
        f["prev_eve"] = np.nanmean(pe) if (~np.isnan(pe)).any() else np.nan
    f["night"] = np.nanmean(x[0:7])
    p2 = series(H, d, shift=-2)
    if (~np.isnan(p2)).sum() >= 12:
        f["chg_2d"] = v.mean() - np.nanmean(p2)
    w3 = np.concatenate([series(H, d, shift=k) for k in (-2, -1, 0)])
    if (~np.isnan(w3)).sum() >= 40:
        f["mean3"], f["slope3"] = np.nanmean(w3), slope(w3) * 24
    w7 = np.concatenate([series(H, d, shift=k) for k in range(-6, 1)])
    if (~np.isnan(w7)).sum() >= 100:
        f["anom7"], f["std7"] = v.mean() - np.nanmean(w7), np.nanstd(w7, ddof=1)
    back = [d - timedelta(days=k) for k in range(0, 15)]
    since = 14.0
    for k, dd in enumerate(back):
        s = series(H, dd)
        if (s < -4).any():
            since = float(k)
            break
    f["since_sa"] = since
    return f


def ridge_fit(X, y, alpha):
    mu, sd = X.mean(0), X.std(0)
    sd[sd == 0] = 1
    Z = (X - mu) / sd
    b = np.linalg.solve(Z.T @ Z + alpha * np.eye(Z.shape[1]), Z.T @ (y - y.mean()))
    return mu, sd, b, y.mean()


def ridge_pred(m, X):
    mu, sd, b, c = m
    return ((X - mu) / sd) @ b + c


def main():
    H, last_obs = hourly()
    ds = json.loads((ROOT / "dayscore.json").read_text())
    first = min(H)[:10]
    d0 = date.fromisoformat(first) + timedelta(days=7)
    d1 = datetime.now(LA).date() + timedelta(days=8)
    F, d = {}, d0
    while d <= d1:
        f = features(H, d)
        if f:
            F[d.isoformat()] = f
        d += timedelta(days=1)
    names = sorted({k for f in F.values() for k in f})
    X_all = {k: np.array([F[k].get(n, np.nan) for n in names], float) for k in F}
    today = datetime.now(LA).date().isoformat()
    train = [k for k in F if k < today and k in ds and ds[k].get("obs") and all(h <= last_obs for h in day_hours(date.fromisoformat(k)))]
    if len(train) < 20:
        print("pressure score: too few days to train", len(train))
        return
    X = np.array([X_all[k] for k in train])
    med = np.nanmedian(X, 0)
    fill = lambda M: np.where(np.isnan(M), med, M)
    X = fill(X)
    y = np.array([ds[k]["s"] for k in train], float)
    # penalty by leave-one-out (closed form for ridge on standardized inputs)
    best = None
    for alpha in np.logspace(-1, 3.5, 30):
        mu, sd, b, c = ridge_fit(X, y, alpha)
        Z = (X - mu) / sd
        Hm = Z @ np.linalg.solve(Z.T @ Z + alpha * np.eye(Z.shape[1]), Z.T)
        r = (y - y.mean()) - Hm @ (y - y.mean())
        loo = r / (1 - np.diag(Hm) - 1 / len(y))
        mse = float((loo ** 2).mean())
        if best is None or mse < best[0]:
            best = (mse, alpha)
    alpha = best[1]
    out = {}
    for i, k in enumerate(train):                       # honest look back: each day without itself
        keep = np.arange(len(train)) != i
        m = ridge_fit(X[keep], y[keep], alpha)
        out[k] = {"p": round(float(np.clip(ridge_pred(m, X[i:i + 1])[0], 1, 5)), 2), "k": "test"}
    m = ridge_fit(X, y, alpha)
    for k in F:
        if k in out:
            continue
        p = float(np.clip(ridge_pred(m, fill(X_all[k][None, :]))[0], 1, 5))
        out[k] = {"p": round(p, 2), "k": "fc" if k >= today else "fit"}
    tp = np.array([out[k]["p"] for k in train])
    r2 = 1 - ((y - tp) ** 2).sum() / ((y - y.mean()) ** 2).sum()
    out["_meta"] = {"trained_days": len(train), "measures": len(names), "alpha": round(float(alpha), 1),
                    "loo_r2": round(float(r2), 2), "loo_mae": round(float(np.abs(y - tp).mean()), 2),
                    "made": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%MZ")}
    (ROOT / "pressure_score.json").write_text(json.dumps(dict(sorted(out.items())), separators=(",", ":")))
    print("pressure score:", out["_meta"])


if __name__ == "__main__":
    main()
