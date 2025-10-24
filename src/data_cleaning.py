import pandas as pd
import numpy as np
import re

# ---------- Helper: parse money strings safely ----------
def parse_money(series):
    s = series.astype(str).str.strip()
    s = s.replace({'': np.nan, '-': np.nan, 'NaN': np.nan})
    s = s.str.replace(r'[\$,]', '', regex=True)
    s = s.str.replace(r'^\((.*)\)$', r'-\1', regex=True)  # convert (x) → -x
    return pd.to_numeric(s, errors='coerce')


# ---------- Load market sheet ----------
def load_market_sheet(xls, sheet):
    hdr = 8  # header row from your dataset
    df = pd.read_excel(xls, sheet_name=sheet, header=hdr)
    df.columns = [str(c).strip() for c in df.columns]

    # Normalize columns depending on market
    if sheet.upper() == 'ERCOT':
        rename_map = {
            'RT Busbar': 'RT Busbar',
            'RT Hub': 'RT Hub',
            'DA Busbar': 'DA Busbar',
            'DA Hub': 'DA Hub'
        }
    else:
        # MISO & CAISO lack RT prefix
        rename_map = {
            'Busbar': 'RT Busbar',
            'Hub': 'RT Hub',
            'DA Busbar': 'DA Busbar',
            'DA Hub': 'DA Hub'
        }
    df = df.rename(columns=rename_map)

    # Historical + forward split
    hist_cols = ['Date','HE','P/OP','Gen','RT Busbar','RT Hub','DA Busbar','DA Hub']
    hist = df[hist_cols].copy().dropna(how='all')

    fwd = pd.DataFrame()
    for cand in ['Unnamed: 10','Forward Date','Month']:
        if cand in df.columns:
            date_col = cand
            break
    else:
        date_col = None

    if date_col and 'Peak' in df.columns and 'Off Peak' in df.columns:
        fwd = df[[date_col,'Peak','Off Peak']].dropna(how='all')
        fwd = fwd.rename(columns={date_col:'Month'})

    hist['market'] = sheet.upper()
    fwd['market'] = sheet.upper()
    return hist, fwd


# ---------- Clean historical data ----------
def clean_hist(df):
    out = df.copy()

    # Parse numeric columns robustly
    for c in ['Gen','RT Busbar','RT Hub','DA Busbar','DA Hub','Busbar','Hub']:
        if c in out.columns:
            out[c] = parse_money(out[c])

    # Normalize missing RT prefix for MISO/CAISO
    if 'Busbar' in out.columns and 'RT Busbar' not in out.columns:
        out = out.rename(columns={'Busbar':'RT Busbar', 'Hub':'RT Hub'})

    # Date + hour
    out['Date'] = pd.to_datetime(out['Date'], errors='coerce')
    if 'HE' in out.columns:
        out['HE'] = pd.to_numeric(out['HE'], errors='coerce').astype('Int64')

    # Compute basis columns
    if {'RT Busbar','RT Hub'}.issubset(out.columns):
        out['RT_basis'] = out['RT Busbar'] - out['RT Hub']
    if {'DA Busbar','DA Hub'}.issubset(out.columns):
        out['DA_basis'] = out['DA Busbar'] - out['DA Hub']

    # Timestamp
    if 'HE' in out.columns:
        ts = out['Date'].dt.normalize() + pd.to_timedelta(out['HE'].astype('float'), unit='h')
        out['ts_he'] = ts
        out['ts'] = ts - pd.Timedelta(hours=1)
    else:
        out['ts'] = out['Date']

    # Peak/Off-Peak flag
    if 'P/OP' in out.columns:
        out['period'] = np.where(out['P/OP'].astype(str).str.upper().str.startswith('P'),'Peak','OffPeak')
    else:
        out['period'] = np.nan

    return out


# ---------- Clean forward data ----------
def clean_fwd(df):
    out = df.copy()
    if 'Month' in out.columns:
        out['Month'] = pd.to_datetime(out['Month'], errors='coerce')
    for c in ['Peak','Off Peak']:
        if c in out.columns:
            out[c] = pd.to_numeric(out[c], errors='coerce')
    return out
