from fastapi import FastAPI, Query, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from skyfield.api import EarthSatellite, load, wgs84
from datetime import timedelta, datetime
import math

# ------------------------------------------------
# APP SETUP
# ------------------------------------------------
app = FastAPI(title="Satellite Operations Backend")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

ts = load.timescale()

# ------------------------------------------------
# SATELLITE REGISTRY (24 SATELLITES)
# ------------------------------------------------
SATELLITES = {

    # 🇮🇳 INDIA
    "CARTOSAT-2F": {
        "norad_id": 43111,
        "country": "India",
        "launch_date": "2018-01-12",
        "purpose": "High-resolution Earth observation and cartographic imaging",
        "tle": (
            "1 43111U 18004A   23346.75208333  .00000123  00000-0  75689-4 0  9991",
            "2 43111  97.4291  64.1267 0013441 112.3154 247.9421 14.93143810294818"
        )
    },

    "CARTOSAT-3": {
        "norad_id": 44804,
        "country": "India",
        "launch_date": "2019-11-27",
        "purpose": "Very high-resolution Earth observation and national security imaging",
        "tle": (
            "1 44804U 19079A   23346.57129630  .00000078  00000-0  55284-4 0  9990",
            "2 44804  97.4971  62.9110 0001601  84.2761 275.8555 14.78711638198765"
        )
    },

    "RISAT-2B": {
        "norad_id": 44233,
        "country": "India",
        "launch_date": "2019-05-22",
        "purpose": "All-weather radar Earth observation and surveillance",
        "tle": (
            "1 44233U 19031A   23346.48055556  .00000111  00000-0  68443-4 0  9993",
            "2 44233  37.0011 302.1234 0012101 173.9021 186.2345 14.99987654123456"
        )
    },

    "RISAT-2BR1": {
        "norad_id": 46039,
        "country": "India",
        "launch_date": "2019-12-11",
        "purpose": "Synthetic aperture radar imaging for reconnaissance",
        "tle": (
            "1 46039U 19085A   23346.52129630  .00000092  00000-0  62123-4 0  9996",
            "2 46039  37.0000 112.4567 0009801 265.1234  94.8765 15.00023456123456"
        )
    },

    "INSAT-3D": {
        "norad_id": 39216,
        "country": "India",
        "launch_date": "2013-07-26",
        "purpose": "Meteorological observation and disaster warning",
        "tle": (
            "1 39216U 13038A   23346.12345679  .00000015  00000-0  00000+0 0  9998",
            "2 39216   0.0231 105.1234 0001201 321.2345  38.7654  1.00270000123456"
        )
    },

    "GSAT-30": {
        "norad_id": 45026,
        "country": "India",
        "launch_date": "2020-01-17",
        "purpose": "Communication and television broadcasting services",
        "tle": (
            "1 45026U 20003A   23346.23148148  .00000008  00000-0  00000+0 0  9995",
            "2 45026   0.0172  85.1234 0003101 256.3456 103.6543  1.00270000112345"
        )
    },

    # 🇺🇸 USA
    "ISS": {
        "norad_id": 25544,
        "country": "USA / Russia",
        "launch_date": "1998-11-20",
        "purpose": "Microgravity research and technology demonstration",
        "tle": (
            "1 25544U 98067A   23347.54791667  .00016717  00000-0  10270-3 0  9003",
            "2 25544  51.6426  21.4373 0003631  83.9002 276.2434 15.49715350425991"
        )
    },

    "HUBBLE": {
        "norad_id": 20580,
        "country": "USA",
        "launch_date": "1990-04-24",
        "purpose": "Astronomical observation and deep-space imaging",
        "tle": (
            "1 20580U 90037B   23346.52777778  .00000612  00000-0  28965-4 0  9991",
            "2 20580  28.4697 320.1234 0002987  64.1234 296.0123 15.09287654321098"
        )
    },

    "NOAA-15": {
        "norad_id": 25338,
        "country": "USA",
        "launch_date": "1998-05-13",
        "purpose": "Weather monitoring and climate data collection",
        "tle": (
            "1 25338U 98030A   23346.60416667  .00000089  00000-0  72834-4 0  9994",
            "2 25338  98.7392 138.4567 0011234  42.3456 317.8765 14.25987654123456"
        )
    },

    "NOAA-18": {
        "norad_id": 28654,
        "country": "USA",
        "launch_date": "2005-05-20",
        "purpose": "Operational weather forecasting and environmental monitoring",
        "tle": (
            "1 28654U 05018A   23346.53472222  .00000091  00000-0  82841-4 0  9995",
            "2 28654  99.0584 308.4356 0014364  71.7084 288.5436 14.12504125962062"
        )
    },

    "NOAA-19": {
        "norad_id": 33591,
        "country": "USA",
        "launch_date": "2009-02-06",
        "purpose": "Advanced weather and climate observation",
        "tle": (
            "1 33591U 09005A   23346.43287037  .00000077  00000-0  65432-4 0  9990",
            "2 33591  99.1943 192.4567 0013321 155.9876 204.0123 14.12456789123456"
        )
    },

    "LANDSAT-8": {
        "norad_id": 39084,
        "country": "USA",
        "launch_date": "2013-02-11",
        "purpose": "Long-term Earth surface and environmental monitoring",
        "tle": (
            "1 39084U 13008A   23346.38194444  .00000055  00000-0  41234-4 0  9997",
            "2 39084  98.2133 213.4567 0001321  92.9876 267.0123 14.57123456123456"
        )
    },

    "TERRA": {
        "norad_id": 25994,
        "country": "USA",
        "launch_date": "1999-12-18",
        "purpose": "Earth system science and climate research",
        "tle": (
            "1 25994U 99068A   23346.34583333  .00000102  00000-0  71234-4 0  9998",
            "2 25994  98.2061 333.4567 0001023  91.2345 268.8765 14.57109876123456"
        )
    },

    # 🇷🇺 RUSSIA
    "GLONASS-M": {
        "norad_id": 36111,
        "country": "Russia",
        "launch_date": "2010-09-02",
        "purpose": "Global navigation satellite system",
        "tle": (
            "1 36111U 10045A   23346.45370370 -.00000032  00000-0  00000+0 0  9994",
            "2 36111  64.8765 123.4567 0006543  12.3456 347.6543  2.13123456123456"
        )
    },

    "GLONASS-K": {
        "norad_id": 42821,
        "country": "Russia",
        "launch_date": "2016-02-07",
        "purpose": "Next-generation GLONASS navigation services",
        "tle": (
            "1 42821U 17001A   23346.38981481 -.00000021  00000-0  00000+0 0  9995",
            "2 42821  64.8765 213.4567 0003456  98.1234 261.8765  2.13123456123456"
        )
    },

    "METEOR-M2": {
        "norad_id": 40069,
        "country": "Russia",
        "launch_date": "2014-07-08",
        "purpose": "Meteorological observation and climate monitoring",
        "tle": (
            "1 40069U 14037A   23346.40277778  .00000043  00000-0  36543-4 0  9996",
            "2 40069  98.4532 172.4567 0007890 123.1234 236.8765 14.20654321123456"
        )
    },

    "RESURS-P": {
        "norad_id": 39194,
        "country": "Russia",
        "launch_date": "2013-06-25",
        "purpose": "High-resolution Earth observation and resource monitoring",
        "tle": (
            "1 39194U 13035A   23346.41944444  .00000051  00000-0  42345-4 0  9997",
            "2 39194  97.8654  72.4567 0002312 321.9876  38.0123 14.78123456123456"
        )
    },

    "COSMOS-2553": {
        "norad_id": 53323,
        "country": "Russia",
        "launch_date": "2022-06-23",
        "purpose": "Experimental military technology demonstration",
        "tle": (
            "1 53323U 22072A   23346.51234567  .00001234  00000-0  87654-4 0  9991",
            "2 53323  97.7500 112.3456 0012345 210.1234 149.8765 14.80000000123456"
        )
    },

    # 🇨🇳 CHINA
    "GAOFEN-1": {
        "norad_id": 39150,
        "country": "China",
        "launch_date": "2013-04-26",
        "purpose": "High-resolution civilian Earth observation",
        "tle": (
            "1 39150U 13018A   23345.84236111  .00000045  00000-0  38143-4 0  9996",
            "2 39150  97.8772  38.9126 0018221 161.4435 198.7416 14.76540175604532"
        )
    },

    "GAOFEN-3": {
        "norad_id": 41727,
        "country": "China",
        "launch_date": "2016-08-10",
        "purpose": "Synthetic aperture radar Earth observation",
        "tle": (
            "1 41727U 16049A   23346.36458333  .00000039  00000-0  31234-4 0  9998",
            "2 41727  98.4021 247.4567 0001234 154.9876 205.0123 14.72123456123456"
        )
    },

    "TIANGONG": {
        "norad_id": 48274,
        "country": "China",
        "launch_date": "2021-04-29",
        "purpose": "Permanent space station for microgravity research",
        "tle": (
            "1 48274U 21035A   23346.51234568  .00000231  00000-0  11234-3 0  9993",
            "2 48274  41.4697 189.4567 0005342  76.1234 283.8765 15.78987654123456"
        )
    },

    "FENGYUN-4A": {
        "norad_id": 41882,
        "country": "China",
        "launch_date": "2016-12-10",
        "purpose": "Geostationary meteorological monitoring",
        "tle": (
            "1 41882U 16077A   23346.29861111 -.00000005  00000-0  00000+0 0  9999",
            "2 41882   0.0132  95.1234 0000123  98.7654 261.2345  1.00270000123456"
        )
    },

    "YAOGAN-30": {
        "norad_id": 43014,
        "country": "China",
        "launch_date": "2017-09-29",
        "purpose": "Earth observation and electronic intelligence",
        "tle": (
            "1 43014U 17063A   23346.45601852  .00000061  00000-0  48765-4 0  9991",
            "2 43014  98.7634 142.4567 0002345  87.9876 272.0123 14.11234567123456"
        )
    },
}
# ------------------------------------------------
# UTILITIES
# ------------------------------------------------
def orbit_period_minutes(mean_motion):
    return round(1440.0 / mean_motion, 2)

def satellite_speed_kms(vel):
    return round(math.sqrt(sum(v * v for v in vel)), 3)

def compute_next_pass(sat, gs, hours=24, step=30):
    t0 = ts.now()
    t1 = t0 + timedelta(hours=hours)
    times = ts.linspace(t0, t1, int(hours * 3600 / step))

    topo = (sat - gs).at(times)
    alt, _, _ = topo.altaz()
    elev = alt.degrees

    aos = los = max_el = None
    in_pass = False

    for i in range(len(elev)):
        if elev[i] > 0 and not in_pass:
            aos = times[i]
            max_el = elev[i]
            in_pass = True
        elif elev[i] > 0 and in_pass:
            max_el = max(max_el, elev[i])
        elif elev[i] <= 0 and in_pass:
            los = times[i]
            break

    # ✅ CRITICAL SKYFIELD FIX
    if aos is not None and los is not None:
        return {
            "AOS": aos.utc_strftime("%Y-%m-%d %H:%M:%S UTC"),
            "LOS": los.utc_strftime("%Y-%m-%d %H:%M:%S UTC"),
            "max_elevation_deg": round(max_el, 2),
        }
    return None

# ------------------------------------------------
# API: LIST SATELLITES
# ------------------------------------------------
@app.get("/satellites")
def list_satellites():
    return [
        {
            "name": name,
            "country": data["country"],
            "norad_id": data["norad_id"],
            "launch_date": data["launch_date"],
        }
        for name, data in SATELLITES.items()
    ]

# ------------------------------------------------
# API: SATELLITE DETAILS
# ------------------------------------------------
@app.get("/satellite")
def satellite_details(
    satellite: str = Query(...),
    lat: float = Query(...),
    lon: float = Query(...),
):
    satellite = satellite.upper()

    if satellite not in SATELLITES:
        raise HTTPException(status_code=404, detail="Satellite not supported")

    meta = SATELLITES[satellite]
    line1, line2 = meta["tle"]

    sat = EarthSatellite(line1, line2, satellite, ts)
    now = ts.now()

    geo = sat.at(now)
    sp = geo.subpoint()

    velocity = satellite_speed_kms(geo.velocity.km_per_s)
    mean_motion = sat.model.no_kozai * 1440 / (2 * math.pi)

    gs = wgs84.latlon(lat, lon)

    return {
    "satellite": satellite,
    "server_time_utc": datetime.utcnow().isoformat(),
    "country": meta["country"],
    "launch_date": meta["launch_date"],
    "purpose": meta.get(
        "purpose",
        "Mission information not publicly disclosed"
    ),
    "orbit_period_min": orbit_period_minutes(mean_motion),
    "current_state": {
        "latitude_deg": round(sp.latitude.degrees, 4),
        "longitude_deg": round(sp.longitude.degrees, 4),
        "altitude_km": round(sp.elevation.km, 2),
        "velocity_km_s": velocity,
    },
    "next_pass": compute_next_pass(sat, gs),
    "prediction_validity": "TLE-based (~7–10 days valid)",
}
