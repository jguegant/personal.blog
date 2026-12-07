#!/usr/bin/env python3
"""Convert the Taiwan trip GPX files into per-day GeoJSON for the blog map.

Reads days-layout.md (day / mode / file / garmin structure) and the .gpx files
next to it, and writes:

  content/images/taiwan-trip/data/days.json          manifest for the map JS
  content/taiwan-trip/data/geojson/<file>.geojson one Feature per GPX leg,
                                                      properties: mode, name,
                                                      garmin, times[]

Usage: python3 convert.py   (from this directory)
"""
import json
import os
import re
import shutil
import xml.etree.ElementTree as ET
from datetime import datetime

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, '..', '..', 'content', 'taiwan-trip', 'data')
NS = '{http://www.topografix.com/GPX/1/1}'


def parse_layout(path):
    """Parse days-layout.md into [{day, date, legs: [{mode, file, garmin}]}]."""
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
                cur_leg = {'mode': m.group(1).lower(), 'gpx': None, 'tcx': None, 'garmin': None}
                cur_day['legs'].append(cur_leg)
                continue
            m = re.match(r'-\s*GPX:\s*(\S+)', line)
            if m and cur_leg is not None:
                cur_leg['gpx'] = m.group(1)
                continue
            m = re.match(r'-\s*TCX:\s*(\S+)', line)
            if m and cur_leg is not None:
                cur_leg['tcx'] = m.group(1)
                continue
            m = re.match(r'-\s*Garmin:\s*(\S+)', line)
            if m and cur_leg is not None:
                cur_leg['garmin'] = m.group(1)
    return days


def gpx_to_feature(path, mode, garmin):
    tree = ET.parse(path)
    root = tree.getroot()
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
    # if some points lack time, drop times entirely (stats fall back to distance/elevation only)
    if any(t is None for t in times):
        times = []
    return {
        'type': 'Feature',
        'properties': {'mode': mode, 'name': name, 'garmin': garmin, 'times': times},
        'geometry': {'type': 'LineString', 'coordinates': coords},
    }


TCX_NS = '{http://www.garmin.com/xmlschemas/TrainingCenterDatabase/v2}'
TPX_NS = '{http://www.garmin.com/xmlschemas/ActivityExtension/v2}'
LX_NS = TPX_NS  # LX extension shares the ActivityExtension/v2 namespace


def tcx_stats(path):
    """Per-trackpoint stats from a Garmin TCX: avg/max/moving-avg speed (m/s in TPX
    extension), avg/max heart rate, duration. Moving avg = distance / time spent
    on segments faster than 2 km/h (excludes pauses, like Garmin's 'moving avg')."""
    import math
    root = ET.parse(path).getroot()
    speeds, hrs, times, coords = [], [], [], []
    for tp in root.iter(TCX_NS + 'Trackpoint'):
        t = tp.find(TCX_NS + 'Time')
        pos = tp.find(f'{TCX_NS}Position')
        if t is not None and pos is not None:
            lat = pos.find(TCX_NS + 'LatitudeDegrees')
            lon = pos.find(TCX_NS + 'LongitudeDegrees')
            if lat is not None and lon is not None:
                times.append(t.text)
                coords.append((float(lat.text), float(lon.text)))
        hr = tp.find(f'{TCX_NS}HeartRateBpm/{TCX_NS}Value')
        if hr is not None:
            hrs.append(int(hr.text))
        ext = tp.find(f'{TCX_NS}Extensions/{TPX_NS}TPX')
        if ext is not None:
            s = ext.find(TPX_NS + 'Speed')
            if s is not None:
                speeds.append(float(s.text) * 3.6)  # m/s -> km/h
    dur = None
    if len(times) > 1:
        dur = (datetime.fromisoformat(times[-1].replace('Z', '+00:00'))
               - datetime.fromisoformat(times[0].replace('Z', '+00:00'))).total_seconds()

    # Lap-level official values: MaximumSpeed, LX AvgSpeed (= Garmin's moving avg),
    # AverageHeartRateBpm/MaximumHeartRateBpm, DistanceMeters/TotalTimeSeconds.
    lap_max = lap_moving = lap_avg_hr = lap_max_hr = lap_dist = lap_time = None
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
        ahr = lap.find(f'{TCX_NS}AverageHeartRateBpm/{TCX_NS}Value')
        if ahr is not None and ahr.text and ahr.text.strip():
            lap_avg_hr = int(ahr.text)
        mhr = lap.find(f'{TCX_NS}MaximumHeartRateBpm/{TCX_NS}Value')
        if mhr is not None and mhr.text and mhr.text.strip():
            lap_max_hr = int(mhr.text)
        lx_avg = lap.find(f'{TCX_NS}Extensions/{LX_NS}LX/{LX_NS}AvgSpeed')
        if lx_avg is not None:
            lap_moving = (lap_moving or 0) + float(lx_avg.text) * 3.6
    n_laps = len(list(root.iter(TCX_NS + 'Lap')))
    if n_laps and lap_moving is not None:
        lap_moving = lap_moving / n_laps

    return {
        'avg_kmh': round((lap_dist / 1000) / (lap_time / 3600), 1) if lap_dist and lap_time else (round(sum(speeds) / len(speeds), 1) if speeds else None),
        'max_kmh': round(lap_max, 1) if lap_max else (round(max(speeds), 1) if speeds else None),
        'moving_avg_kmh': round(lap_moving, 1) if lap_moving else None,
        'avg_hr': lap_avg_hr or (round(sum(hrs) / len(hrs)) if hrs else None),
        'max_hr': lap_max_hr or (max(hrs) if hrs else None),
        'duration_s': round(lap_time) if lap_time else (round(dur) if dur else None),
    }


def main():
    days = parse_layout(os.path.join(HERE, 'days-layout.md'))
    legs_dir = os.path.join(OUT, 'geojson')
    raw_dir = os.path.join(OUT, 'raw')
    os.makedirs(legs_dir, exist_ok=True)
    shutil.rmtree(raw_dir, ignore_errors=True)  # drop stale recordings (e.g. train legs)
    os.makedirs(raw_dir, exist_ok=True)

    manifest = []
    for day in days:
        entry = {'id': f'day-{day["n"]}', 'n': day['n'], 'legs': []}
        for leg in day['legs']:
            if not leg['gpx']:
                continue
            # publish the raw recording (bike legs only) alongside the derived data
            if leg['mode'] == 'bike':
                shutil.copy(os.path.join(HERE, leg['gpx']), os.path.join(raw_dir, leg['gpx']))
                if leg['tcx']:
                    shutil.copy(os.path.join(HERE, leg['tcx']), os.path.join(raw_dir, leg['tcx']))
            feat = gpx_to_feature(os.path.join(HERE, leg['gpx']), leg['mode'], leg['garmin'])
            base = os.path.splitext(leg['gpx'])[0]
            if leg['tcx']:
                feat['properties']['stats'] = tcx_stats(os.path.join(HERE, leg['tcx']))
            with open(os.path.join(legs_dir, base + '.geojson'), 'w') as f:
                json.dump({'type': 'FeatureCollection', 'features': [feat]}, f)
            entry['legs'].append({'file': base, 'mode': leg['mode'], 'garmin': leg['garmin'],
                                  'gpx': 'taiwan-trip/data/raw/' + leg['gpx'] if leg['mode'] == 'bike' else None,
                                  'tcx': 'taiwan-trip/data/raw/' + leg['tcx'] if leg['mode'] == 'bike' and leg['tcx'] else None})
        manifest.append(entry)

    with open(os.path.join(OUT, 'days.json'), 'w') as f:
        start = next((d['date'] for d in days if d['date']), None)
        json.dump({'start_date': start, 'days': manifest}, f, indent=1)  # totals attached below

    # per-day + trip summary, printed as markdown and written to trip-summary.json
    import math

    def leg_stats(coords, times):
        dist = gain = loss = max_kmh = 0.0
        have_times = len(times) == len(coords) and len(times) > 1
        dur = None
        moving_time = 0.0
        for i in range(1, len(coords)):
            a, b = coords[i - 1], coords[i]
            R = 6371000
            dlat = math.radians(b[1] - a[1]); dlon = math.radians(b[0] - a[0])
            h = math.sin(dlat/2)**2 + math.cos(math.radians(a[1]))*math.cos(math.radians(b[1]))*math.sin(dlon/2)**2
            seg = 2 * R * math.asin(math.sqrt(h))
            dist += seg
            if len(a) > 2 and len(b) > 2:
                d = b[2] - a[2]
                gain += max(d, 0); loss += max(-d, 0)
            if have_times:
                dt = (datetime.fromisoformat(times[i]) - datetime.fromisoformat(times[i - 1])).total_seconds()
                if dt > 0:
                    kmh = (seg/1000)/(dt/3600)
                    if kmh < 150:
                        max_kmh = max(max_kmh, kmh)
                    if kmh > 2:
                        moving_time += dt
        if have_times:
            dur = (datetime.fromisoformat(times[-1]) - datetime.fromisoformat(times[0])).total_seconds()
        moving_avg = (dist/1000)/(moving_time/3600) if have_times and moving_time > 0 else None
        return dist/1000, gain, loss, dur, (dist/1000)/(dur/3600) if dur else None, max_kmh if have_times else None, moving_avg

    summary = {'days': [], 'totals': {}}
    tot = {'bike': 0.0, 'train': 0.0, 'subway': 0.0, 'gain': 0.0, 'loss': 0.0}
    print('| Day | Bike km | Elev. gain | Elev. loss | Avg km/h | Mov. avg km/h | Max km/h |')
    print('|-----|--------:|-----------:|-----------:|---------:|--------------:|---------:|')
    for day, entry in zip(days, manifest):
        bike_km = gain = loss = 0.0
        speeds, maxes, moving, dur = [], [], [], 0.0
        for leg in entry['legs']:
            with open(os.path.join(legs_dir, leg['file'] + '.geojson')) as f:
                feat = json.load(f)['features'][0]
            km, g, l, d, avg, mx, moving_avg = leg_stats(feat['geometry']['coordinates'], feat['properties'].get('times', []))
            tcx = feat['properties'].get('stats')  # official Garmin stats win when present
            moving_avg = None
            if tcx:
                if tcx['avg_kmh'] is not None:
                    avg = tcx['avg_kmh']
                if tcx['max_kmh'] is not None:
                    mx = tcx['max_kmh']
                moving_avg = tcx.get('moving_avg_kmh')
            tot[leg['mode']] = tot.get(leg['mode'], 0.0) + km
            if leg['mode'] == 'bike':
                bike_km += km; gain += g; loss += l
                if avg: speeds.append(avg)
                if mx: maxes.append(mx)
                if moving_avg: moving.append(moving_avg)
                if d: dur += d
            # attach per-leg stats directly onto the manifest entry (single source)
            leg['km'] = round(km, 1)
            leg['gain'] = round(g)
            leg['loss'] = round(l)
            leg['avg_kmh'] = round(avg, 1) if avg else None
            leg['max_kmh'] = round(mx, 1) if mx else None
            leg['moving_avg_kmh'] = round(moving_avg, 1) if moving_avg else None
        tot['gain'] += gain; tot['loss'] += loss
        avg_day = (bike_km / (dur/3600)) if dur else None
        print(f'| {day["n"]} | {bike_km:.1f} | +{gain:.0f} m | -{loss:.0f} m | '
              f'{(avg_day or 0):.1f} | {(sum(moving)/len(moving) if moving else 0):.1f} | {(max(maxes) if maxes else 0):.1f} |')
    n_days = len(days)
    summary['totals'] = {
        'bike_km': round(tot['bike'], 1), 'train_km': round(tot.get('train', 0), 1),
        'subway_km': round(tot.get('subway', 0), 1),
        'avg_day_km': round(tot['bike']/n_days, 1),
        'gain': round(tot['gain']), 'loss': round(tot['loss']),
    }
    with open(os.path.join(OUT, 'days.json')) as f:
        manifest_doc = json.load(f)
    manifest_doc['totals'] = summary['totals']
    # per-leg stats were attached to manifest_doc['days'][].legs[] above; rewrite with them
    for day_entry, src_day in zip(manifest_doc['days'], manifest):
        for dst_leg, src_leg in zip(day_entry['legs'], src_day['legs']):
            for k in ('km', 'gain', 'loss', 'avg_kmh', 'max_kmh', 'moving_avg_kmh'):
                if k in src_leg:
                    dst_leg[k] = src_leg[k]
    with open(os.path.join(OUT, 'days.json'), 'w') as f:
        json.dump(manifest_doc, f, indent=1)
    print('\nTrip totals:', json.dumps(summary['totals']))
    print(f'wrote {OUT}')


if __name__ == '__main__':
    main()
