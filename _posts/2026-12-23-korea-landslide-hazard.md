---
title: "Google's PARDIG Beats NASA's IMERG at Spotting Korean Landslides"
subtitle: "One landslide model, two rain maps, 24 Korean storms: swapping NASA's IMERG for Google DeepMind's PARDIG on damage records from 2021-2025, and whether a forecast can point there three days early"
description: "One landslide model, rain swapped: Google DeepMind's PARDIG lifts PR-AUC from 0.107 to 0.313 over NASA's IMERG on 24 Korean storms and catches more landslide cells."
date: 2026-12-23 15:00:00 +0900
image: /img/posts/20261223/cover.png
thumb: /img/posts/20261223/thumb.jpg
image_alt: "The same shaded mountain map twice. On the left a coarse rain grid lights three big cells, which hold only some of the orange landslide scars; on the right a fine grid follows a diagonal rain band and lights many small cells that hold more of the scars"
tags: [PARDIG, Precipitation, Landslides, Earth Observation]
---
Between July 16 and 20, 2025, a run of heavy rain over South Korea left 2,599 landslide damage
records in the Korea Forest Service's files, more than in the four years before it put together.
Systems that warn about landslides like these start from a rain map: how much fell, where, over
the last few days. NASA's global landslide nowcast, [LHASA](https://github.com/nasa/LHASA), reads
its rain from IMERG, a merged satellite precipitation product.

Rain estimated from satellites is rough, though, and a warning can only be as good as the rain
under it. Google DeepMind has since opened [PARDIG](https://arxiv.org/abs/2611.13941), a global
precipitation dataset made by an AI model trained on spaceborne radar. Over Japan, against the
Japan Meteorological Agency's ground radar, it scores a critical success index (hits over hits,
misses and false alarms; 1 is perfect) of 0.51 at 1 mm/h where IMERG Final scores 0.37. So I asked
the question a warning service would: if I swap PARDIG's rain in for IMERG's and keep the
landslide model fixed, does the same model catch more real Korean landslides? I had open data, a desktop with
no accelerator, and no open Korean landslide inventory with real positions, so the test had to
work within all three.

**The short version:** yes. With PARDIG's rain, the same model's PR-AUC, a summary of how well it
ranks rare landslides, nearly triples, from 0.107 to 0.313, on storms it never saw in training.
Counted in cell-windows (one 9 km cell over one storm's days), the gap at the 2% alert budget I
fixed in advance is small and within noise; at 1% it is 64% of landslide cell-windows caught
against 46%. In a 2022 backtest, Google DeepMind's WeatherNext 2 forecast pointed at nearly the
same cells three days early, though one August storm carries most of that and, storm by storm, it
is level with ECMWF's forecast.

The rest of the post is the evidence in order: how I built the test from damage records, what the
swap moved, the harder tests it holds up under, and what the forecast adds.

## 5,118 records, 24 storms

The labels are [the Korea Forest Service's landslide damage records for 2021-2025](https://www.data.go.kr/data/15125006/fileData.do)
on data.go.kr: 5,118 rows. I first planned to use a national disaster API that gives each
landslide's date and position, but my registration for its key stalled, so I worked from this
file instead. It has no coordinates at all. It has an address down to the
village (리) on 96% of the rows, and a column naming the declared disaster each record belongs
to, such as "2023-07-09~07-19 호우" (heavy rain).

So I placed each record at the center of its village. 4,928 of the 5,118 found a place, and the
villages have a median radius of about 1.4 km. That is coarse for a hillside but small next to the
grid the rain products share, cells of about 9 km. The disaster column gave something more
useful than dates: 24 declared storm windows, from a single day to twelve days long. Those 24
windows, not the 5,118 records, are the real sample. Two of them, July 2025 and July 2024, hold
3,548 of the records, so every interval in this post comes from resampling whole storms, and
they are wide.

The test itself fits in a paragraph. A cell-window is one 9 km cell over one window of days. A
cell-window is positive if a landslide record falls in it during a declared storm, and negative
otherwise. Negatives come from two places: the cells of each storm where no record fell, and 164
three-day blocks from the June to September rainy seasons of 2021-2025 with no declared disaster.
That makes 226,728 cell-windows, 744
of them positive. For each one, a small gradient-boosted tree model sees eight rain features
(the wettest day, the wettest three days, LHASA's seven-day antecedent rain index and the window
total, each in millimetres and as a percentile of that cell's own rainy-season climate) plus
terrain from a 30 m elevation model. The model is trained on some storms and scored on storms it
never saw. Then I swap the rain product and do it again, with the same features, the same terrain
and the same folds.

The score is the one a warning service lives with. If you may raise an alert on only 2% of
cell-windows, what share of the landslide cell-windows falls inside your alerts? I call that detection
at 2%, and report it at 1% and 5% too, along with PR-AUC, which sums up the whole ranking when
positives are rare (here, one cell-window in 300). Every model is scored on storms it never saw
in training, every interval is a 95% bootstrap over the 24 storms, and differences are on the 0
to 1 scale the figures use (+0.18 is 18 more of every 100 landslide cell-windows caught). Every number traces to a
result file on [the repo's results page](https://github.com/bzantium/korea-landslide-hazard/blob/main/docs/results.md).

## The swap catches more

<span class="only-light"><img src="/img/posts/20261223/swap-detection.png" alt="PARDIG minus IMERG Final with the same landslide model, all non-event blocks as negatives, 95% interval over storms: detection at 1% +0.184 [+0.024, +0.506]; detection at 2% +0.062 [-0.020, +0.231]; detection at 5% +0.042 [+0.001, +0.119]; PR-AUC +0.205 [+0.052, +0.274]. Only detection at a 2% budget has an interval that includes zero." loading="lazy"></span><span class="only-dark"><img src="/img/posts/20261223/swap-detection-dark.png" alt="PARDIG minus IMERG Final with the same landslide model, all non-event blocks as negatives, 95% interval over storms: detection at 1% +0.184 [+0.024, +0.506]; detection at 2% +0.062 [-0.020, +0.231]; detection at 5% +0.042 [+0.001, +0.119]; PR-AUC +0.205 [+0.052, +0.274]. Only detection at a 2% budget has an interval that includes zero." loading="lazy"></span>

With PARDIG under it, the model ranks landslides better on every measure. PR-AUC nearly triples,
from 0.107 to 0.313, a gain of +0.205 [+0.052, +0.274] that stays well clear of zero, and it needs
no alert budget at all. With a budget, the gain is largest where alerts are scarcest: flagging 1%
of cell-windows, the model catches 64.4% of the landslide cell-windows against 46.0% with IMERG
Final, +0.184 [+0.024, +0.506]. At 5% it is smaller, +0.042, because both products already catch
more than 90%.

At 2%, the budget I fixed as the headline before the run, it is 78.9% against 72.7%, +0.062
[-0.020, +0.231]: ahead, but within noise. Against harder negatives, two sections down, that gap opens up.

Two storms carrying most of the records could make all of this one storm's story. It isn't:
dropping any one of the 24 storms from the scoring, or dealing the folds again with five other
seeds, leaves every one of the four gains positive. The smallest, detection at 5% without the
September 2022 typhoon, is +0.024.

The better rain also points at the right part of a storm. Ranking all the cells of one storm, the
ones that slid above the ones that didn't, PARDIG reaches an AUC (the chance that a random
landslide cell ranks above a random quiet one; 0.5 is a coin flip) of 0.840 against 0.748 for
IMERG Final, +0.092 [+0.039, +0.148], where terrain alone reaches 0.592. That is the right scale to
ask of a 9 km rain map. Picking the one slope that fails inside a 50 km block is beyond either
product (0.649 against 0.624): that takes soil, slope and real slide positions, which a rain map
doesn't carry.

## Harder negatives, the same answer

The gap above could come from an easy comparison. Many of the 164 negative blocks are ordinary
rainy-season days, and any rain map knows a dry week from a downpour. The harder question is
whether PARDIG still wins against wetter blocks that caused no recorded landslide. To pick those
blocks without letting either side choose, I judged wetness on a third product, ECMWF's ERA5
reanalysis, and kept the 94 blocks in which some cell got a storm's worth of rain in one day.
The cut-off is low: nine in ten declared storms peaked above it. These are weeks when a real storm hit somewhere in Korea and no landslide was recorded.
Most of their cells still stay dry, so the test gets harder where the rain fell, not everywhere.

<span class="only-light"><img src="/img/posts/20261223/negative-set.png" alt="PARDIG minus IMERG at a 2% warning budget, two negative sets against two IMERG versions: IMERG Final, all negatives +0.062 [-0.020, +0.231]; IMERG Final, rain-matched +0.126 [+0.044, +0.350]; IMERG Early, all negatives +0.176 [+0.026, +0.275]; IMERG Early, rain-matched +0.200 [+0.082, +0.346]. Every interval but the first clears zero." loading="lazy"></span><span class="only-dark"><img src="/img/posts/20261223/negative-set-dark.png" alt="PARDIG minus IMERG at a 2% warning budget, two negative sets against two IMERG versions: IMERG Final, all negatives +0.062 [-0.020, +0.231]; IMERG Final, rain-matched +0.126 [+0.044, +0.350]; IMERG Early, all negatives +0.176 [+0.026, +0.275]; IMERG Early, rain-matched +0.200 [+0.082, +0.346]. Every interval but the first clears zero." loading="lazy"></span>

Start with the two IMERG Final rows. Against those wetter blocks the 2% gap doubles, from
+0.062 to +0.126, and its interval clears zero.

The two Early rows change the IMERG side of the swap. IMERG Final arrives about three and a half
months late, after a gauge correction, so LHASA runs on IMERG Early, the version out within
hours. Against Early, PARDIG's gain at 2% is +0.176 even on all negatives, nearly three times
its gain over Final. Across both negative sets, both IMERG versions and all
four metrics, the only interval that touches zero is the 2% one against Final on all negatives.

The gain isn't the trees'. LHASA's own fixed rule, the seven-day antecedent rain percentile with
nothing fitted, gains more from the swap than the model does: against IMERG Final on all
negatives, its detection at 2% rises from 53.4% to 79.6%, and the gain clears zero on every
negative set and IMERG version. With nothing fitted, the gain comes from the rain.

## Three days before the rain

Everything so far reads rain that has already fallen. A warning needs lead time: can a forecast
point at the same places three days early? To ask that, the score changes. There is no landslide
model here: for each storm I ranked the cells by one day of forecast rain from Google DeepMind's
[WeatherNext 2](https://deepmind.google/science/weathernext/) (the ensemble mean), issued one, two
or three days ahead, and scored that ranking with the same within-storm AUC as above, against the
ranking PARDIG's observed rain gives. ECMWF's ensemble forecast, ENS, is the reference.

WeatherNext 2's open archive covers 2022 only, which holds six of my 24 storms. I averaged them
with each storm weighted by its landslide cells (131 in all).

<span class="only-light"><img src="/img/posts/20261223/lead-time.png" alt="AUC for ranking landslide cells inside each storm, pooled over the landslide cells of 2022's six storms. Observed rain: 0.867. WeatherNext 2 forecasts: 0.846, 0.825 and 0.830 at one, two and three days ahead. ECMWF ENS: 0.746, 0.721 and 0.719. One storm holds most of the landslide cells; weighted equally per storm, the two forecasts are level." loading="lazy"></span><span class="only-dark"><img src="/img/posts/20261223/lead-time-dark.png" alt="AUC for ranking landslide cells inside each storm, pooled over the landslide cells of 2022's six storms. Observed rain: 0.867. WeatherNext 2 forecasts: 0.846, 0.825 and 0.830 at one, two and three days ahead. ECMWF ENS: 0.746, 0.721 and 0.719. One storm holds most of the landslide cells; weighted equally per storm, the two forecasts are level." loading="lazy"></span>

Observed rain ranks the cells at 0.867. WeatherNext 2 gives 0.846, 0.825 and 0.830 at one, two
and three days ahead, so three days out it still points at nearly the same cells as the rain that
fell. ENS gives 0.746, 0.721 and 0.719 (at three days, on five of the six storms).

Read it as a promising case study rather than a ranking of forecasts: one storm, August 8-17,
holds 82 of the 131 landslide cells, and weighted equally storm by storm the two forecasts are
level (0.727 and 0.732 one day ahead). It is also a backtest on the archive only: WeatherNext's
real-time terms list Korea as restricted, so it doesn't run live here.

## A drop-in for IMERG at 9 km

If you run a landslide model like LHASA on IMERG, PARDIG is worth trying as a drop-in input: the
same 9 km grid, the same features, and on nearly every metric and negative set the same model
found more of the landslide cells. Two things helped. Compare against IMERG Early, the version a
live system actually reads; that is where the gain is largest. And ask the rain map for the right
part of a storm, not the right slope, because that is what a 9 km cell can tell. I tested PARDIG's
archive; its live feed, in 15-minute frames about two hours old, is the next thing to try.

A few caveats travel with these numbers. I compared neither product with Korea's rain gauges, so
nothing here says how accurate PARDIG is over Korea. The labels come from declared disasters, so a
storm that broke slopes without a declaration counts as a negative and every detection number is a
lower bound. PARDIG's model was trained on radar rain through 2023, which covers three of my five
label years; on the ten held-out 2024-2025 storms it still comes out ahead, with only its PR-AUC
gain clear of noise. I did not reproduce Korea's own operational landslide index. PARDIG is Google
DeepMind's dataset (CC BY 4.0); this is my own test on it, not a validation by its authors. The
code and the commands to rerun every number are in [the repo](https://github.com/bzantium/korea-landslide-hazard#reproduce).

The question was whether a better rain map makes the same landslide model better, and over Korea
it does: with PARDIG in place of IMERG, the model ranks real landslides far better and points at
the part of each storm where slopes failed. For a week like July 2025, that means the right
valleys, not yet the right slopes.

## Further reading

- [PARDIG paper](https://arxiv.org/abs/2611.13941) (Shalev et al., 2026), the dataset and its evaluation over Japan
- [LHASA v1](https://doi.org/10.1002/2017EF000715) (Kirschbaum and Stanley, 2018), the antecedent rain rule used here as the unfitted baseline
- [LHASA v2](https://doi.org/10.3389/feart.2021.640043) (Stanley et al., 2021), NASA's machine-learned nowcast on IMERG
- [Stanley et al., 2025](https://doi.org/10.1175/JAMC-D-25-0021.1), retraining LHASA on IMERG V7: the closest published answer to this question, for a smaller change of rain product
- [NASA LHASA on GitHub](https://github.com/nasa/LHASA)
