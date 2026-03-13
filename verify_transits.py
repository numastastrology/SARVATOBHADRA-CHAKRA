"""
Verify transit calculations for Feb 5, 2026
"""
import sys
import datetime
import ephem
sys.path.insert(0, r'c:\Users\kanna\SARVATOBHADRA CHAKRA')

from app import calculate_live_transits, get_sidereal_lon, get_nakshatra_name

print("="*80)
print("TRANSIT VERIFICATION FOR FEBRUARY 5, 2026")
print("="*80)

# Test for today
today = datetime.date(2026, 2, 5)
now = datetime.datetime.combine(today, datetime.time(12, 0))

print(f"\nDate: {today}")
print(f"Time: 12:00 PM (noon)")
print("\n" + "="*80)

# Calculate using the app function
print("\n1. Using calculate_live_transits():")
print("-" * 80)
transits = calculate_live_transits(on_date=today)
for planet, nak in transits.items():
    print(f"{planet:8} → {nak}")

# Manual calculation for verification
print("\n2. Manual Calculation (for verification):")
print("-" * 80)

observer = ephem.Observer()
observer.date = now

bodies = {
    "Sun": ephem.Sun(),
    "Moon": ephem.Moon(),
    "Mars": ephem.Mars(),
    "Mercury": ephem.Mercury(),
    "Jupiter": ephem.Jupiter(),
    "Venus": ephem.Venus(),
    "Saturn": ephem.Saturn()
}

for name, body in bodies.items():
    body.compute(observer)
    
    # Get tropical longitude
    trop_lon_rad = ephem.Ecliptic(body).lon
    trop_lon_deg = float(trop_lon_rad) * 180 / 3.14159265359
    
    # Convert to sidereal
    sid_lon = get_sidereal_lon(trop_lon_rad)
    
    # Get nakshatra
    nak = get_nakshatra_name(sid_lon)
    
    print(f"{name:8} → Trop: {trop_lon_deg:7.2f}° | Sid: {sid_lon:7.2f}° | Nakshatra: {nak}")

# Rahu/Ketu calculation
jd = ephem.julian_date(now)
t = (jd - 2451545.0) / 36525
mean_node_trop = (125.04452 - 1934.136261 * t) % 360
mean_node_sid = (mean_node_trop - 24.22) % 360

rahu_nak = get_nakshatra_name(mean_node_sid)
ketu_sid = (mean_node_sid + 180) % 360
ketu_nak = get_nakshatra_name(ketu_sid)

print(f"Rahu     → Trop: {mean_node_trop:7.2f}° | Sid: {mean_node_sid:7.2f}° | Nakshatra: {rahu_nak}")
print(f"Ketu     → Trop: {(mean_node_trop+180)%360:7.2f}° | Sid: {ketu_sid:7.2f}° | Nakshatra: {ketu_nak}")

print("\n" + "="*80)
print("\nEXPECTED VALUES (from user):")
print("-" * 80)
print("Saturn   → Uttara Bhadrapada (UB)")
print("Venus    → Dhanishta (Avittam)")
print("Mercury  → Dhanishta (Avittam)")
print("="*80)
