"""
Check Nakshatra boundaries and verify calculations
"""

# Nakshatra boundaries (each 13.333 degrees)
nak_span = 360 / 27  # 13.333...

nakshatras = [
    "Ashwini", "Bharani", "Krittika", "Rohini", "Mrigashira", "Ardra", 
    "Punarvasu", "Pushya", "Ashlesha", "Magha", "Purva Phalguni", 
    "Uttara Phalguni", "Hasta", "Chitra", "Swati", "Vishakha", 
    "Anuradha", "Jyeshtha", "Mula", "Purva Ashadha", "Uttara Ashadha",
    "Shravana", "Dhanishta", "Shatabh", "Purva Bhadrapada", 
    "Uttara Bhadrapada", "Revati"
]

print("="*80)
print("NAKSHATRA BOUNDARIES (Sidereal Longitude)")
print("="*80)
print(f"{'Index':<6} {'Nakshatra':<20} {'Start°':<10} {'End°':<10}")
print("-"*80)

for i, nak in enumerate(nakshatras):
    start = i * nak_span
    end = (i + 1) * nak_span
    print(f"{i:<6} {nak:<20} {start:>7.2f}°   {end:>7.2f}°")

print("\n" + "="*80)
print("CHECKING SPECIFIC PLANETS:")
print("="*80)

# Saturn at 334.51°
saturn_deg = 334.51
saturn_idx = int(saturn_deg / nak_span)
print(f"\nSaturn at {saturn_deg}°")
print(f"  Index: {saturn_idx}")
print(f"  Nakshatra: {nakshatras[saturn_idx]}")
print(f"  Boundary: {saturn_idx * nak_span:.2f}° - {(saturn_idx + 1) * nak_span:.2f}°")

# Venus at 299.24°
venus_deg = 299.24
venus_idx = int(venus_deg / nak_span)
print(f"\nVenus at {venus_deg}°")
print(f"  Index: {venus_idx}")
print(f"  Nakshatra: {nakshatras[venus_idx]}")
print(f"  Boundary: {venus_idx * nak_span:.2f}° - {(venus_idx + 1) * nak_span:.2f}°")

# Mercury at 302.86°
mercury_deg = 302.86
mercury_idx = int(mercury_deg / nak_span)
print(f"\nMercury at {mercury_deg}°")
print(f"  Index: {mercury_idx}")
print(f"  Nakshatra: {nakshatras[mercury_idx]}")
print(f"  Boundary: {mercury_idx * nak_span:.2f}° - {(mercury_idx + 1) * nak_span:.2f}°")

print("\n" + "="*80)
print("EXPECTED vs CALCULATED:")
print("="*80)
print(f"Saturn:  Expected = UB (Uttara Bhadrapada) | Calculated = {nakshatras[saturn_idx]}")
print(f"Venus:   Expected = Dhanishta             | Calculated = {nakshatras[venus_idx]}")
print(f"Mercury: Expected = Dhanishta             | Calculated = {nakshatras[mercury_idx]}")
print("="*80)

# Check if UB boundaries
print("\n" + "="*80)
print("DETAILED ANALYSIS:")
print("="*80)
print("\nUttara Bhadrapada (Index 25):")
print(f"  Range: {25 * nak_span:.2f}° - {26 * nak_span:.2f}°")
print(f"  Range: 333.33° - 346.67°")
print(f"  Saturn at 334.51° → {'INSIDE UB' if 333.33 <= saturn_deg < 346.67 else 'OUTSIDE UB'}")

print("\nRevati (Index 26):")
print(f"  Range: {26 * nak_span:.2f}° - {27 * nak_span:.2f}°")
print(f"  Range: 346.67° - 360.00°")
print(f"  Saturn at 334.51° → {'INSIDE Revati' if 346.67 <= saturn_deg < 360 else 'OUTSIDE Revati'}")

print("\nDhanishta (Index 22):")
print(f"  Range: {22 * nak_span:.2f}° - {23 * nak_span:.2f}°")
print(f"  Range: 293.33° - 306.67°")
print(f"  Venus at 299.24° → {'INSIDE Dhanishta' if 293.33 <= venus_deg < 306.67 else 'OUTSIDE Dhanishta'}")
print(f"  Mercury at 302.86° → {'INSIDE Dhanishta' if 293.33 <= mercury_deg < 306.67 else 'OUTSIDE Dhanishta'}")

print("\nShatabh (Index 23):")
print(f"  Range: {23 * nak_span:.2f}° - {24 * nak_span:.2f}°")
print(f"  Range: 306.67° - 320.00°")
print(f"  Venus at 299.24° → {'INSIDE Shatabh' if 306.67 <= venus_deg < 320 else 'OUTSIDE Shatabh'}")
print(f"  Mercury at 302.86° → {'INSIDE Shatabh' if 306.67 <= mercury_deg < 320 else 'OUTSIDE Shatabh'}")
