"""Data acquisition for funding-rate research.

Sources:
  Funding rates : Gate.io public REST API v4
    https://api.gateio.ws/api/v4/futures/usdt/funding_rate
    No authentication required.  Up to 1000 records per page.
    Supports `from`/`to` Unix timestamps (seconds).

  Spot OHLCV (1h) : CryptoCompare public REST API
    https://min-api.cryptocompare.com/data/v2/histohour
    No authentication required (free tier, ~50k req/day).
    Up to 2000 records per page, paginated via `toTs`.

  Spot OHLCV (5m) : Binance public data repository (S3)
    https://data.binance.vision/data/spot/monthly/klines/{sym}/5m/
    https://data.binance.vision/data/spot/daily/klines/{sym}/5m/
    No authentication required. Static zip files, not geo-blocked.
    Monthly files used for complete months; daily fallback for current month.
    Binance symbol convention: BTCUSDT, ETHUSDT.

Gate.io symbol convention: BTC_USDT, ETH_USDT.
CryptoCompare fsym convention: BTC, ETH (paired with USD).

Binance API (api.binance.com, HTTP 451) and Bybit (api.bybit.com, HTTP 403)
are geo-blocked from US IPs; the Binance S3 data bucket is not.

Gate.io funding settlements: 00:00, 08:00, 16:00 UTC (8-hour intervals).

Results are cached to ./cache/ as parquet files keyed by symbol + date range +
timeframe; subsequent runs load from disk.
"""
import io
import time
import zipfile
from calendar import monthrange
from datetime import datetime, date, timedelta, timezone
from pathlib import Path

import pandas as pd
import requests

CACHE_DIR = Path("cache")
CACHE_DIR.mkdir(exist_ok=True)

GATEIO_BASE    = "https://api.gateio.ws"
CRYPTOCMP_BASE = "https://min-api.cryptocompare.com"
BINANCE_DATA   = "https://data.binance.vision"

FUNDING_LIMIT = 1000   # Gate.io max per page
KLINE_LIMIT   = 2000   # CryptoCompare max per page

REQUEST_DELAY = 0.25   # seconds between pages

# Map short symbol → Binance USDT spot symbol
_BINANCE_SYM = {"BTC": "BTCUSDT", "ETH": "ETHUSDT"}


def _to_s(dt: datetime) -> int:
    """Convert datetime to Unix seconds (Gate.io uses seconds, not ms)."""
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return int(dt.timestamp())


def _from_s(s: int) -> pd.Timestamp:
    return pd.Timestamp(int(s), unit="s", tz="UTC")


def _from_ms(ms: int) -> pd.Timestamp:
    return pd.Timestamp(int(ms), unit="ms", tz="UTC")


def _cache_path(tag: str) -> Path:
    return CACHE_DIR / f"{tag}.parquet"


def fetch_funding_history(
    symbol: str,
    start: datetime,
    end: datetime,
) -> pd.DataFrame:
    """Pull complete funding-rate history for a USDT-perp from Gate.io.

    Gate.io /v4/futures/usdt/funding_rate paginates forward; we walk from
    `start` to `end` using the timestamp of the last returned record + 1s.

    Args:
        symbol : Gate.io linear perp symbol, e.g. "BTC_USDT"
        start  : inclusive start (UTC)
        end    : inclusive end   (UTC)

    Returns:
        DataFrame with column [funding_rate] indexed by funding_time (UTC-aware).
    """
    tag = f"{symbol}_funding_{start.strftime('%Y%m%d')}_{end.strftime('%Y%m%d')}"
    path = _cache_path(tag)
    if path.exists():
        print(f"  [cache] {path.name}")
        return pd.read_parquet(path)

    print(f"  [fetch] funding {symbol} {start.date()} → {end.date()} ...", end="", flush=True)
    start_s = _to_s(start)
    end_s   = _to_s(end)
    rows: list[dict] = []
    # Gate.io returns newest-first up to limit; walk backward from end to start
    cursor_end = end_s

    while True:
        resp = requests.get(
            f"{GATEIO_BASE}/api/v4/futures/usdt/funding_rate",
            params={
                "contract": symbol,
                "from":     start_s,
                "to":       cursor_end,
                "limit":    FUNDING_LIMIT,
            },
            timeout=30,
        )
        resp.raise_for_status()
        batch = resp.json()
        if not batch:
            break
        rows.extend(batch)
        # batch[-1] is the oldest record in this page
        oldest_t = int(batch[-1]["t"])
        if len(batch) < FUNDING_LIMIT or oldest_t <= start_s:
            break
        cursor_end = oldest_t - 1
        time.sleep(REQUEST_DELAY)

    print(f" {len(rows)} rows")

    df = pd.DataFrame(rows)
    df["funding_time"] = df["t"].apply(_from_s)
    df["funding_rate"] = df["r"].astype(float)
    df = (
        df[["funding_time", "funding_rate"]]
        .set_index("funding_time")
        .sort_index()
    )
    start_ts = pd.Timestamp(start).tz_localize("UTC") if start.tzinfo is None else pd.Timestamp(start).tz_convert("UTC")
    end_ts   = pd.Timestamp(end).tz_localize("UTC")   if end.tzinfo is None   else pd.Timestamp(end).tz_convert("UTC")
    df = df.loc[(df.index >= start_ts) & (df.index <= end_ts)]
    df.to_parquet(path)
    return df


def fetch_spot_bars(
    symbol: str,
    start: datetime,
    end: datetime,
    timeframe: str = "60",
) -> pd.DataFrame:
    """Pull spot OHLCV from CryptoCompare histohour.

    CryptoCompare returns pages ending at `toTs`; we walk backward from `end`
    to `start`, concatenating pages.

    Args:
        symbol    : CryptoCompare fsym (base asset), e.g. "BTC" or "ETH"
        start     : inclusive start (UTC)
        end       : inclusive end   (UTC)
        timeframe : only "60" (1-hour) supported by this function

    Returns:
        DataFrame with columns [open, high, low, close, volume]
        indexed by open_time (UTC-aware).
    """
    if timeframe != "60":
        raise ValueError("Only timeframe='60' (hourly) is supported")

    tag = f"{symbol}_spot_{timeframe}_{start.strftime('%Y%m%d')}_{end.strftime('%Y%m%d')}"
    path = _cache_path(tag)
    if path.exists():
        print(f"  [cache] {path.name}")
        return pd.read_parquet(path)

    print(f"  [fetch] spot {symbol} {timeframe}m {start.date()} → {end.date()} ...", end="", flush=True)
    start_s  = _to_s(start)
    end_s    = _to_s(end)
    rows: list[dict] = []
    cursor_end = end_s

    while cursor_end > start_s:
        resp = requests.get(
            f"{CRYPTOCMP_BASE}/data/v2/histohour",
            params={
                "fsym":  symbol,
                "tsym":  "USD",
                "limit": KLINE_LIMIT,
                "toTs":  cursor_end,
            },
            timeout=30,
        )
        resp.raise_for_status()
        data = resp.json()
        if data.get("Response") != "Success":
            raise RuntimeError(f"CryptoCompare error: {data.get('Message')}")
        batch = data["Data"]["Data"]
        if not batch:
            break
        # Filter to requested window before extending
        batch = [r for r in batch if r["time"] <= end_s]
        rows.extend(batch)
        oldest_t = int(batch[0]["time"])   # batch is oldest-first
        if len(batch) < KLINE_LIMIT or oldest_t <= start_s:
            break
        cursor_end = oldest_t - 3600       # step back one more hour
        time.sleep(REQUEST_DELAY)

    print(f" {len(rows)} rows")

    df = pd.DataFrame(rows)
    df["open_time"] = df["time"].apply(_from_s)
    for c in ("open", "high", "low", "close", "volumefrom"):
        df[c] = df[c].astype(float)
    df = df.rename(columns={"volumefrom": "volume"})
    df = (
        df[["open_time", "open", "high", "low", "close", "volume"]]
        .set_index("open_time")
        .sort_index()
        .loc[
            (pd.Timestamp(start).tz_localize("UTC") if start.tzinfo is None else pd.Timestamp(start).tz_convert("UTC")):
            (pd.Timestamp(end).tz_localize("UTC")   if end.tzinfo is None   else pd.Timestamp(end).tz_convert("UTC"))
        ]
    )
    df = df[~df.index.duplicated(keep="first")]
    df.to_parquet(path)
    return df


def _parse_binance_zip(content: bytes) -> pd.DataFrame:
    with zipfile.ZipFile(io.BytesIO(content)) as zf:
        with zf.open(zf.namelist()[0]) as f:
            df = pd.read_csv(
                f, header=None,
                names=["open_time", "open", "high", "low", "close", "volume",
                       "close_time", "quote_vol", "n_trades",
                       "taker_buy_vol", "taker_buy_quote_vol", "ignore"],
            )
    # Binance switched from ms to µs timestamps in files from ~2025 onward.
    # Detect: values > 1e13 are microseconds (16 digits); otherwise milliseconds.
    ts_unit = "us" if int(df["open_time"].iloc[0]) > 1e13 else "ms"
    df["open_time"] = pd.to_datetime(df["open_time"], unit=ts_unit, utc=True)
    for c in ("open", "high", "low", "close", "volume"):
        df[c] = df[c].astype(float)
    return df[["open_time", "open", "high", "low", "close", "volume"]]


def fetch_spot_bars_5m(
    symbol: str,
    start: datetime,
    end: datetime,
) -> pd.DataFrame:
    """Pull 5-minute spot OHLCV from Binance public data repository (S3).

    Binance API is geo-blocked from US IPs; the S3 data bucket is not.
    Monthly files are used for complete months; daily files for any month
    that returns 404 (e.g. the current incomplete month).

    Args:
        symbol : short symbol, e.g. "BTC" or "ETH" (mapped to BTCUSDT/ETHUSDT)
        start  : inclusive start (UTC)
        end    : inclusive end   (UTC)

    Returns:
        DataFrame with columns [open, high, low, close, volume]
        indexed by open_time (UTC-aware), 5-minute resolution.
    """
    tag = f"{symbol}_spot_5_{start.strftime('%Y%m%d')}_{end.strftime('%Y%m%d')}"
    path = _cache_path(tag)
    if path.exists():
        print(f"  [cache] {path.name}")
        return pd.read_parquet(path)

    bsym = _BINANCE_SYM.get(symbol.upper(), symbol.upper() + "USDT")
    print(f"  [fetch] 5m {symbol} ({bsym}) {start.date()} → {end.date()} from Binance S3 …")

    dfs: list[pd.DataFrame] = []
    start_date = start.date()
    end_date   = end.date()

    # Walk month by month
    cur_year, cur_month = start_date.year, start_date.month
    end_year,  end_month  = end_date.year,  end_date.month

    while (cur_year, cur_month) <= (end_year, end_month):
        monthly_url = (
            f"{BINANCE_DATA}/data/spot/monthly/klines/{bsym}/5m/"
            f"{bsym}-5m-{cur_year:04d}-{cur_month:02d}.zip"
        )
        resp = requests.get(monthly_url, timeout=60)
        if resp.status_code == 200:
            dfs.append(_parse_binance_zip(resp.content))
            print(f"    {cur_year:04d}-{cur_month:02d} monthly OK ({len(resp.content)//1024}KB)",
                  end="\r", flush=True)
        else:
            # Fall back to daily files for this month
            days = monthrange(cur_year, cur_month)[1]
            for d in range(1, days + 1):
                day_dt = date(cur_year, cur_month, d)
                if day_dt < start_date or day_dt > end_date:
                    continue
                daily_url = (
                    f"{BINANCE_DATA}/data/spot/daily/klines/{bsym}/5m/"
                    f"{bsym}-5m-{day_dt}.zip"
                )
                dr = requests.get(daily_url, timeout=30)
                if dr.status_code == 200:
                    dfs.append(_parse_binance_zip(dr.content))
                time.sleep(0.05)

        # Advance month
        if cur_month == 12:
            cur_year, cur_month = cur_year + 1, 1
        else:
            cur_month += 1
        time.sleep(REQUEST_DELAY)

    print()
    if not dfs:
        raise RuntimeError(f"No 5m data fetched for {symbol}")

    df = (
        pd.concat(dfs, ignore_index=True)
        .set_index("open_time")
        .sort_index()
    )
    df = df[~df.index.duplicated(keep="first")]

    start_ts = (pd.Timestamp(start).tz_localize("UTC") if start.tzinfo is None
                else pd.Timestamp(start).tz_convert("UTC"))
    end_ts   = (pd.Timestamp(end).tz_localize("UTC")   if end.tzinfo is None
                else pd.Timestamp(end).tz_convert("UTC"))
    df = df.loc[start_ts:end_ts]

    print(f"    {len(df):,} bars total")
    df.to_parquet(path)
    return df
