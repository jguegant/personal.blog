#!/usr/bin/env python3
"""Rebuild the Taiwan trip GeoJSON + stats from the published raw recordings.

Source of truth:
  content/taiwan-trip/data/days.json   manifest (days, legs, gpx/tcx/fit links)
  content/taiwan-trip/data/raw/        raw .gpx/.tcx/.fit recordings (published)

Outputs (into content/taiwan-trip/data/):
  days.json                            manifest, enriched with per-leg stats + fit links
  geojson/<leg>.geojson                one Feature per leg (mode, name, garmin, times, stats)

Bootstrap: if days.json is missing, it is created from days-layout.md next to
this script (GPX:/TCX:/FIT:/Garmin: entries). Run with the blog venv python
(fitparse is required for FIT moving-time stats):

  ../../.venv/bin/python convert.py
"""
import json
import math
import os
import re
import xml.etree.ElementTree as ET
from datetime import datetime

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.normpath(os.path.join(HERE, '..', 'content', 'taiwan-trip', 'data'))
RAW = os.path.join(DATA, 'raw')
GEOJSON = os.path.join(DATA, 'geojson')
NS = '{http://www.topografix.com/GPX/1/1}'
TCX_NS = '{http://www.garmin.com/xmlschemas/TrainingCenterDatabase/v2}'
LX_NS = '{http://www.garmin.com/xmlschemas/ActivityExtension/v2}'

try:
    import fitparse
except ImportError:
    fitparse = None


def parse_layout(path):
    days, cur_day, cur_leg = [], None, None
    with open(path) as f:
        for line in f:
            line = line.rstrip('\n')
            m = re.match(r'#\s*Day\s+(\d+)(?:\s*\(([^)]*)\))?\s*:?\s*$', line)
            if m:
                cur_day = {'n': int(m.group(1)), 'date': m.group(2) or '', 'legs': []}
                days.append(cur_day)
                cur_leg = None
                continue
            m = re.match(r'##\s*(\w+)\s*:?\s*$', line)
            if m and cur_day is not None:
                cur_leg = {'mode': m.group(1).lower(), 'gpx': None, 'tcx': None, 'fit': None, 'garmin': None}
                cur_day['legs'].append(cur_leg)
                continue
            for key in ('GPX', 'TCX', 'FIT', 'Garmin'):
                m = re.match(r'-\s*' + key + r':\s*(\S+)', line)
                if m and cur_leg is not None:
                    cur_leg[key.lower() if key != 'Garmin' else 'garmin'] = m.group(1)
    return days


def gpx_to_feature(path, mode, garmin):
    root = ET.parse(path).getroot()
    coords, times = [], []
    for trkpt in root.iter(NS + 'trkpt'):
        lat, lon = float(trkpt.get('lat')), float(trkpt.get('lon'))
        ele_el = trkpt.find(NS + 'ele')
        ele = float(ele_el.text) if ele_el is not None else None
        c = [round(lon, 6), round(lat, 6)] + ([round(ele, 1)] if ele is not None else [])
        coords.append(c)
        t = trkpt.find(NS + 'time')
        times.append(t.text if t is not None else None)
    name_el = root.find(f'{NS}trk/{NS}name')
    name = name_el.text if name_el is not None else os.path.basename(path)
    if any(t is None for t in times):
        times = []
    return {'type': 'Feature',
            'properties': {'mode': mode, 'name': name, 'garmin': garmin, 'times': times},
            'geometry': {'type': 'LineString', 'coordinates': coords}}


def tcx_stats(path):
    """Lap-level official values from a Garmin TCX."""
    root = ET.parse(path).getroot()
    lap_max = lap_dist = lap_time = None
    hrs = []
    for lap in root.iter(TCX_NS + 'Lap'):
        ms = lap.find(TCX_NS + 'MaximumSpeed')
        if ms is not None:
            lap_max = max(lap_max or 0, float(ms.text) * 3.6)
        d = lap.find(TCX_NS + 'DistanceMeters')
        if d is not None:
            lap_dist = (lap_dist or 0) + float(d.text)
        tt = lap.find(TCX_NS + 'TotalTimeSeconds')
        if tt is not None:
            lap_time = (lap_time or 0) + float(tt.text)
        for tag in ('AverageHeartRateBpm', 'MaximumHeartRateBpm'):
            v = lap.find(f'{TCX_NS}{tag}/{TCX_NS}Value')
            if v is not None and v.text and v.text.strip():
                hrs.append((tag, int(v.text)))
    return {'max_kmh': round(lap_max, 1) if lap_max else None,
            'avg_hr': next((v for t, v in hrs if t == 'AverageHeartRateBpm'), None),
            'max_hr': next((v for t, v in hrs if t == 'MaximumHeartRateBpm'), None),
            'elapsed_s': round(lap_time) if lap_time else None,
            'distance_m': round(lap_dist, 1) if lap_dist else None}


def fit_stats(path):
    """Stats from the FIT file. Garmin's web 'avg moving speed' is the mean of the
    per-second speed samples while moving (not distance/moving-time), so we compute
    mean enhanced_speed over records faster than 3 km/h to match it."""
    if fitparse is None:
        return None
    f = fitparse.FitFile(path)
    speeds = []
    for m in f.get_messages(name='record'):
        v = {fld.name: fld.value for fld in m.fields}
        s = v.get('enhanced_speed') or v.get('speed')
        if s is not None:
            speeds.append(s * 3.6)
    moving = [s for s in speeds if s > 3]
    for m in f.get_messages(name='session'):
        v = {fld.name: fld.value for fld in m.fields if fld.value is not None}
        dist = v.get('total_distance')
        timer = v.get('total_timer_time')
        if dist and timer:
            return {'moving_avg_kmh': round(sum(moving) / len(moving), 1) if moving else None,
                    'moving_s': round(timer),
                    'elapsed_s': round(v.get('total_elapsed_time') or 0) or None,
                    'distance_km': round(dist / 1000, 1),
                    'calories': v.get('total_calories'),
                    'avg_hr': v.get('avg_heart_rate'),
                    'max_hr': v.get('max_heart_rate'),
                    'avg_cadence': v.get('avg_cadence'),
                    'max_kmh': round(v['max_speed'] * 3.6, 1) if v.get('max_speed') else None}
    return None


def haversine_km(coords, times):
    dist = gain = loss = 0.0
    have_times = len(times) == len(coords) and len(times) > 1
    dur = moving_s = 0.0
    for i in range(1, len(coords)):
        a, b = coords[i - 1], coords[i]
        dlat = math.radians(b[1] - a[1]); dlon = math.radians(b[0] - a[0])
        h = math.sin(dlat / 2) ** 2 + math.cos(math.radians(a[1])) * math.cos(math.radians(b[1])) * math.sin(dlon / 2) ** 2
        seg = 2 * 6371000 * math.asin(math.sqrt(h))
        dist += seg
        if len(a) > 2 and len(b) > 2:
            d = b[2] - a[2]
            gain += max(d, 0); loss += max(-d, 0)
        if have_times:
            dt = (datetime.fromisoformat(times[i]) - datetime.fromisoformat(times[i - 1])).total_seconds()
            if dt > 0:
                dur += dt
                if (seg / 1000) / (dt / 3600) > 2:
                    moving_s += dt
    return dist / 1000, gain, loss, dur, moving_s


def main():
    os.makedirs(GEOJSON, exist_ok=True)
    manifest_path = os.path.join(DATA, 'days.json')
    layout = os.path.join(HERE, 'days-layout.md')
    if os.path.exists(manifest_path):
        doc = json.load(open(manifest_path))
        days = doc['days']
        start_date = doc.get('start_date')
    else:
        assert os.path.exists(layout), 'need days.json or days-layout.md'
        raw_days = parse_layout(layout)
        start_date = next((d['date'] for d in raw_days if d['date']), None)
        days = [{'id': f'day-{d["n"]}', 'n': d['n'],
                 'legs': [{'file': os.path.splitext(l['gpx'])[0], 'mode': l['mode'], 'garmin': l['garmin'],
                           'gpx': l['gpx'], 'tcx': l['tcx'], 'fit': l.get('fit')} for l in d['legs'] if l['gpx']]}
                for d in raw_days]

    tot = {}
    for day in days:
        for leg in day['legs']:
            base = leg['file']
            gpx_path = os.path.join(RAW, base + '.gpx')
            existing = os.path.join(GEOJSON, base + '.geojson')
            if os.path.exists(gpx_path):
                feat = gpx_to_feature(gpx_path, leg['mode'], leg.get('garmin'))
            elif os.path.exists(existing):
                # leg not published in raw/ (e.g. train): reuse existing derived geojson
                feat = json.load(open(existing))['features'][0]
                feat['properties'].setdefault('mode', leg['mode'])
            else:
                raise FileNotFoundError(f'no source for leg {base}: {gpx_path} / {existing}')
            km, gain, loss, dur, moving_s = haversine_km(
                feat['geometry']['coordinates'], feat['properties']['times'])
            leg['km'] = round(km, 1)
            leg['gain'] = round(gain)
            leg['loss'] = round(loss)
            # official stats: FIT moving time, TCX max speed / HR
            fit_path = os.path.join(RAW, base + '.fit')
            if os.path.exists(fit_path):
                leg['fit'] = f'taiwan-trip/data/raw/{base}.fit'
                fs = fit_stats(fit_path)
                if fs:
                    feat['properties']['stats'] = fs
                    leg['moving_avg_kmh'] = fs['moving_avg_kmh']
                    leg['moving_s'] = fs.get('moving_s')
            tcx_path = os.path.join(RAW, base + '.tcx')
            if os.path.exists(tcx_path):
                leg['tcx'] = f'taiwan-trip/data/raw/{base}.tcx'
                ts = tcx_stats(tcx_path)
                s = feat['properties'].setdefault('stats', {})
                s.update({k: v for k, v in ts.items() if v is not None})
                leg['max_kmh'] = ts['max_kmh'] or leg.get('max_kmh')
                leg['avg_hr'] = ts['avg_hr']
                leg['max_hr'] = ts['max_hr']
            leg.setdefault('avg_kmh', round(km / (dur / 3600), 1) if dur else None)
            leg.setdefault('moving_avg_kmh', round(km / (moving_s / 3600), 1) if moving_s else None)
            leg.setdefault('max_kmh', None)
            if leg['mode'] == 'bike' and not leg.get('gpx'):
                leg['gpx'] = f'taiwan-trip/data/raw/{base}.gpx'
            elif leg['mode'] != 'bike':
                leg['gpx'] = None  # only bike recordings are published
            with open(os.path.join(GEOJSON, base + '.geojson'), 'w') as f:
                json.dump({'type': 'FeatureCollection', 'features': [feat]}, f)
            t = tot.setdefault(leg['mode'], {'km': 0.0, 'gain': 0.0, 'loss': 0.0})
            t['km'] += km; t['gain'] += gain; t['loss'] += loss

    n = len(days)
    doc = {'start_date': start_date, 'days': days, 'totals': {
        'bike_km': round(tot.get('bike', {}).get('km', 0), 1),
        'train_km': round(tot.get('train', {}).get('km', 0), 1),
        'subway_km': round(tot.get('subway', {}).get('km', 0), 1),
        'avg_day_km': round(tot.get('bike', {}).get('km', 0) / n, 1) if n else 0,
        'gain': round(tot.get('bike', {}).get('gain', 0)),
        'loss': round(tot.get('bike', {}).get('loss', 0))}}
    with open(manifest_path, 'w') as f:
        json.dump(doc, f, indent=1)
    print('totals:', json.dumps(doc['totals']))
    print('wrote', DATA)


if __name__ == '__main__':
    main()
