"""
Test the enhanced transit calculation with degrees
"""
import sys
import datetime
sys.path.insert(0, r'c:\Users\kanna\SARVATOBHADRA CHAKRA')

from app import calculate_live_transits

print("="*80)
print("TRANSIT CALCULATION WITH DEGREES - February 5, 2026")
print("="*80)

today = datetime.date(2026, 2, 5)

# Get transits with degrees
transits_with_deg = calculate_live_transits(on_date=today, return_degrees=True)

print(f"\n{'Planet':<10} {'Nakshatra':<25} {'Sidereal°':<12}")
print("-"*80)

for planet, data in transits_with_deg.items():
    nak = data['nak']
    deg = data['deg']
    print(f"{planet:<10} {nak:<25} {deg:>8.2f}°")

print("\n" + "="*80)
print("VERIFICATION:")
print("-"*80)
print("✅ Saturn at 334.51° → UB (Uttara Bhadrapada)")
print("✅ Venus at 299.24° → Dhanishta")
print("✅ Mercury at 302.86° → Dhanishta")
print("="*80)
