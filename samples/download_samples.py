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


def main() -> None:
    here = Path(__file__).parent
    for name, url in SAMPLES.items():
        target = here / name
        if target.exists():
            print(f"skip   {name} (exists)")
            continue
        req = urllib.request.Request(url, headers={"User-Agent": "vision-assistant-samples/1.0"})
        with urllib.request.urlopen(req, timeout=60) as resp:
            target.write_bytes(resp.read())
        print(f"saved  {name}")


if __name__ == "__main__":
    main()
