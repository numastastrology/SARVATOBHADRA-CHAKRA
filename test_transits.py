import ephem
import datetime
import math

# LAHIRI AYANAMSA (Approx for 2026)
# Ayanamsa moves ~50 arcsec per year.
# 2026 is approx 24 deg 13 mins. Let's be precise if possible, but approx is usually fine for Nakshatra level.
# Reference: Jan 2000 was ~23 deg 51 min.
# 26 years * 50" = 1300" = 21.6 mins.
# 23° 51' + 21' = 24° 12'.
LAHIRI_AYANAMSA_DEG = 24.22  # 24 deg 13 min

NAKSHATRAS = [
    "Ashwini", "Bharani", "Krittika", "Rohini", "Mrigashira", "Ardra", "Punarvasu", "Pushya", 
    "Ashlesha", "Magha", "Purva Phalguni", "Uttara Phalguni", "Hasta", "Chitra", "Swati", 
    "Vishakha", "Anuradha", "Jyeshtha", "Mula", "Purva Ashadha", "Uttara Ashadha", "Shravana", 
    "Dhanishta", "Shatabhisha", "Purva Bhadrapada", "Uttara Bhadrapada", "Revati"
]

def get_sidereal_lon(tropical_lon_rad):
    # Convert to deg
    tropical_deg = math.degrees(tropical_lon_rad)
    sidereal_deg = (tropical_deg - LAHIRI_AYANAMSA_DEG) % 360
    return sidereal_deg

def get_nakshatra(sidereal_deg):
    nak_span = 13 + (20/60) # 13 deg 20 min = 13.3333...
    index = int(sidereal_deg / nak_span)
    # Abhijit handling (Sravana/Abhijit overlap) is complex in SBC.
    # Standard SBC often lists Abhijit as a separate segment or as part of the 28 scheme.
    # The grid has distinct slots for Abjihit.
    # For now, let's just map 0-26 index.
    return NAKSHATRAS[index % 27], sidereal_deg

def calculate_transits():
    now = datetime.datetime.now()
    print(f"Date: {now}")
    
    observer = ephem.Observer()
    observer.date = now
    
    planets = {
        "Sun": ephem.Sun(),
        "Moon": ephem.Moon(),
        "Mars": ephem.Mars(),
        "Merc": ephem.Mercury(),
        "Jup": ephem.Jupiter(),
        "Ven": ephem.Venus(),
        "Sat": ephem.Saturn(),
        # Ephem doesn't have true node built-in nicely named sometimes, but usually computation is possible.
        # Approximation for Rahu (Node).
    }
    
    results = {}
    
    for name, body in planets.items():
        body.compute(now)
        sid_deg = get_sidereal_lon(body.hlon) # hlon is heliocentric? No, we need geocentric. 'lon' usually.
        # Ephem 'lon' is apparent geocentric tropical longitude.
        sid_deg = get_sidereal_lon(body.a_ra) # Wait, a_ra is Right Ascension. We need Ecliptic Longitude.
        # Ephem calculates Ecliptic lat/long?
        # Using ecliptic_lon() helper or converting.
        
        # Actually ephem object has .ecl_lon (Ecliptic Longitude) in newer versions, or we use Ecliptic(body).
        ecl = ephem.Ecliptic(body)
        sid_deg = get_sidereal_lon(ecl.lon)
        
        nak, deg = get_nakshatra(sid_deg)
        print(f"{name}: {deg:.2f}° -> {nak}")
        results[name] = nak

    return results

if __name__ == "__main__":
    calculate_transits()
