Title: Voyage à vélo à Taïwan — démo Leaflet
Date: 2026-12-01 10:00
Category: BikeTrip
Tags: vélo, carte, taïwan, démo
Slug: voyage-velo-taiwan-demo
Lang: fr
Translation: true
Summary: Article de démo montrant la carte interactive par jour d'un voyage à vélo à Taïwan avec Leaflet.

🇬🇧 Read this article in [English]({filename}/taiwan-trip/pages/leaflet-demo.md).

Ceci est un **article de démo** avec les vraies traces GPX d'un voyage à vélo de
6 jours autour de Taïwan (Taipei → Gongliao → Luodong → Hualien → Changbin →
Yuli → Zhiben → Dawu → Fangliao → Kaohsiung), avec des tronçons en train et en
métro. Utilisez le menu déroulant pour changer de jour ; chaque jour est décrit
dans sa propre section sous la carte.

<div class="map-toolbar">
  <label for="leaflet-day-select">Jour :</label>
  <select id="leaflet-day-select"></select>
  <span class="map-legend">
    <span><span class="swatch bike"></span>Vélo</span>
    <span><span class="swatch train"></span>Train</span>
    <span><span class="swatch subway"></span>Métro</span>
  </span>
</div>
<div id="leaflet-map" class="bike-map" data-base="taiwan-trip/data/"></div>
<div id="leaflet-day-stats" class="map-stats"></div>
<div id="elevation-profile"></div>

## Récapitulatif du voyage

<div id="trip-summary-table" data-lang="fr"></div>

<div id="trip-mode-totals"></div>

<link rel="stylesheet" href="{static}/third-party/leaflet/leaflet.css"/>
<link rel="stylesheet" href="{static}/taiwan-trip/scripts/map.css"/>
<script src="{static}/third-party/leaflet/leaflet.js"></script>
<script src="{static}/taiwan-trip/scripts/stats.js"></script>
<script src="{static}/taiwan-trip/scripts/leaflet-map.js"></script>

<a id="day-1"></a>

## Jour 1 (2026-11-23) — Taipei → Gongliao

Métro à travers Taipei le matin, puis vélo jusqu'à Gongliao.

Enregistrements : [Fichier GPX](taiwan-trip/data/raw/01-taipei-gongliao.gpx) · [Fichier TCX](taiwan-trip/data/raw/01-taipei-gongliao.tcx) · [Garmin](https://connect.garmin.com/app/activity/25170365217) · [Fichier FIT](taiwan-trip/data/raw/01-taipei-gongliao.fit)

Hôtel : [lien maps](https://maps.app.goo.gl/ocVcYtRyQ9vDQ7Cu8)

<a id="day-2"></a>

## Jour 2 — Gongliao → Luodong → Hualien

Longue étape côtière jusqu'à Luodong, puis train jusqu'à Hualien.

Enregistrements : [Fichier GPX](taiwan-trip/data/raw/02-gongliao-luodong.gpx) · [Fichier TCX](taiwan-trip/data/raw/02-gongliao-luodong.tcx) · [Garmin](https://connect.garmin.com/app/activity/25181290060) · [Fichier FIT](taiwan-trip/data/raw/02-gongliao-luodong.fit)

<a id="day-3"></a>

## Jour 3 — Hualien → Changbin

Étape le long de la côte est.

Enregistrements : [Fichier GPX](taiwan-trip/data/raw/04-hualien-changbin.gpx) · [Fichier TCX](taiwan-trip/data/raw/04-hualien-changbin.tcx) · [Garmin](https://connect.garmin.com/app/activity/25193031300) · [Fichier FIT](taiwan-trip/data/raw/04-hualien-changbin.fit)

<a id="day-4"></a>

## Jour 4 — Changbin → Yuli → Zhiben

Dans les terres à travers la vallée du rift, train jusqu'à Zhiben, courte étape jusqu'aux sources chaudes.

Enregistrements : [Fichier GPX 1](taiwan-trip/data/raw/05-changbin-yuli.gpx) · [Fichier TCX 1](taiwan-trip/data/raw/05-changbin-yuli.tcx) · [Fichier GPX 2](taiwan-trip/data/raw/07-zhiben-station-hotspring.gpx) · [Fichier TCX 2](taiwan-trip/data/raw/07-zhiben-station-hotspring.tcx) · [Garmin 1](https://connect.garmin.com/app/activity/25202358656) · [Garmin 2](https://connect.garmin.com/app/activity/25203631753) · [Fichier FIT 1](taiwan-trip/data/raw/05-changbin-yuli.fit) · [Fichier FIT 2](taiwan-trip/data/raw/07-zhiben-station-hotspring.fit)

<a id="day-5"></a>

## Jour 5 — Zhiben → Dawu → Fangliao

Deuxième moitié sud jusqu'à Dawu, puis train jusqu'à Fangliao.

Enregistrements : [Fichier GPX](taiwan-trip/data/raw/08-zhiben-dawu.gpx) · [Fichier TCX](taiwan-trip/data/raw/08-zhiben-dawu.tcx) · [Garmin](https://connect.garmin.com/app/activity/25213184629) · [Fichier FIT](taiwan-trip/data/raw/08-zhiben-dawu.fit)

<a id="day-6"></a>

## Jour 6 — Fangliao → Kaohsiung

Dernière étape jusqu'à Kaohsiung, métro jusqu'à l'hôtel.

Enregistrements : [Fichier GPX](taiwan-trip/data/raw/10-fangliao-kaohsiung.gpx) · [Fichier TCX](taiwan-trip/data/raw/10-fangliao-kaohsiung.tcx) · [Garmin](https://connect.garmin.com/app/activity/25221336012) · [Fichier FIT](taiwan-trip/data/raw/10-fangliao-kaohsiung.fit)
