---
title: "How Well Does Google's AI Rain Map See Korean Rain?"
subtitle: "Google DeepMind's PARDIG, NASA's IMERG and ECMWF's ERA5, checked hour by hour against 639 Korean rain gauges in two summers the AI never trained on, and against Han River flood gauges"
description: "At 639 Korean rain gauges in 2024-2025, Google DeepMind's PARDIG catches rain hours far more often than NASA's IMERG and loses the least rain in a downpour."
date: 2026-12-28 09:00:00 +0900
image: /img/posts/20261228/cover.png
thumb: /img/posts/20261228/thumb.jpg
image_alt: "Two tilted 3D grids of rain-map cells for the same storm hour over Seoul, each block as tall as the rain that map put in its cell, with small caps coloured by what the rain gauges there measured; on the left the blocks rise into a tall green and yellow peak, on the right they stay low and blue."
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
| hourly rain history, 2016 on | **PARDIG NRT** (near-real-time) | it catches the most rain hours at every intensity, in years it never trained on |
| hourly rain history, 1999-2015 | **PARDIG LR** (long-record) | the only PARDIG for those years; where it overlaps NRT it is nearly as good |
| to know whether it poured nearby (10 mm/h and up) | PARDIG, read as the wettest of the 3x3 cells around your point | it catches almost twice as many heavy hours that way, at the price of more false alarms |
| summer or event rain totals | **IMERG Final** | PARDIG's totals run about a quarter below the gauges'; IMERG Final's are within about 10% |
| a warning that a river is rising | a real-time gauge in the basin | the maps see the rain as early as the gauges do, but arrive about five hours later |

The rest of the post is the evidence for each row: what the four maps are, how often each one
sees rain, how hard it thinks it is raining, and what that buys a river watcher.

## Four rain maps and 639 gauges

The four maps (PARDIG NRT, IMERG Early, IMERG Final and ERA5) are all free, global and hourly or finer, and each is built differently.

- **PARDIG NRT** (Google DeepMind) is an AI model that reads geostationary weather-satellite
  images and ECMWF's weather analysis and outputs a rain rate every 15 minutes on a 0.1-degree
  grid, about 10 km. It was trained on the rain measured by
  the radar on NASA's GPM satellite, so it is a radar-trained map that never needs the radar to
  fly overhead. It covers 2016 to now and lands on Cloud Storage a few hours after real time
  ([docs](https://developers.google.com/weathernext/guides/pardig)). **PARDIG LR** is its twin for
  history, 1999-2023, built from older satellite records and ERA5.
- **IMERG** (NASA) merges every microwave rain satellite that passes over and fills the gaps with
  infrared, on the same 0.1-degree grid every 30 minutes. *Early* is out about four hours after
  real time; *Final* comes months later, adjusted to monthly gauge totals.
- **ERA5** (ECMWF) is the reanalysis: a weather model rerun over the past with every observation
  fed in, hourly at 0.25 degrees. It is the default "rain at that time and place" in a lot of
  code, which is why it is here.

**How it was measured.** The ruler is KMA's network: its weather stations and automatic weather stations, read through
KMA's API Hub, June to September of each year. Each gauge's hour is the rain that fell in the hour
ending at the stated Korean time, and each map is read in the one cell that contains the gauge,
summed over the same hour. After quality control (missing hours, values that fail KMA's own quality
flags, lone spikes with no wet neighbour) 639 gauges have enough data for 2024-2025,
which makes 3.7 million gauge-hours. Every difference below has an uncertainty range from
resampling whole days, and the checks behind the numbers are in
[the repo](https://github.com/bzantium/korea-rain-maps).

The score is the critical success index (CSI): for "did it rain at least X mm in this hour?",
the hits divided by hits, misses and false alarms together. 1 is perfect, 0 is nothing right,
and correct "no rain" hours don't count, so a dry summer can't flatter a map.

## PARDIG catches the most rain hours

At the line between a dry hour and a real shower, 1 mm/h, PARDIG gets far more of the rain hours
right than any other map, and in years it never trained on: 0.55 against 0.38 for IMERG Final,
the best of the rest, and the uncertainty range doesn't come close to closing that gap. That is close to the gap the PARDIG
paper found against Japan's radar (0.51 against 0.37), now on another country's gauges.

<span class="only-light"><img src="/img/posts/20261228/csi_by_intensity.png" alt="Lines of CSI against rain intensity at 639 KMA gauges in 2024-2025: PARDIG NRT is highest at every intensity (0.55 at 1 mm/h, 0.21 at 10 mm/h, 0.13 at 30 mm/h), IMERG Final next (0.38, 0.16, 0.02), then IMERG Early and ERA5; one gauge predicting another in the same cell reaches 0.66 at 1 mm/h." loading="lazy"></span><span class="only-dark"><img src="/img/posts/20261228/csi_by_intensity-dark.png" alt="Lines of CSI against rain intensity at 639 KMA gauges in 2024-2025: PARDIG NRT is highest at every intensity (0.55 at 1 mm/h, 0.21 at 10 mm/h, 0.13 at 30 mm/h), IMERG Final next (0.38, 0.16, 0.02), then IMERG Early and ERA5; one gauge predicting another in the same cell reaches 0.66 at 1 mm/h." loading="lazy"></span>

The dashed line is how good any 10 km map could hope to be. Where two KMA gauges sit in the same
0.1-degree cell, I scored one against the other: even a real gauge a few kilometres away only
reaches 0.66 at 1 mm/h, because summer showers are smaller than a cell. PARDIG gets most of the
way to that line. IMERG Final stops a little past halfway.

The lead grows as the rain gets harder. At 30 mm/h, the kind of hour that floods a street,
PARDIG still catches some (0.13) while the other maps barely register such hours at all (0.02 and
below). For anyone who cares about the hours that do damage, that is the difference between a map
that sometimes sees them and maps that almost never do.

## Read the wettest of nine cells for a downpour

Seeing that it rains is half of the job. The other half is how hard, and here the most useful
thing I found is a habit, not a map.

The evening of 8 August 2022, when Seoul flooded, shows why. The KMA gauge at the agency's own
headquarters in Dongjak recorded 136.5 mm in the hour ending 21:00, the wettest gauge-hour of the
storm. Here is that hour on two maps, with all 74 KMA gauges in the box drawn on the same colour
scale:

<span class="only-light"><img src="/img/posts/20261228/seoul_map.png" alt="Two maps of the Seoul area for the hour ending 21:00 KST on 2022-08-08, with KMA gauges as circles on the same colour scale: the wettest gauges, up to 136.5 mm at Dongjak, sit in an east-west band; PARDIG NRT puts its heaviest cells (up to 40 mm) on that band, IMERG Final peaks at 15 mm." loading="lazy"></span><span class="only-dark"><img src="/img/posts/20261228/seoul_map-dark.png" alt="Two maps of the Seoul area for the hour ending 21:00 KST on 2022-08-08, with KMA gauges as circles on the same colour scale: the wettest gauges, up to 136.5 mm at Dongjak, sit in an east-west band; PARDIG NRT puts its heaviest cells (up to 40 mm) on that band, IMERG Final peaks at 15 mm." loading="lazy"></span>

PARDIG draws the band of heavy rain right where the darkest gauges are. Its cell over Dongjak reads
24 mm, though, and the wettest cell next to it 40 mm. A 10 km cell is an average, and a summer
downpour is often a few kilometres across, so the peak lands in a neighbouring cell or spreads
thin. Reading the wettest of the 3x3 cells around a point gives that peak back: over 2024-2025,
it lets PARDIG catch almost twice as many of the hours with 10 mm or more at a gauge (from 24% to
44%), and it raises PARDIG's score at 10 mm/h from 0.21 to 0.28. The price is more false alarms
and a value that overstates the rain at your exact point, so use it to ask "did it pour
nearby?", and keep the cell for amounts and for ordinary rain.

Every map reads a downpour low, and PARDIG the least. Part of that is the cell, not the map: I
compared each gauge with the average of the other gauges in its own cell, which is what a perfect
10 km map would report, and even that reads a heavy hour 1.3x low. Measured the same way, as how many times more rain the gauge got than the map showed:

<span class="only-light"><img src="/img/posts/20261228/heavy_ratio.png" alt="Bars of the median gauge-to-map ratio in hours with at least 30 mm/h at a gauge, 2024-2025: PARDIG NRT 3.1x, IMERG Final 4.7x, IMERG Early 7.1x, ERA5 19x; a perfect 10 km map would still read 1.3x." loading="lazy"></span><span class="only-dark"><img src="/img/posts/20261228/heavy_ratio-dark.png" alt="Bars of the median gauge-to-map ratio in hours with at least 30 mm/h at a gauge, 2024-2025: PARDIG NRT 3.1x, IMERG Final 4.7x, IMERG Early 7.1x, ERA5 19x; a perfect 10 km map would still read 1.3x." loading="lazy"></span>

So in a hard downpour PARDIG typically shows about a third of what the gauge collects, and the
others a fifth or less. These are the hours a gauge picked out as heavy, so they include downpours a map put a cell away;
the 3x3 habit closes a bit over half of PARDIG's gap to the 1.3x floor. The rest is PARDIG
reading heavy rain light, and over a whole summer its totals come out about a quarter below the
gauges', which is why the table above sends totals to IMERG Final.

## A river rise, seen from orbit

The practical test of a rain map is whether it helps someone see trouble coming. I took 32 river
stage gauges of the Han River Flood Control Office and listed every time one on a small or
mid-sized river rose past its first flood level (관심, "attention") after a day below it: 70 rises
in the summers of 2024 and 2025. Each source gets a simple alarm, enough rain over the basin in
three hours, tuned so every source fires about equally often (details in the repo). The lead time
is how long before the river crossed its level the alarm went off.

In short: the maps see the rain as early as the gauges, but they are published about five hours
late, and that wait eats almost all of the lead. Going by when the rain fell, the typical alarm from PARDIG or IMERG
Early came 5 h before the river's level, a little earlier than the KMA gauges' 4 h, and on the
rises where both maps fired they fired in the same hour. PARDIG fired on more of the rises (87%
against 73%).

What they lose is the wait to be published. I logged when every hour of PARDIG and IMERG Early
appeared on their servers from late October to mid-December 2026 (outside the rainy season, so
summer delays may differ). An IMERG Early hour lands a median 4.4 h after it ends and a PARDIG
hour 5.4 h, so for the same hour PARDIG comes about one hour later. KMA's gauges report within
minutes. With those delays counted, here is the typical (median) warning on the rises where each
source fired:

| source | warning before the river's flood level, after its publishing delay |
|---|---:|
| KMA gauges in the basin | **3.8 h** |
| IMERG Early | 0.7 h |
| PARDIG NRT | 0.5 h |

Counting every rise, after the delay the gauges still came before the river on about three rises
in four, and either map on fewer than half. So for flood warning inside Korea, use the gauges (and KMA's radar, the fine-grained live map this post doesn't
score). A global map earns its place where there is no gauge to read, and in history.

## Ten years at one gauge in a few seconds

PARDIG is one open bucket on Google Cloud Storage under CC BY 4.0, readable anonymously.
The rechunked copy stores each cell as a long time series, so a whole decade at one point comes
back in seconds. Three habits turned it from a 15-minute global field into numbers I
could put next to a Korean gauge:

1. **Sum to Korean hours.** PARDIG gives instantaneous rates (in metres per hour) every 15
   minutes in UTC. A KMA hour ending at 21:00 KST is the mean of the four frames from 20:15 to
   21:00, which is one `resample` call (below).
2. **Read the 3x3 maximum for heavy rain**, as above, and the cell itself for ordinary rain.
3. **Pick the variant by year.** NRT starts in 2016; for 1999-2015, LR is the one to read. I
   could only check LR where both exist, 2021-2023: there it scores 0.53 at 1 mm/h against NRT's
   0.55 and ties it at 10 mm/h, with NRT ahead in the heaviest hours. Older years have fewer
   satellites behind LR, so expect it to be a little weaker there.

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
# the cell that holds KMA's headquarters gauge in Dongjak, Seoul
cell = ds.precipitation.sel(latitude=37.4933, longitude=126.9175, method="nearest")
rate = cell * 1000                                    # m/h -> mm/h
s = rate.to_series()                                  # 15-min rates, UTC, 2016-2025
s.index = s.index.tz_localize("UTC").tz_convert("Asia/Seoul")
# a KMA hour ending at 21:00 KST holds the frames at 20:15, 20:30, 20:45 and 21:00
hourly = s.resample("h", closed="right", label="right").mean()
print(f"{len(s):,} frames in {time.time() - t0:.1f} s")
print(hourly["2022-08-08 18:00":"2022-08-08 23:00"].round(1))
```

On my desktop it printed 350,657 frames in 2 to 10 s over four runs (the network decides) and 24.1 mm/h for the hour ending 21:00.

## What the landslide result now stands on

I started from a landslide result I couldn't fully explain and wanted to know whether PARDIG
really sees Korean rain better, or only happened to help one model. The gauges answer it plainly:
in two summers it never trained on, PARDIG caught more of the rain hours than NASA's best
satellite map at every intensity, and when it poured it lost the least of the rain. That does
not prove the landslide ranking, but the rain under it now has a check of its own at Korean
gauges.

And the question from the start, which free map to use for Korea and how far to trust it in a
downpour, has a short answer: PARDIG for when and where it rained, NRT from 2016 and LR before it, keeping
in mind that in a hard downpour it shows about a third of what a gauge collects; IMERG Final
when you need season totals; the wettest of nine PARDIG cells when you need to know whether
it poured nearby; and a gauge on the ground whenever one is close enough to read.

The next step is a forecast. Google's WeatherNext 3 has a rain head trained on PARDIG, which would
turn "where it rained" into "where it will rain", and that is a separate post. The code, the
gauge quality control and the commands to rerun every number are in
[korea-rain-maps](https://github.com/bzantium/korea-rain-maps#reproduce).

## Further reading

- [PARDIG paper](https://arxiv.org/abs/2611.13941) (Google DeepMind, 2026) and [PARDIG data guide](https://developers.google.com/weathernext/guides/pardig)
- [IMERG](https://gpm.nasa.gov/data/imerg), NASA's merged satellite precipitation
- [ERA5 on Google Cloud](https://github.com/google-research/arco-era5), the analysis-ready copy used here
- [KMA API Hub](https://apihub.kma.go.kr/), the source of the hourly gauge data (기상청)
- [Korea's flood control offices' water levels](https://www.hrfco.go.kr/), the river stage gauges
