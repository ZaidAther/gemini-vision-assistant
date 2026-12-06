"""Download the freely licensed sample photos used in the README and evaluation.

    python samples/download_samples.py
"""

from __future__ import annotations

import urllib.request
from pathlib import Path

THUMB = "https://thumb.wikimedia.org/wikipedia/commons/thumb"
SAMPLES = {
    "dashcam.jpg": f"{THUMB}/5/5a/NB_Bemiss_Rd_Traffic_light_ahead_dashcam.jpg/"
    "1280px-NB_Bemiss_Rd_Traffic_light_ahead_dashcam.jpg",
    "hazard.jpg": f"{THUMB}/4/47/Hurricane_Helene%2C_Valdosta%2C_damaged_leaning_traffic_signal_N_Oak_St_Gornto_Rd_"
    "dashcam.jpg/1280px-Hurricane_Helene%2C_Valdosta%2C_damaged_leaning_traffic_signal_N_Oak_St_Gornto_Rd_dashcam.jpg",
    "dashboard.jpg": f"{THUMB}/a/ac/Dashboard_display_showing_warning_lights_in_a_vehicle_during_nighttime_driving.jpg/"
    "1280px-Dashboard_display_showing_warning_lights_in_a_vehicle_during_nighttime_driving.jpg",
    "street.jpg": f"{THUMB}/3/39/Blinking_Stop_Sign%3B_East_Church_Ave%2C_John_L_Mica_Way_and_North_Longwood_St_"
    "%28Florida%29.jpg/1280px-Blinking_Stop_Sign%3B_East_Church_Ave%2C_John_L_Mica_Way_and_North_Longwood_St_"
    "%28Florida%29.jpg",
}


# Evaluation set (eval/labels.json), saved to samples/eval/
EVAL_SAMPLES = {
    "rain_highway.jpg": "https://upload.wikimedia.org/wikipedia/commons/4/4e/Driving_rain_road_cars.jpg",
    "snow_crash_police.jpg": "https://thumb.wikimedia.org/wikipedia/commons/thumb/2/2f/Police-car-snowy-road.jpg/1280px-Police-car-snowy-road.jpg",
    "icy_slush_road.jpg": "https://thumb.wikimedia.org/wikipedia/commons/thumb/3/3d/Winter_driving_in_Edmonton_%284217464754%29.jpg/1280px-Winter_driving_in_Edmonton_%284217464754%29.jpg",
    "whiteout_snow.jpg": "https://thumb.wikimedia.org/wikipedia/commons/thumb/2/28/Snowy_Driving.jpg/1280px-Snowy_Driving.jpg",
    "cyclist_bike_lane.jpg": "https://thumb.wikimedia.org/wikipedia/commons/thumb/9/9a/Male_cyclist_on_N_Dearborn_Street_bike_lane%2C_Chicago%2C_2025.jpg/1280px-Male_cyclist_on_N_Dearborn_Street_bike_lane%2C_Chicago%2C_2025.jpg",
    "night_snow_bus_lane.jpg": "https://thumb.wikimedia.org/wikipedia/commons/thumb/c/cd/Bus_lane_and_unplowed_bike_lane_in_Washington%2C_DC.jpg/1280px-Bus_lane_and_unplowed_bike_lane_in_Washington%2C_DC.jpg",
    "scooter_crossing_red.jpg": "https://thumb.wikimedia.org/wikipedia/commons/thumb/f/fa/2009-09-18_Intersection_in_Taipei.jpg/1280px-2009-09-18_Intersection_in_Taipei.jpg",
    "urban_intersection.jpg": "https://thumb.wikimedia.org/wikipedia/commons/thumb/9/99/Traffic_light_at_South_Monroe_and_Palmer.jpg/1280px-Traffic_light_at_South_Monroe_and_Palmer.jpg",
    "traffic_jam.jpg": "https://thumb.wikimedia.org/wikipedia/commons/thumb/3/32/Malaysia_Federal_Highway_Traffic_Jam.jpg/1280px-Malaysia_Federal_Highway_Traffic_Jam.jpg",
    "flooded_street.jpg": "https://thumb.wikimedia.org/wikipedia/commons/thumb/4/45/Flooded_road_in_Lagos.jpg/1280px-Flooded_road_in_Lagos.jpg",
    "school_zone.jpg": "https://thumb.wikimedia.org/wikipedia/commons/thumb/5/53/SB_Madison_Highway_School_Speed_Limit_25%2C_Clyattville_dashcam.jpg/1280px-SB_Madison_Highway_School_Speed_Limit_25%2C_Clyattville_dashcam.jpg",
    "rural_junction.jpg": "https://thumb.wikimedia.org/wikipedia/commons/thumb/0/00/SB_Madison_Highway_Road_junction_GA_376%2C_Clyattville_dashcam.jpg/1280px-SB_Madison_Highway_Road_junction_GA_376%2C_Clyattville_dashcam.jpg",
    "flashing_beacon.jpg": "https://thumb.wikimedia.org/wikipedia/commons/thumb/7/7d/SB_NE_Colin_Kelley_Highway_at_NE_Petunia_St_Intersection_control_beacon_dashcam.jpg/1280px-SB_NE_Colin_Kelley_Highway_at_NE_Petunia_St_Intersection_control_beacon_dashcam.jpg",
    "construction_intersection.jpg": "https://thumb.wikimedia.org/wikipedia/commons/thumb/4/4c/NB_North_Avenue_at_Emery_Highway_Intersection_dashcam.jpg/1280px-NB_North_Avenue_at_Emery_Highway_Intersection_dashcam.jpg",
    "work_zone_bridge.jpg": "https://upload.wikimedia.org/wikipedia/commons/8/8e/Revere_Route_16_Over_Route_107%2C_March_25%2C_2011_%285567676321%29.jpg",
}


# Held-out set (eval/labels_holdout.json), saved to samples/eval/holdout/.
# Labelled before the first run and scored once; the prompt was not changed afterwards.
HOLDOUT_SAMPLES = {
    "tunnel_truck.jpg": "https://thumb.wikimedia.org/wikipedia/commons/thumb/1/16/Driving_through_the_tunnel_%2834439364396%29.jpg/1280px-Driving_through_the_tunnel_%2834439364396%29.jpg",
    "dense_fog_rural.jpg": "https://thumb.wikimedia.org/wikipedia/commons/thumb/8/86/Road_in_autumn_fog%2C_Germany_%28Marburg%29_2016-10-27.jpg/1280px-Road_in_autumn_fog%2C_Germany_%28Marburg%29_2016-10-27.jpg",
    "motorway_jam_truck.jpg": "https://thumb.wikimedia.org/wikipedia/commons/thumb/b/b7/Traffic_congestion_on_R46_near_Olomouc.jpg/1280px-Traffic_congestion_on_R46_near_Olomouc.jpg",
    "rain_windshield_traffic.jpg": "https://thumb.wikimedia.org/wikipedia/commons/thumb/c/cb/Cars_through_rainy_windshield_%28Unsplash%29.jpg/1280px-Cars_through_rainy_windshield_%28Unsplash%29.jpg",
    "clear_interstate.jpg": "https://thumb.wikimedia.org/wikipedia/commons/thumb/1/1b/Georgia_I75nb_MM86.2_dashcam.jpg/1280px-Georgia_I75nb_MM86.2_dashcam.jpg",
    "dusk_highway.jpg": "https://thumb.wikimedia.org/wikipedia/commons/thumb/9/99/Evening_car_trip_%28Unsplash%29.jpg/1280px-Evening_car_trip_%28Unsplash%29.jpg",
    "light_fog_bridge.jpg": "https://thumb.wikimedia.org/wikipedia/commons/thumb/d/dd/NB_FL_SR_19%3B_Fog_over_Juniper_Creek_Bridge.jpg/1280px-NB_FL_SR_19%3B_Fog_over_Juniper_Creek_Bridge.jpg",
    "mall_intersection.jpg": "https://thumb.wikimedia.org/wikipedia/commons/thumb/a/af/SB_Norman_Dr_Home_Depot_Valdosta_Mall_entrance_Intersection%2C_Valdosta_dashcam.jpg/1280px-SB_Norman_Dr_Home_Depot_Valdosta_Mall_entrance_Intersection%2C_Valdosta_dashcam.jpg",
    "roundabout_sunny.jpg": "https://thumb.wikimedia.org/wikipedia/commons/thumb/9/9f/Safe_Driving_in_Italy_%285538596%29.jpg/1280px-Safe_Driving_in_Italy_%285538596%29.jpg",
    "arterial_queue.jpg": "https://thumb.wikimedia.org/wikipedia/commons/thumb/3/3d/Traffic_congestion_-_US_11E_-_Morristown%2C_TN.jpg/1280px-Traffic_congestion_-_US_11E_-_Morristown%2C_TN.jpg",
    "fog_desert_oncoming.jpg": "https://thumb.wikimedia.org/wikipedia/commons/thumb/4/4a/Car_on_Keys_View_Road_driving_through_fog_%2824079400489%29.jpg/1280px-Car_on_Keys_View_Road_driving_through_fog_%2824079400489%29.jpg",
    "highway_windshield.jpg": "https://thumb.wikimedia.org/wikipedia/commons/thumb/7/71/Pacific_Highway_traffic_Springwood_L1020775.jpg/1280px-Pacific_Highway_traffic_Springwood_L1020775.jpg",
}


def main() -> None:
    import time

    here = Path(__file__).parent
    (here / "eval" / "holdout").mkdir(parents=True, exist_ok=True)
    jobs = [(here / n, u) for n, u in SAMPLES.items()] + [(here / "eval" / n, u) for n, u in EVAL_SAMPLES.items()]
    jobs += [(here / "eval" / "holdout" / n, u) for n, u in HOLDOUT_SAMPLES.items()]
    for target, url in jobs:
        name = target.relative_to(here)
        if target.exists():
            print(f"skip   {name} (exists)")
            continue
        req = urllib.request.Request(url, headers={"User-Agent": "vision-assistant-samples/1.0"})
        with urllib.request.urlopen(req, timeout=60) as resp:
            target.write_bytes(resp.read())
        print(f"saved  {name}")
        time.sleep(1.5)  # be polite to Wikimedia's servers (they rate-limit bursts)


if __name__ == "__main__":
    main()
