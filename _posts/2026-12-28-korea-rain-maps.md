---
title: "How Well Does Google's AI Rain Map See Korean Rain?"
subtitle: "Google DeepMind's PARDIG, NASA's IMERG and ECMWF's ERA5, checked hour by hour against 639 Korean rain gauges in two summers the AI never trained on, and against Han River flood gauges"
description: "At 639 Korean rain gauges in 2024-2025, Google DeepMind's PARDIG catches rain hours best (CSI 0.55 vs IMERG's 0.38) and loses the least in a downpour."
date: 2026-12-28 09:00:00 +0900
image: /img/posts/20261228/cover.png
thumb: /img/posts/20261228/thumb.jpg
image_alt: "A tilted 3D grid of rain-map cells over Seoul, each a block as tall as the rain the map put there, with thin glass gauge tubes standing among them; one orange tube rises far above its own short block."
tags: [PARDIG, Precipitation, Earth Observation]
---
In my [last post](/posts/korea-landslide-hazard/) I swapped one rain map for another under a
landslide model. Google DeepMind's [PARDIG](https://arxiv.org/abs/2611.13941), a global rain map
made by an AI model, went in where NASA's IMERG had been, and the same model caught more real
Korean landslides. That post ended on its own limit: it never checked PARDIG's rain against the
rain that actually fell in Korea. A model can rank landslides well for reasons that have little to
do with whether its rain is right, and anyone who wants to use PARDIG for something else (a crop
model, an insurance trigger, a flood app) needs the direct answer.

South Korea is a good place to get it. The Korea Meteorological Administration (KMA) runs about
700 rain gauges across the country, and reports each one's total for every hour. So
I took the free global rain maps a developer would actually reach for, read each one at every
gauge for every summer hour, and asked the question a user has: **which free rain map should I
use for Korea, and how far can I trust it when it really pours?**

The summers that matter most are 2024 and 2025. PARDIG learned from satellite radar through 2023,
so those two years are the honest test: rain it has never seen, at gauges it was never shown.

**Which map, for what:**

| If you need | Use | Because |
|---|---|---|
| hourly rain history, 2016 on | **PARDIG NRT** | it catches the most rain hours at every intensity, in years it never trained on |
| hourly rain history, 1999-2015 | **PARDIG LR** | on the years both cover, it scores within 0.03 of NRT |
| heavy-rain amounts | PARDIG, read as the wettest of the 3x3 cells around your point | every map reads a downpour low; this takes PARDIG from 3.1x low to 2.0x |
| a warning that a river is rising | a real-time gauge in the basin | PARDIG and IMERG Early see the rain as early as the gauges, but are published 4-5 h later; a gauge warns about 6 h ahead |

The rest of the post is the evidence for each row: what the four maps are, how often each one
sees rain, how hard it thinks it is raining, and what that buys a river watcher.

## Four rain maps and 639 gauges

The four maps are all free, global and hourly or finer, and each is built differently.

- **PARDIG NRT** (Google DeepMind) is an AI model that reads geostationary satellite images
  (Google's SatWeave mosaic, 11 channels) and ECMWF's HRES weather analysis and outputs a rain
  rate every 15 minutes on a 0.1-degree grid, about 10 km. It was trained on the rain measured by
  the radar on NASA's GPM satellite, so it is a radar-trained map that never needs the radar to
  fly overhead. It covers 2016 to now and lands on Cloud Storage a few hours after real time
  ([docs](https://developers.google.com/weathernext/guides/pardig)). **PARDIG LR** is its twin for
  history, 1999-2023, built from older inputs (ERA5, GridSat-B1, microwave sounders).
- **IMERG** (NASA) merges every microwave rain satellite that passes over and fills the gaps with
  infrared, on the same 0.1-degree grid every 30 minutes. *Early* is out about four hours after
  real time; *Final* comes months later, adjusted to monthly gauge totals.
- **ERA5** (ECMWF) is the reanalysis: a weather model rerun over the past with every observation
  fed in, hourly at 0.25 degrees. It is the default "rain at that time and place" in a lot of
  code, which is why it is here.

The ruler is KMA's network: its weather stations and automatic weather stations, read through
KMA's API Hub, June to September of each year. Each gauge's hour is the rain that fell in the hour
ending at the stated Korean time, and each map is read in the one cell that contains the gauge,
summed over the same hour. After quality control (missing hours, values that fail KMA's own quality
flags, lone spikes with no wet neighbour) 639 gauges have enough data for 2024-2025,
which makes 3.7 million gauge-hours. The checks, the timing alignment and the uncertainty
intervals (resampling whole days) are in [the repo](https://github.com/bzantium/korea-rain-maps).

The score is the critical success index (CSI): for "did it rain at least X mm in this hour?",
the hits divided by hits, misses and false alarms together. 1 is perfect, 0 is nothing right,
and correct "no rain" hours don't count, so a dry summer can't flatter a map.

## PARDIG catches the most rain hours

At 1 mm/h, the line between a dry hour and a real shower, PARDIG NRT scores 0.55 in 2024-2025.
IMERG Final, the best of the rest, scores 0.38; ERA5 0.35 and IMERG Early 0.33. That gap, 0.16
over IMERG Final, has an interval of 0.15-0.18, so it is not a lucky summer. It is close to the
gap the PARDIG paper found against Japan's radar (0.51 against 0.37), here on another country's
gauges.

<span class="only-light"><img src="/img/posts/20261228/csi_by_intensity.png" alt="Lines of CSI against rain intensity at 639 KMA gauges in 2024-2025: PARDIG NRT is highest at every intensity (0.55 at 1 mm/h, 0.21 at 10 mm/h, 0.13 at 30 mm/h), IMERG Final next (0.38, 0.16, 0.02), then IMERG Early and ERA5; one gauge predicting another in the same cell reaches 0.66 at 1 mm/h." loading="lazy"></span><span class="only-dark"><img src="/img/posts/20261228/csi_by_intensity-dark.png" alt="Lines of CSI against rain intensity at 639 KMA gauges in 2024-2025: PARDIG NRT is highest at every intensity (0.55 at 1 mm/h, 0.21 at 10 mm/h, 0.13 at 30 mm/h), IMERG Final next (0.38, 0.16, 0.02), then IMERG Early and ERA5; one gauge predicting another in the same cell reaches 0.66 at 1 mm/h." loading="lazy"></span>

The dashed line is how good any 10 km map could hope to be. Where two KMA gauges sit in the same
0.1-degree cell, I scored one against the other: even a real gauge a few kilometres away only
reaches 0.66 at 1 mm/h, because summer showers are smaller than a cell. PARDIG gets most of the
way to that line. IMERG Final stops a little past halfway.

The order holds as the rain gets harder, and the gap opens. At 10 mm/h PARDIG catches 0.21 to
IMERG Final's 0.16; at 30 mm/h, the kind of hour that floods a street, it is 0.13 against 0.02,
and the other maps barely register such hours at all. Two more checks point the same way. On
2021-2023, years PARDIG did train on, it scores 0.55 at 1 mm/h, the same as on the unseen years,
so the held-out result is not a drop from a memorised past. And when a map gets credit for a
downpour anywhere in a 50 km square that holds one (the fractions skill score), PARDIG scores 0.40
for 30 mm/h rain against IMERG Final's 0.08: it is not only nearer the gauge, it puts the
downpour in roughly the right place far more often.

## 136.5 mm at the gauge, 24 mm in the cell

Seeing that it rains is half of the job. The other half is the amount, and a downpour is where
every map struggles.

The evening of 8 August 2022, when Seoul flooded, is the test case. The KMA gauge at the
agency's own headquarters in Dongjak recorded 136.5 mm in the hour ending 21:00, the wettest
gauge-hour of the storm. Here is that hour on two maps, with all 74 KMA gauges in
the box drawn on the same colour scale:

<span class="only-light"><img src="/img/posts/20261228/seoul_map.png" alt="Two maps of the Seoul area for the hour ending 21:00 KST on 2022-08-08, with KMA gauges as circles on the same colour scale: gauges near Dongjak read up to 136.5 mm; PARDIG NRT's wettest cell is 40 mm and sits on the same band, IMERG Final's is 15 mm." loading="lazy"></span><span class="only-dark"><img src="/img/posts/20261228/seoul_map-dark.png" alt="Two maps of the Seoul area for the hour ending 21:00 KST on 2022-08-08, with KMA gauges as circles on the same colour scale: gauges near Dongjak read up to 136.5 mm; PARDIG NRT's wettest cell is 40 mm and sits on the same band, IMERG Final's is 15 mm." loading="lazy"></span>

PARDIG puts a band of heavy rain across the right part of the city, where the darkest gauges
are. But the cell that holds the Dongjak gauge reads 24 mm, and its wettest cell nearby 40 mm.
IMERG Final has a smear that peaks at 15 mm; ERA5 reads 6 mm at the gauge.

Part of that gap is not the maps' fault. A gauge catches rain in a 20 cm funnel; a cell averages
100 square kilometres. To size that part, I took cells with three or more KMA gauges and compared
each gauge with the average of the others in its cell, which is what a perfect 10 km map would
report. Even that perfect map reads a heavy hour 1.3x low. Everything above 1.3x is the map's own
shortfall:

<span class="only-light"><img src="/img/posts/20261228/heavy_ratio.png" alt="Bars of the median gauge-to-map ratio in hours with at least 30 mm/h at a gauge, 2024-2025: PARDIG NRT 3.1x, IMERG Final 4.7x, IMERG Early 7.1x, ERA5 19x; a perfect 10 km map would still read 1.3x." loading="lazy"></span><span class="only-dark"><img src="/img/posts/20261228/heavy_ratio-dark.png" alt="Bars of the median gauge-to-map ratio in hours with at least 30 mm/h at a gauge, 2024-2025: PARDIG NRT 3.1x, IMERG Final 4.7x, IMERG Early 7.1x, ERA5 19x; a perfect 10 km map would still read 1.3x." loading="lazy"></span>

In the 2,759 gauge-hours of 30 mm/h or more in 2024-2025, PARDIG's cell held a third of what the
gauge caught (the median ratio is 3.1x). IMERG Final held about a fifth, IMERG Early a seventh,
and ERA5, whose 25 km cells smooth a storm flat, a nineteenth. PARDIG also reads the whole summer
about a quarter low (its monthly totals are 0.66-0.82 of the gauges'), so it is the map that
loses the least, not one that gets the amount right.

There is a cheap fix for the downpour part. A storm core often lands a cell or two from where the
map puts it, so instead of the one cell over your point, read the wettest of the 3x3 cells around
it. For PARDIG that brings the heavy-hour ratio from 3.1x down to 2.0x, and in Seoul it turns
24 mm into 40 mm. It doesn't make a gauge, but it is the difference between "a wet evening" and
"something serious is happening here".

## A river rise, seen from orbit

The practical test of a rain map is whether it helps someone see trouble coming. I took 32 river
stage gauges of the Han River Flood Control Office, from small streams to large rivers, and listed
every time one rose past its first flood level (관심, "attention") after a day below it, in the
summers of 2022, 2024 and 2025. For each rise, each source gets a simple alarm: enough rain over
the basin in three hours. The lead time is how long before the river crossed its level that alarm
went off. To keep the comparison fair, each map's rain threshold is set so its alarm fires as often
as the gauges' 10 mm alarm did in 2022, and the rises scored are the ones in 2024-2025.

The maps see the rain in time. On the basins that take more than six hours to respond (ten
stations, 18 rises), the gauges' alarm comes a median 6 h before the river's level, PARDIG's
5.5 h and IMERG Early's 6 h; pairing the two maps rise by rise, PARDIG minus IMERG Early is 0 h
(interval -1.5 to +1.0 h). They see the same rain at the same time.

What they lose is the wait to be published. I logged when every hour of PARDIG and IMERG Early
actually appeared on their servers, every hour from late October to mid-December 2026. A PARDIG
hour lands a median 5.4 h after it ends (90% of hours within 7.2 h), an IMERG Early hour 4.4 h, so
for the same hour PARDIG comes about one hour later. KMA's gauges report within minutes. Count
those delays and the picture changes:

| source | warning before the river's flood level, after its publishing delay |
|---|---:|
| KMA gauges in the basin | **5.8 h** |
| PARDIG NRT | 0.8 h |
| IMERG Early | 0.8 h |

Rise by rise, PARDIG now trails IMERG Early by about an hour (-1.0 h, interval -2.4 to +0.9 h),
which is its later publishing and nothing else. Neither comes near the gauges. On small urban
streams, which rise within two or three hours of the rain, no map published four or five hours
later can warn at all.

So for flood warning inside Korea, use the gauges (and KMA's radar, the fine-grained live map this
post doesn't score). The map's place is everywhere else: PARDIG brings the same skill to every
river on Earth, including the ones nobody has put a gauge on, and in history it is the better
record of what fell.

## Reading PARDIG in practice

PARDIG is one open bucket on Google Cloud Storage under CC BY 4.0, readable anonymously.
The rechunked copy stores each cell as a long time series, so a whole decade at one point comes
back in a couple of seconds. Three habits turned it from a 15-minute global field into numbers I
could put next to a Korean gauge:

1. **Sum to Korean hours.** PARDIG gives instantaneous rates (in metres per hour) every 15
   minutes in UTC. A KMA hour ending at 21:00 KST is the mean of the four frames from 20:15 to
   21:00, which is one `resample` call (below).
2. **Read the 3x3 maximum for heavy rain**, as above, and the cell itself for everything else.
3. **Pick the variant by year.** NRT starts in 2016. For 1999-2015 use LR: on 2021-2023, where
   both exist, LR scores 0.53 at 1 mm/h against NRT's 0.55, and ties it at 10 mm/h.

This reads the cell that holds the Dongjak gauge for 2016-2025 and prints the evening of the
Seoul flood:

```python
import time
import xarray as xr  # also needs gcsfs and zarr: pip install xarray gcsfs zarr

t0 = time.time()
ds = xr.open_zarr(
    "gs://pardig_1/NRT/zarr_rechunked_as_timeseries/2016_to_2025/predictions.zarr",
    storage_options={"token": "anon"},
)
# the KMA headquarters gauge in Dongjak, Seoul (37.4933 N, 126.9175 E): the 0.1 deg cell that holds it
rate = ds.precipitation.sel(latitude=37.4933, longitude=126.9175, method="nearest") * 1000  # m/h -> mm/h
s = rate.to_series()                                  # 15-min rates, UTC, 2016-2025
s.index = s.index.tz_localize("UTC").tz_convert("Asia/Seoul")
# a KMA hour ending at 21:00 KST holds the frames at 20:15, 20:30, 20:45 and 21:00
hourly = s.resample("h", closed="right", label="right").mean()
print(f"{len(s):,} frames in {time.time() - t0:.1f} s")
print(hourly["2022-08-08 18:00":"2022-08-08 23:00"].round(1))
```

On my desktop it printed `350,657 frames in 2.1 s` and, for the hour ending 21:00, 24.1 mm/h:
the same 24 mm that cell held in the Seoul map above.

## What 639 gauges say

I started from a landslide result I couldn't fully explain and wanted to know whether PARDIG
really sees Korean rain better, or only happened to help one model. The gauges answer it plainly:
in two summers it never trained on, PARDIG caught more of the rain hours than NASA's best
satellite map at every intensity, and when it poured it lost the least of the rain, a third kept
where the others kept a fifth or less. That is a better foundation for the landslide result than
the landslide result was for itself. What it does not do is beat a gauge on the ground, in amount
or in time, and it doesn't need to: its value is that the same skill extends to every place
without one.

The next step is a forecast. Google's WeatherNext 3 has a rain head trained on PARDIG, which would
turn "where it rained" into "where it will rain", and that is a separate post. The code, the
gauge quality control and the commands to rerun every number are in
[korea-rain-maps](https://github.com/bzantium/korea-rain-maps).

## Further reading

- [PARDIG paper](https://arxiv.org/abs/2611.13941) (Google DeepMind, 2026) and [PARDIG data guide](https://developers.google.com/weathernext/guides/pardig)
- [IMERG](https://gpm.nasa.gov/data/imerg), NASA's merged satellite precipitation
- [ERA5 on Google Cloud](https://github.com/google-research/arco-era5), the analysis-ready copy used here
- [KMA API Hub](https://apihub.kma.go.kr/), the source of the hourly gauge data (기상청)
- [Korea's flood control offices' water levels](https://www.hrfco.go.kr/), the river stage gauges
