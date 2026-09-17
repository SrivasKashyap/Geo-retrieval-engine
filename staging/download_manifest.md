# Download Manifest

Every scene pulled into `data/raw/` for this prototype is recorded here --
either automatically (by `fetch_sentinel2.py` / `fetch_sentinel1.py` /
`fetch_landsat.py`, which append a run section each time they're executed)
or manually (for `fetch_bhuvan.py`'s Bhoonidhi fallback path).

This file is the reproducibility record required by the SIH evaluation
report (`docs/evaluation_report_template.md` references "number of scenes
or tiles" -- this is where those scene IDs come from).

## Format

Each fetch run appends a `## <sensor> fetch run <timestamp> (aoi=...)`
section with a table of:
`window | target_date | scene_id | acquisition_time [| uuid]`

`window` refers to the four timeline windows defined in
`staging/fetch_sentinel2.py::TARGET_DATES`:
`pre_construction_2015_16`, `active_construction_2017_18`,
`freeze_2020_22`, `renewed_construction_2024_25`.

## Manual entries (Bhuvan / fallback downloads)

| date | product | source | notes |
|---|---|---|---|
| _(none yet)_ | | | |

---

_(automated fetch runs append below this line)_

## Sentinel-2 fetch run 2026-09-17T06:47:53.948894Z (aoi=core, window=+/-15d)

| window | target_date | scene_id | acquisition_time | uuid |
|---|---|---|---|---|
| pre_construction_2015_16 | 2015-11-15 | S2A_MSIL2A_20151128T050142_N0500_R119_T44QMD_20231027T151725.SAFE | 2015-11-28T05:01:42.031000Z | fd0e0228-c0bd-47cd-8f51-80a3131b9760 |
| pre_construction_2015_16 | 2015-12-20 | S2A_MSIL2A_20151228T050222_N0500_R119_T44QMD_20231009T231712.SAFE | 2015-12-28T05:02:22.030000Z | 9060109d-9604-4790-b8c8-c660f496ef76 |
| pre_construction_2015_16 | 2016-01-25 | NOT FOUND | - | - |
| pre_construction_2015_16 | 2016-02-15 | NOT FOUND | - | - |
| pre_construction_2015_16 | 2016-03-10 | NOT FOUND | - | - |
| active_construction_2017_18 | 2017-01-10 | S2A_MSIL2A_20170101T050212_N0500_R119_T44QMD_20231019T004841.SAFE | 2017-01-01T05:02:12.026000Z | 3b763b56-5e4f-4656-a726-58e1044569ee |
| active_construction_2017_18 | 2017-12-05 | S2B_MSIL2A_20171122T050109_N0500_R119_T44QMD_20230906T023238.SAFE | 2017-11-22T05:01:09.027000Z | b62ee54a-9c27-4153-8523-431e6b7f944d |
| active_construction_2017_18 | 2018-01-15 | S2B_MSIL2A_20180101T050209_N0500_R119_T44QMD_20230902T162403.SAFE | 2018-01-01T05:02:09.027000Z | 236203ee-d4b9-4b24-be60-6f4efa04e60a |
| active_construction_2017_18 | 2018-02-20 | S2A_MSIL2A_20180205T050001_N0500_R119_T44QMD_20230804T061213.SAFE | 2018-02-05T05:00:01.026000Z | 720c3ce7-2184-41b5-bd2d-592bc8ef4f97 |
| active_construction_2017_18 | 2018-03-15 | S2B_MSIL2A_20180302T045709_N0500_R119_T44QMD_20230830T015426.SAFE | 2018-03-02T04:57:09.027000Z | eaad0ca3-c5f4-410b-888f-87773c3f027c |
| freeze_2020_22 | 2020-01-20 | S2A_MSIL2A_20200106T050211_N0500_R119_T44QMD_20230422T114839.SAFE | 2020-01-06T05:02:11.024000Z | ec68036e-e26e-4095-8a59-b7fe13f308f0 |
| freeze_2020_22 | 2020-12-10 | S2B_MSIL2A_20201126T050129_N0500_R119_T44QMD_20230304T192621.SAFE | 2020-11-26T05:01:29.024000Z | 56f0078a-283f-4f8d-9a9e-55ba59010f51 |
| freeze_2020_22 | 2021-02-05 | S2B_MSIL2A_20210125T050059_N0500_R119_T44QMD_20230523T010339.SAFE | 2021-01-25T05:00:59.024000Z | 6fad192e-8758-49d5-9c94-f7e1fba9323d |
| freeze_2020_22 | 2021-12-15 | S2B_MSIL2A_20211201T050149_N0500_R119_T44QMD_20221226T130109.SAFE | 2021-12-01T05:01:49.024000Z | 61b88af5-35df-5fe2-ac5f-a0398be53bfa |
| freeze_2020_22 | 2022-02-10 | S2B_MSIL2A_20220130T050029_N0400_R119_T44QMD_20220130T074613.SAFE | 2022-01-30T05:00:29.024000Z | abf16d5a-69aa-55a0-acbc-bbca8e2328c7 |
| renewed_construction_2024_25 | 2024-01-15 | S2B_MSIL2A_20231231T050219_N0510_R119_T44QMD_20231231T072606.SAFE | 2023-12-31T05:02:19.024000Z | 6ae483ed-c4ed-463f-9b71-87daf8611d64 |
| renewed_construction_2024_25 | 2024-12-05 | S2A_MSIL2A_20241120T050111_N0511_R119_T44QMD_20241120T074845.SAFE | 2024-11-20T05:01:11.024000Z | 252da649-9749-44d6-9b08-cd38b2e3bc77 |
| renewed_construction_2024_25 | 2025-01-20 | S2B_MSIL2A_20250114T050049_N0511_R119_T44QMD_20250114T074207.SAFE | 2025-01-14T05:00:49.024000Z | 4328ae82-7b8e-4143-9c3a-c02e9995710b |
| renewed_construction_2024_25 | 2025-02-15 | S2B_MSIL2A_20250203T045929_N0511_R119_T44QMD_20250203T070121.SAFE | 2025-02-03T04:59:29.024000Z | 09502861-b23c-4f8a-a39f-64bfd9d27447 |
| renewed_construction_2024_25 | 2025-03-10 | S2B_MSIL2A_20250223T045719_N0511_R119_T44QMD_20250223T073037.SAFE | 2025-02-23T04:57:19.024000Z | af911bb0-0879-40f3-8419-262f6132fe83 |
