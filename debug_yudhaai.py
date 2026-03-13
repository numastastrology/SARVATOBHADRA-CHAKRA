"""
Debug script to check why YUDHAAI has no auspicious days
"""
import sys
import datetime
sys.path.insert(0, r'c:\Users\kanna\SARVATOBHADRA CHAKRA')

from app import load_profiles, get_sbc_score_for_date

# Load YUDHAAI profile
profiles = load_profiles()
client_data = next((p for p in profiles if p.get('name') == 'YUDHAAI'), None)

if not client_data:
    print("Profile not found!")
    sys.exit(1)

print(f"Analyzing next 180 days for: {client_data['name']}")
print(f"Birth Nakshatra: {client_data['nakshatra']}")
print(f"Rasi: {client_data['rasi']}")
print("\n" + "="*80)

# Check next 180 days
today = datetime.date.today()
positive_days = []
all_scores = []

for i in range(180):
    target_date = today + datetime.timedelta(days=i)
    s1, s2 = get_sbc_score_for_date(client_data, target_date)
    combined = s1 + s2
    all_scores.append(combined)
    
    if combined > 0:
        positive_days.append((target_date, s1, s2, combined))

print(f"Total days analyzed: 180")
print(f"Days with POSITIVE scores: {len(positive_days)}")
print(f"Days with NEGATIVE scores: {180 - len(positive_days)}")
print(f"Percentage positive: {(len(positive_days)/180)*100:.1f}%")
print("\n" + "="*80)

if positive_days:
    print("\n✅ POSITIVE DAYS FOUND:")
    print(f"{'Date':<20} {'Table 1':<12} {'Table 2':<12} {'Combined':<12}")
    print("="*80)
    for date, s1, s2, combined in positive_days[:20]:  # Show first 20
        date_str = date.strftime('%d %B, %Y (%a)')
        print(f"{date_str:<20} {s1:+8.2f}    {s2:+8.2f}    {combined:+8.2f}")
    if len(positive_days) > 20:
        print(f"\n... and {len(positive_days) - 20} more positive days")
else:
    print("\n❌ NO POSITIVE DAYS FOUND IN NEXT 180 DAYS")
    print("\nShowing best 10 days (least negative):")
    print(f"{'Date':<20} {'Table 1':<12} {'Table 2':<12} {'Combined':<12}")
    print("="*80)
    
    # Create list of all days with scores
    all_days = []
    for i in range(180):
        target_date = today + datetime.timedelta(days=i)
        s1, s2 = get_sbc_score_for_date(client_data, target_date)
        combined = s1 + s2
        all_days.append((target_date, s1, s2, combined))
    
    # Sort by combined score (descending)
    all_days.sort(key=lambda x: x[3], reverse=True)
    
    for date, s1, s2, combined in all_days[:10]:
        date_str = date.strftime('%d %B, %Y (%a)')
        print(f"{date_str:<20} {s1:+8.2f}    {s2:+8.2f}    {combined:+8.2f}")

print("\n" + "="*80)
print(f"Average combined score: {sum(all_scores)/len(all_scores):.2f}")
print(f"Best score: {max(all_scores):+.2f}")
print(f"Worst score: {min(all_scores):+.2f}")
