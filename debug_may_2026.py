"""
Debug script to check May 2026 auspicious days calculation
"""
import sys
import datetime
sys.path.insert(0, r'c:\Users\kanna\SARVATOBHADRA CHAKRA')

from app import load_profiles, get_sbc_score_for_date

# Load RAJAGOPAL KANNAN profile
profiles = load_profiles()
client_data = next((p for p in profiles if p.get('name') == 'RAJAGOPAL KANNAN'), None)

if not client_data:
    print("Profile not found!")
    sys.exit(1)

print(f"Analyzing May 2026 for: {client_data['name']}")
print(f"Birth Nakshatra: {client_data['nakshatra']}")
print(f"Rasi: {client_data['rasi']}")
print("\n" + "="*80)
print(f"{'Date':<20} {'Table 1':<12} {'Table 2':<12} {'Combined':<12} {'Status'}")
print("="*80)

# Check all days in May 2026
may_start = datetime.date(2026, 5, 1)
may_end = datetime.date(2026, 5, 31)

positive_count = 0
current_date = may_start

while current_date <= may_end:
    s1, s2 = get_sbc_score_for_date(client_data, current_date)
    combined = s1 + s2
    status = "✅ POSITIVE" if combined > 0 else "❌ NEGATIVE"
    
    if combined > 0:
        positive_count += 1
    
    date_str = current_date.strftime('%d %B, %Y (%a)')
    print(f"{date_str:<20} {s1:+8.2f}    {s2:+8.2f}    {combined:+8.2f}    {status}")
    
    current_date += datetime.timedelta(days=1)

print("="*80)
print(f"\nTotal days with positive scores: {positive_count} out of 31")
print(f"Percentage: {(positive_count/31)*100:.1f}%")
