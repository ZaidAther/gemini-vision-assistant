# Sample images

The photos aren't stored in git. Download them with:

```bash
python samples/download_samples.py
```

| File | Content | Source (Wikimedia Commons) | License |
|---|---|---|---|
| `dashcam.jpg` | Highway, "signal ahead" sign, light traffic | [NB Bemiss Rd Traffic light ahead dashcam](https://commons.wikimedia.org/wiki/File:NB_Bemiss_Rd_Traffic_light_ahead_dashcam.jpg) | CC0 |
| `hazard.jpg` | After a hurricane: debris and a leaning pole at a green light | [Hurricane Helene, Valdosta, damaged leaning traffic signal](https://commons.wikimedia.org/wiki/File:Hurricane_Helene,_Valdosta,_damaged_leaning_traffic_signal_N_Oak_St_Gornto_Rd_dashcam.jpg) | CC0 |
| `dashboard.jpg` | Instrument cluster with a door-open warning at night | [Dashboard display showing warning lights](https://commons.wikimedia.org/wiki/File:Dashboard_display_showing_warning_lights_in_a_vehicle_during_nighttime_driving.jpg) | CC BY 2.0 |
| `street.jpg` | Stop sign with a "no right turn" sign | [Blinking Stop Sign; East Church Ave, Longwood, Florida](https://commons.wikimedia.org/wiki/File:Blinking_Stop_Sign;_East_Church_Ave,_John_L_Mica_Way_and_North_Longwood_St_(Florida).jpg) | CC BY 4.0 |

### Evaluation set (`samples/eval/`)

The 15 extra photos used by [`eval/labels.json`](../eval/labels.json), all from Wikimedia Commons:

| File | Source | License |
|---|---|---|
| `eval/rain_highway.jpg` | [Driving rain road cars](https://commons.wikimedia.org/wiki/File:Driving_rain_road_cars.jpg) | Public domain |
| `eval/snow_crash_police.jpg` | [Police-car-snowy-road](https://commons.wikimedia.org/wiki/File:Police-car-snowy-road.jpg) | CC0 |
| `eval/icy_slush_road.jpg` | [Winter driving in Edmonton (4217464754)](https://commons.wikimedia.org/wiki/File:Winter_driving_in_Edmonton_(4217464754).jpg) | CC BY 2.0 |
| `eval/whiteout_snow.jpg` | [Snowy Driving](https://commons.wikimedia.org/wiki/File:Snowy_Driving.jpg) | CC BY 2.0 |
| `eval/cyclist_bike_lane.jpg` | [Male cyclist on N Dearborn Street bike lane, Chicago, 2025](https://commons.wikimedia.org/wiki/File:Male_cyclist_on_N_Dearborn_Street_bike_lane,_Chicago,_2025.jpg) | CC0 |
| `eval/night_snow_bus_lane.jpg` | [Bus lane and unplowed bike lane in Washington, DC](https://commons.wikimedia.org/wiki/File:Bus_lane_and_unplowed_bike_lane_in_Washington,_DC.jpg) | CC BY-SA 4.0 |
| `eval/scooter_crossing_red.jpg` | [2009-09-18 Intersection in Taipei](https://commons.wikimedia.org/wiki/File:2009-09-18_Intersection_in_Taipei.jpg) | CC BY 2.0 |
| `eval/urban_intersection.jpg` | [Traffic light at South Monroe and Palmer](https://commons.wikimedia.org/wiki/File:Traffic_light_at_South_Monroe_and_Palmer.jpg) | CC BY-SA 4.0 |
| `eval/traffic_jam.jpg` | [Malaysia Federal Highway Traffic Jam](https://commons.wikimedia.org/wiki/File:Malaysia_Federal_Highway_Traffic_Jam.jpg) | CC BY 4.0 |
| `eval/flooded_street.jpg` | [Flooded road in Lagos](https://commons.wikimedia.org/wiki/File:Flooded_road_in_Lagos.jpg) | CC BY-SA 4.0 |
| `eval/school_zone.jpg` | [SB Madison Highway School Speed Limit 25, Clyattville dashcam](https://commons.wikimedia.org/wiki/File:SB_Madison_Highway_School_Speed_Limit_25,_Clyattville_dashcam.jpg) | CC0 |
| `eval/rural_junction.jpg` | [SB Madison Highway Road junction GA 376, Clyattville dashcam](https://commons.wikimedia.org/wiki/File:SB_Madison_Highway_Road_junction_GA_376,_Clyattville_dashcam.jpg) | CC0 |
| `eval/flashing_beacon.jpg` | [SB NE Colin Kelley Highway at NE Petunia St Intersection control beacon dashcam](https://commons.wikimedia.org/wiki/File:SB_NE_Colin_Kelley_Highway_at_NE_Petunia_St_Intersection_control_beacon_dashcam.jpg) | CC0 |
| `eval/construction_intersection.jpg` | [NB North Avenue at Emery Highway Intersection dashcam](https://commons.wikimedia.org/wiki/File:NB_North_Avenue_at_Emery_Highway_Intersection_dashcam.jpg) | CC BY 4.0 |
| `eval/work_zone_bridge.jpg` | [Revere Route 16 Over Route 107, March 25, 2011 (5567676321)](https://commons.wikimedia.org/wiki/File:Revere_Route_16_Over_Route_107,_March_25,_2011_(5567676321).jpg) | Public domain |

You can add your own photos here too. Photos in this folder and in `samples/eval/` are git-ignored.
