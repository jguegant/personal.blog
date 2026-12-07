Title: Taiwan bike trip — Leaflet demo
Date: 2026-12-01 10:00
Category: BikeTrip
Tags: bike, map, taiwan, demo
Slug: taiwan-bike-trip-demo
Summary: Demo post showing a per-day interactive map of a Taiwan bike trip, rendered with Leaflet.

🇫🇷 Lire cet article en [français]({filename}/taiwan-trip/pages/leaflet-demo.fr.md).

This is a **demo post** with the real GPX traces of a 6-day bike trip around Taiwan
(Taipei → Gongliao → Luodong → Hualien → Changbin → Yuli → Zhiben → Dawu →
Fangliao → Kaohsiung), with train and subway legs. Use the dropdown to switch
days; each day is described in its own section below the map.

<div class="map-toolbar">
  <label for="leaflet-day-select">Day:</label>
  <select id="leaflet-day-select"></select>
  <span class="map-legend">
    <span><span class="swatch bike"></span>Bike</span>
    <span><span class="swatch train"></span>Train</span>
    <span><span class="swatch subway"></span>Subway</span>
  </span>
</div>
<div id="leaflet-map" class="bike-map" data-base="taiwan-trip/data/"></div>
<div id="leaflet-day-stats" class="map-stats"></div>
<div id="elevation-profile"></div>

## Trip summary

<div id="trip-summary-table" data-lang="en"></div>

<div id="trip-mode-totals"></div>


<link rel="stylesheet" href="{static}/third-party/leaflet/leaflet.css"/>
<link rel="stylesheet" href="{static}/taiwan-trip/scripts/map.css"/>
<script src="{static}/third-party/leaflet/leaflet.js"></script>
<script src="{static}/taiwan-trip/scripts/stats.js"></script>
<script src="{static}/taiwan-trip/scripts/leaflet-map.js"></script>

<a id="day-1"></a>

## Day 1 (2026-11-23) — Taipei → Gongliao

Subway across Taipei in the morning, then biking out to Gongliao.

Recordings: [GPX file](taiwan-trip/data/raw/01-taipei-gongliao.gpx) · [TCX file](taiwan-trip/data/raw/01-taipei-gongliao.tcx) · [Garmin](https://connect.garmin.com/app/activity/25170365217) · [FIT file](taiwan-trip/data/raw/01-taipei-gongliao.fit)

Hotel: [maps link](https://maps.app.goo.gl/ocVcYtRyQ9vDQ7Cu8)

<a id="day-2"></a>

## Day 2 — Gongliao → Luodong → Hualien

Long coastal ride to Luodong, then the train to Hualien.

Recordings: [GPX file](taiwan-trip/data/raw/02-gongliao-luodong.gpx) · [TCX file](taiwan-trip/data/raw/02-gongliao-luodong.tcx) · [Garmin](https://connect.garmin.com/app/activity/25181290060) · [FIT file](taiwan-trip/data/raw/02-gongliao-luodong.fit)

<a id="day-3"></a>

## Day 3 — Hualien → Changbin

Ride along the east coast.

Recordings: [GPX file](taiwan-trip/data/raw/04-hualien-changbin.gpx) · [TCX file](taiwan-trip/data/raw/04-hualien-changbin.tcx) · [Garmin](https://connect.garmin.com/app/activity/25193031300) · [FIT file](taiwan-trip/data/raw/04-hualien-changbin.fit)

<a id="day-4"></a>

## Day 4 — Changbin → Yuli → Zhiben

Inland through the rift valley, train to Zhiben, short ride to the hot spring.

Recordings: [GPX file 1](taiwan-trip/data/raw/05-changbin-yuli.gpx) · [TCX file 1](taiwan-trip/data/raw/05-changbin-yuli.tcx) · [GPX file 2](taiwan-trip/data/raw/07-zhiben-station-hotspring.gpx) · [TCX file 2](taiwan-trip/data/raw/07-zhiben-station-hotspring.tcx) · [Garmin 1](https://connect.garmin.com/app/activity/25202358656) · [Garmin 2](https://connect.garmin.com/app/activity/25203631753) · [FIT file 1](taiwan-trip/data/raw/05-changbin-yuli.fit) · [FIT file 2](taiwan-trip/data/raw/07-zhiben-station-hotspring.fit)

<a id="day-5"></a>

## Day 5 — Zhiben → Dawu → Fangliao

Southern leg to Dawu, then train to Fangliao.

Recordings: [GPX file](taiwan-trip/data/raw/08-zhiben-dawu.gpx) · [TCX file](taiwan-trip/data/raw/08-zhiben-dawu.tcx) · [Garmin](https://connect.garmin.com/app/activity/25213184629) · [FIT file](taiwan-trip/data/raw/08-zhiben-dawu.fit)

<a id="day-6"></a>

## Day 6 — Fangliao → Kaohsiung

Last ride into Kaohsiung, subway to the hotel.

Recordings: [GPX file](taiwan-trip/data/raw/10-fangliao-kaohsiung.gpx) · [TCX file](taiwan-trip/data/raw/10-fangliao-kaohsiung.tcx) · [Garmin](https://connect.garmin.com/app/activity/25221336012) · [FIT file](taiwan-trip/data/raw/10-fangliao-kaohsiung.fit)

