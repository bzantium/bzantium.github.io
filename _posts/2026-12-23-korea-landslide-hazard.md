---
title: "Same Landslide Model, Better Rain: Google's PARDIG Beats NASA's IMERG on 24 Korean Storms"
subtitle: "Swapping NASA's IMERG for Google DeepMind's PARDIG under one landslide model, on Korean damage records from 2021-2025, plus a three-day WeatherNext 2 backtest"
description: "One landslide model, rain swapped: Google DeepMind's PARDIG lifts PR-AUC from 0.107 to 0.313 over NASA's IMERG on 24 Korean storms and catches more landslide cells."
date: 2026-12-23 15:00:00 +0900
image: /img/posts/20261223/cover.png
thumb: /img/posts/20261223/thumb.jpg
image_alt: "A halftone rain field, densest at its center; one small cell of it is magnified into rows of hillsides, all under the same even rain, and one hillside carries a fresh slide scar"
tags: [PARDIG, Precipitation, Landslides, Earth Observation]
---
Between July 16 and 20, 2025, a run of heavy rain over South Korea left 2,599 landslide damage
records in the Korea Forest Service's files, more than in the four years before it put together.
Systems that warn about landslides like these start from a rain map: how much fell, where, over
the last few days. NASA's global landslide nowcast, [LHASA](https://github.com/nasa/LHASA), reads
its rain from IMERG, a merged satellite precipitation product.

Google DeepMind has since opened [PARDIG](https://arxiv.org/abs/2611.13941), a global
precipitation dataset produced by a model trained on spaceborne radar. Over Japan, against the
Japan Meteorological Agency's ground radar, it scores a critical success index (hits over hits,
misses and false alarms; 1 is perfect) of 0.51 at 1 mm/h where IMERG Final scores 0.37, so over Japan it is the better rain map. What I wanted to know was whether
that difference survives the trip through a landslide model: hold the model fixed, swap only the
rain, and count how many real Korean landslides each version catches. I had open data, a desktop with no
accelerator, and no open Korean landslide inventory with real positions, so the test had to work
within all three.

The difference survives, and by a lot. PARDIG's rain nearly triples the model's PR-AUC, a
summary of how well it ranks rare landslides, from 0.107 to 0.313. Counting 9 km cells over a
storm's days (cell-windows) and allowing alerts on only 1% of them, the model caught 64% of the cell-windows with a recorded
landslide when it read PARDIG's rain, and 46% when it read IMERG's, on storms it never saw in
training. At a 2% budget, the one I fixed in advance, the gap is smaller and within noise, but
PARDIG stays ahead against every set of non-landslide days I tested, and across a storm it points
at the part where slopes failed. A backtest on 2022 adds a forecast: inside each storm, Google
DeepMind's WeatherNext 2, three days ahead, ranked the cells nearly as well as the rain that fell,
though one August storm carries most of that result. The rest of the post is how I built
the test from damage records, what the swap moved, what the forecast kept, and the scale at which
a rain map stops helping.

> **TL;DR: PARDIG against IMERG under one landslide model, 24 Korean storms, 2021-2025**
> - **Swap the rain, catch more landslides.** With alerts on 1% of cell-windows, 64.4% of landslide cell-windows caught on PARDIG against 46.0% on IMERG Final; PR-AUC 0.313 against 0.107.
> - **It holds on harder tests:** wetter non-landslide weeks, IMERG Early, and LHASA's unfitted rule. The one gap within noise is the 2% budget against IMERG Final.
> - **Three days ahead (backtest, 2022, six storms):** ranking cells inside each storm, WeatherNext 2 reaches AUC 0.830 against 0.867 for observed rain and 0.719 for ECMWF ENS, weighted by landslide cells. One storm holds 82 of the 131; weighted equally per storm, the two forecasts are level.
> - **The right part of the storm, not the hillside:** inside a 50 km block, neither rain map ranks the failing 9 km cells much better than terrain alone.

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

With PARDIG under it, the model catches more landslides at every budget. At the tightest budget,
1% of cell-windows flagged, it catches 64.4% of the landslide cell-windows against 46.0% with
IMERG Final: +0.184 [+0.024, +0.506]. PR-AUC
nearly triples, from 0.107 to 0.313, and its interval, [+0.052, +0.274], stays well clear of zero. At 5%
the gain is smaller, +0.042, because both products already catch more than 90%.

The one budget where the interval touches zero is 2%: 78.9% against 72.7%, +0.062
[-0.020, +0.231]. I chose 2% as the headline budget before the run, so I report it as it came
out: on its own it would read as "no difference". PR-AUC needs no budget at all, and its gain is the clearest of the four.

Two storms carrying most of the records could make all of this one storm's story. It isn't:
dropping any one of the 24 storms from the scoring, or dealing the folds again with five other
seeds, leaves every one of the four gains positive. The smallest, detection at 5% without the
September 2022 typhoon, is +0.024.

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

## Which storm, not which hillside

A warning that lands on the right storm is already useful. The finer question is whether a rain
map can rank the cells inside a storm, the ones that slid above the ones that didn't. I scored
that two ways: across all the cells of one storm, and among the 9 km cells inside one
half-degree block of a storm, about 50 km on a side. That is as fine as a 9 km grid can be asked
to go; a hillside is far below it. The measure is AUC, the chance that
a random landslide cell ranks above a random quiet cell of the same group; 0.5 is a coin flip.
To show how much of it is rain, the figure adds the model with terrain only and no rain at all.

<span class="only-light"><img src="/img/posts/20261223/within-storm.png" alt="AUC for ranking landslide cells within a storm. Across a storm's footprint: PARDIG 0.84, IMERG Final 0.75, terrain alone 0.59. Inside one half-degree block: PARDIG 0.65, IMERG Final 0.62, terrain alone 0.59: all three weak." loading="lazy"></span><span class="only-dark"><img src="/img/posts/20261223/within-storm-dark.png" alt="AUC for ranking landslide cells within a storm. Across a storm's footprint: PARDIG 0.84, IMERG Final 0.75, terrain alone 0.59. Inside one half-degree block: PARDIG 0.65, IMERG Final 0.62, terrain alone 0.59: all three weak." loading="lazy"></span>

Across a storm's whole footprint, PARDIG ranks the cells clearly better: AUC 0.840 against 0.748
for IMERG Final, a difference of +0.092 [+0.039, +0.148]. The better rain map points at the part
of the storm where the slopes failed.

Inside a block that skill runs out. PARDIG scores 0.649, IMERG Final 0.624, and terrain alone,
which knows nothing about the storm, already reaches 0.588. The gap between the two rain products
shrinks to +0.024 [-0.005, +0.059], within noise, and an AUC of 0.65 means that within a 50 km
block the model still ranks a quiet cell above the cell that failed about one time in three.

Part of that is the instrument. Both products deliver one number per 9 km cell, and a slide is a
scar tens of metres wide on one slope inside it; which slope gives way depends on the ground
(soil depth, slope, drainage, roads), none of which a rain map carries. Part of it is my labels.
A record placed at its village center can land in the next cell over, and the next cell over is
exactly what this test ranks it against. That costs both products alike, so it doesn't change
which one is ahead, but real slide positions might lift both. A probe with mapped slide
positions from NASA's landslide catalog, [in the repo](https://github.com/bzantium/korea-landslide-hazard/blob/main/docs/figures/nearby-problem.png),
suggests both costs are real. On one storm day with true positions, PARDIG's one-day rain told
the ten slide cells from distant cells with an AUC of 0.95, but from their neighbours in the same
block only 0.79. One day and ten cells can't say which cost is larger.

## Three days before the rain

Everything so far reads rain that has already fallen. A warning wants it days earlier, so I ran
one historical backtest on Google DeepMind's [WeatherNext 2](https://deepmind.google/science/weathernext/)
forecasts. Their open archive covers 2022 only, which holds six of my 24 storms. For each storm I
ranked the cells by one day of forecast rain (the ensemble mean, with no model on top), issued
one, two or three days ahead, and scored the same AUC inside the storm as above, averaging the
storms with each weighted by its landslide cells (131 in all). ECMWF's ensemble forecast, ENS, is the reference, and the observed
rain is PARDIG's.

<span class="only-light"><img src="/img/posts/20261223/lead-time.png" alt="AUC for ranking landslide cells inside each storm, pooled over the landslide cells of 2022's six storms. Observed rain: 0.867. WeatherNext 2 forecasts: 0.846, 0.825 and 0.830 at one, two and three days ahead. ECMWF ENS: 0.746, 0.721 and 0.719. One storm holds most of the landslide cells; weighted equally per storm, the two forecasts are level." loading="lazy"></span><span class="only-dark"><img src="/img/posts/20261223/lead-time-dark.png" alt="AUC for ranking landslide cells inside each storm, pooled over the landslide cells of 2022's six storms. Observed rain: 0.867. WeatherNext 2 forecasts: 0.846, 0.825 and 0.830 at one, two and three days ahead. ECMWF ENS: 0.746, 0.721 and 0.719. One storm holds most of the landslide cells; weighted equally per storm, the two forecasts are level." loading="lazy"></span>

Observed rain ranks the cells at 0.867. WeatherNext 2 gives 0.846, 0.825 and 0.830 at one, two
and three days ahead; ENS gives 0.746, 0.721 and 0.719. Three days out, WeatherNext 2 still
points at nearly the same cells as the rain that fell.

Six storms is a small sample, and one of them, August 8-17, holds 82 of the 131 landslide cells.
Weighted equally storm by storm, the two forecasts are level (0.727 and 0.732 one day ahead), so
this is one storm's case study, not a ranking of forecasts. WeatherNext's real-time terms list
Korea as restricted, so this is a backtest on the archive, not something that runs live here.

## Worth testing at 9 km, and what finer scale needs

Four limits belong next to these numbers. I compared neither product with Korea's rain gauges,
so nothing here says how accurate PARDIG is over Korea. The labels come from declared disasters,
so a storm that broke slopes without a declaration counts as a negative, and every detection
number is a lower bound. PARDIG's model was trained on radar rain through 2023, which covers three
of my five label years; on the ten held-out 2024-2025 storms it still comes out ahead, but only
its PR-AUC gain is clear of noise. And I did not reproduce Korea's own operational landslide
index. PARDIG is Google DeepMind's dataset (CC BY 4.0); this is my own test on it, not a
validation by its authors. The code and the
commands to rerun every number are in [the repo](https://github.com/bzantium/korea-landslide-hazard#reproduce).

At the scale it works on, the better rain map paid off: with the same model, on nearly every
metric and negative set, it found more of the landslide cells and the parts of a storm where
slopes failed. If you run a model like this on IMERG, PARDIG is worth testing as a drop-in input. I tested its
archive; its live feed, in 15-minute frames about two hours old, is untested here. The
2022 backtest hints that the same ranking can come three days early from WeatherNext 2, a lead
worth testing on more than one season. None of it will tell you which hillside: a 9 km cell can't see one. Getting there needs what this test
didn't have: rain finer than a 9 km cell, a landslide inventory with real positions instead of
damage records at village centers, and the static layers (soil depth, land cover, roads) that
decide which slope goes first.

## Further reading

- [PARDIG paper](https://arxiv.org/abs/2611.13941) (Shalev et al., 2026), the dataset and its evaluation over Japan
- [LHASA v1](https://doi.org/10.1002/2017EF000715) (Kirschbaum and Stanley, 2018), the antecedent rain rule used here as the unfitted baseline
- [LHASA v2](https://doi.org/10.3389/feart.2021.640043) (Stanley et al., 2021), NASA's machine-learned nowcast on IMERG
- [Stanley et al., 2025](https://doi.org/10.1175/JAMC-D-25-0021.1), retraining LHASA on IMERG V7: the closest published answer to this question, for a smaller change of rain product
- [NASA LHASA on GitHub](https://github.com/nasa/LHASA)
