import streamlit as st
import datetime
import io
import json
import os
import random
import ephem
import math
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.units import inch, cm
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak, Image as PImage
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_JUSTIFY
from reportlab.graphics.shapes import Drawing, Circle, Rect, String, Group, Polygon
from reportlab.graphics import renderPDF

# --- CONFIGURATION & STYLING ---
st.set_page_config(
    page_title="Sarvatobhadra Chakra Predictions",
    page_icon="🔮",
    layout="wide"
)

# Premium Color Palette (Hex)
COLOR_ROYAL_BLUE = "#1E3A8A"  # Dark Blue
COLOR_GOLD = "#D4AF37"        # Metallic Gold
COLOR_EMERALD = "#10B981"     # Emerald Green
COLOR_MAROON = "#800000"      # Maroon
COLOR_TEXT_DARK = "#1F2937"   # Dark Gray

# ReportLab Colors
RL_ROYAL_BLUE = colors.HexColor(COLOR_ROYAL_BLUE)
RL_GOLD = colors.HexColor(COLOR_GOLD)
RL_EMERALD = colors.HexColor(COLOR_EMERALD)
RL_MAROON = colors.HexColor(COLOR_MAROON)
RL_TEXT = colors.HexColor(COLOR_TEXT_DARK)

# --- PROFILE MANAGEMENT (List Based) ---
PROFILES_FILE = "profiles.json"

def load_profiles():
    """Load profiles as a list of dictionaries."""
    if not os.path.exists(PROFILES_FILE):
        return []
    try:
        with open(PROFILES_FILE, 'r') as f:
            data = json.load(f)
            if isinstance(data, dict): # Migrate old dict format to list
                return list(data.values())
            return data
    except:
        return []

class DateTimeEncoder(json.JSONEncoder):
    def default(self, o):
        if isinstance(o, (datetime.date, datetime.datetime)):
            return o.isoformat()
        if isinstance(o, datetime.time):
            return o.strftime('%H:%M:%S')
        return super().default(o)

def save_profiles(profiles_list):
    """Save the list of profile dictionaries to disk."""
    with open(PROFILES_FILE, 'w') as f:
        json.dump(profiles_list, f, indent=4, cls=DateTimeEncoder)

def delete_profile_from_disk(name_to_delete):
    """Delete a profile by name from the list."""
    profiles = load_profiles()
    profiles = [p for p in profiles if p.get('name') != name_to_delete]
    save_profiles(profiles)

# --- DATA MAPPINGS ---
NAKSHATRAS = [
    "Ashwini (Ashwini)", "Bharani (Bharani)", "Krittika (Karthigai)", "Rohini (Rohini)", 
    "Mrigashira (Mrigasheerisham)", "Ardra (Thiruvathirai)", "Punarvasu (Punarpoosam)", 
    "Pushya (Poosam)", "Ashlesha (Ayilyam)", "Magha (Magam)", "Purva Phalguni (Pooram)", 
    "Uttara Phalguni (Uthiram)", "Hasta (Hastam)", "Chitra (Chithirai)", "Swati (Swathi)", 
    "Vishakha (Visakam)", "Anuradha (Anusham)", "Jyeshtha (Kettai)", "Mula (Moolam)", 
    "Purva Ashadha (Pooradam)", "Uttara Ashadha (Uthiradam)", "Shravana (Thiruvonam)", 
    "Dhanishta (Avittam)", "Shatabhisha (Sathayam)", "Purva Bhadrapada (Poorattathi)", 
    "Uttara Bhadrapada (Uthirattathi)", "Revati (Revathi)"
]

RASIS = [
    "Aries (Mesham)", "Taurus (Rishabam)", "Gemini (Mithunam)", "Cancer (Kadagam)", 
    "Leo (Simmam)", "Virgo (Kanni)", "Libra (Thulaam)", "Scorpio (Vrischikam)", 
    "Sagittarius (Dhanusu)", "Capricorn (Makaram)", "Aquarius (Kumbam)", "Pisces (Meenam)"
]

TITHIS = [
    "Shukla Pratipada (Valarpirai Prathamai)", "Shukla Dwitiya (Valarpirai Dvithiyai)", 
    "Shukla Tritiya (Valarpirai Thrithiyai)", "Shukla Chaturthi (Valarpirai Chaturthi)", 
    "Shukla Panchami (Valarpirai Panchami)", "Shukla Shashthi (Valarpirai Shashti)", 
    "Shukla Saptami (Valarpirai Saptami)", "Shukla Ashtami (Valarpirai Ashtami)", 
    "Shukla Navami (Valarpirai Navami)", "Shukla Dashami (Valarpirai Dasami)", 
    "Shukla Ekadashi (Valarpirai Ekadasi)", "Shukla Dwadashi (Valarpirai Dvadasi)", 
    "Shukla Trayodashi (Valarpirai Trayodasi)", "Shukla Chaturdashi (Valarpirai Chaturdasi)", 
    "Purnima (Pournami)", 
    "Krishna Pratipada (Theipirai Prathamai)", "Krishna Dwitiya (Theipirai Dvithiyai)", 
    "Krishna Tritiya (Theipirai Thrithiyai)", "Krishna Chaturthi (Theipirai Chaturthi)", 
    "Krishna Panchami (Theipirai Panchami)", "Krishna Shashthi (Theipirai Shashti)", 
    "Krishna Saptami (Theipirai Saptami)", "Krishna Ashtami (Theipirai Ashtami)", 
    "Krishna Navami (Theipirai Navami)", "Krishna Dashami (Theipirai Dasami)", 
    "Krishna Ekadashi (Theipirai Ekadasi)", "Krishna Dwadashi (Theipirai Dvadasi)", 
    "Krishna Trayodashi (Theipirai Trayodasi)", "Krishna Chaturdashi (Theipirai Chaturdasi)", 
    "Amavasya (Amavasai)"
]

# --- PREDICTION CONTENT (Expanded) ---
# Note: LUCK_FACTORS will be dynamically generated in create_pdf based on client data
LUCK_FACTORS_TEMPLATE = {
    "Weekly Luck Factor": ["Thursday and Friday align well.", "SBC Coordinates favorable.", "Mid-week stress possible.", "Financial gains on Monday.", "Weekend brings clarity."],
    "Monthly Luck Factor": ["Prosperity cycle peaks in Week 2.", "New Moon phase caution.", "Health requires attention.", "Career jump visible.", "Relationship harmony improving."],
    "Yearly Luck Factor": ["Overall upward mobility.", "Karmic turn in July.", "Wealth accumulation indicated.", "Spirituality deepens.", "Travel to west fruitful."]
}

# 5 Points minimum per category
LIFE_CATEGORIES = {
    "Personal Life & Relationships": {
        "icon": "❤️", "score": 85, "color": RL_MAROON,
        "points": [
            "<b>Compatibility:</b> Harmony with partner ranks high (85%) this period.",
            "<b>Family Peace:</b> Domestic environment is stable after recent fluctuations.",
            "<b>Events:</b> Good time for organizing auspicious family gatherings or poojas.",
            "<b>Communication:</b> Understanding with spouse deepens through honest dialogue.",
            "<b>Conflict:</b> Avoid unnecessary arguments during Mars transit phases (Tuesdays).",
            "<b>New Bonds:</b> Singles may meet a significant connection via family network.",
            "<b>Parents:</b> Health of elders needs minor attention but is generally stable.",
            "<b>Social Circle:</b> Friends will be supportive in personal endeavors.",
            "<b>Home:</b> Renovation or redecoration of living space is favored.",
            "<b>Resolution:</b> Old grudges with relatives will dissolve naturally."
        ]
    },
    "Career & Professional Growth": {
        "icon": "💼", "score": 92, "color": RL_ROYAL_BLUE,
        "points": [
            "<b>Promotion Timing:</b> Excellent SBC alignment suggests a promotion or role elevation is imminent in the next quarter.",
            "<b>Job Change:</b> A favorable window for switching jobs opens post-Jupiter transit; scout for opportunities now.",
            "<b>Obstacles (Vedha):</b> Minor 'Frontal Vedha' from Saturn may cause temporary delays in approvals; patience is advised.",
            "<b>Industry Suitability:</b> Your Nakshatra aligns strongly with Finance, Technology, and Consultancy sectors.",
            "<b>Recognition:</b> Sun's 'Sparsha' (touch) on your work house indicates upcoming recognition or awards.",
            "<b>Financial Stability:</b> Professional efforts will directly translate to increased wealth accumulation this year.",
            "<b>Leadership:</b> You will be called upon to lead a critical team or project; accept this challenge.",
            "<b>Skill Development:</b> Now is the ideal time to invest in a certification or advanced training.",
            "<b>Networking:</b> Professional connections made this month will yield long-term dividends.",
            "<b>Work-Life Balance:</b> While career soars, ensure you do not neglect personal rejuvenation."
        ]
    },
    "Finance & Wealth": {
        "icon": "💰", "score": 78, "color": RL_GOLD,
        "points": [
            "<b>Investment Gains:</b> Seeds sown in previous years are ready for harvest; expect returns.",
            "<b>Speculation Warning:</b> Avoid high-risk stock trading/crypto this month due to Rahu's influence.",
            "<b>Asset Purchase:</b> Good alignment for purchasing land or gold as a long-term hedge.",
            "<b>Liquid Cash:</b> Cash flow will be stable, but avoid unnecessary luxury splurges.",
            "<b>Debt Management:</b> A great period to restructure or pay off high-interest loans.",
            "<b>Family Wealth:</b> Inheritance or gains through spouse/partner are indicated.",
            "<b>Business Profit:</b> ROI on recent business expansions will start becoming visible.",
            "<b>Savings Plan:</b> Automate your savings now; your discipline levels are high.",
            "<b>Unexpected Expenses:</b> Set aside a buffer for vehicle or home maintenance costs.",
            "<b>Philanthropy:</b> Donating a fraction of wealth now will clear karmic financial blockages."
        ]
    },
    "Health & Well-being": {
        "icon": "🌿", "score": 88, "color": RL_EMERALD,
        "points": [
            "<b>Vitality:</b> Overall physical energy is high; a great time to start a fitness regime.",
            "<b>Digestive Fire:</b> Pay attention to gut health; avoid overly spicy or processed foods.",
            "<b>Mental Peace:</b> Meditation is strictly recommended to counter minor anxiety spikes.",
            "<b>Sleep Hygiene:</b> Improve sleep quality by disconnecting from screens 1 hour before bed.",
            "<b>Seasonal Allergies:</b> Vulnerability to pollen or dust is indicated; take precautions.",
            "<b>Bone Health:</b> Calcium intake should be monitored; good for joint flexibility.",
            "<b>Hydration:</b> Water element is weak in the chakra; increase daily fluid intake.",
            "<b>Healing:</b> Recovery from any past ailments will be swift during this period.",
            "<b>Eye Care:</b> Limit digital strain; regular eye exercises are beneficial.",
            "<b>Preventative Checkup:</b> A routine full-body checkup is advised for peace of mind."
        ]
    },
    "Foreign Connections": {
        "icon": "🌐", "score": 76, "color": RL_ROYAL_BLUE,
        "points": [
            "<b>International Contacts:</b> Favorable transit alignment suggests new connections with overseas entities or individuals.",
            "<b>Import/Export:</b> Support for businesses involving cross-border trade if currently active.",
            "<b>Visa & Documentation:</b> Positive energy for clearing stuck immigration or travel papers.",
            "<b>Foreign Income:</b> Potential for gains through foreign exchange or offshore investments.",
            "<b>Settlement:</b> High stability for those seeking residency or long-term stay in a foreign land.",
            "<b>Global Networking:</b> Digital reach across borders will yield significant professional results.",
            "<b>Cultural Exploration:</b> Good time for learning foreign languages or exploring global traditions.",
            "<b>Distant Partnerships:</b> Collaboration with foreign partners will be smoother than usual.",
            "<b>Legal Compliance:</b> Ensure all international trade laws are strictly followed to avoid minor Vedha.",
            "<b>Technological Bridge:</b> Use technology to bridge the distance with offshore stakeholders."
        ]
    },
    "Job vs Business (Suitability)": {
        "icon": "⚖️", "score": 82, "color": RL_GOLD,
        "points": [
            "<b>Professional Stability:</b> Current SBC favorability is higher for structured corporate roles (Job).",
            "<b>Entrepreneurial Risk:</b> If starting a business, wait for the Moon to clear the 'Vinaash' star.",
            "<b>Service Sector:</b> High success rate for those in consultancy or service-based jobs.",
            "<b>Trade Ventures:</b> Retail and wholesale business owners see a surge in customer footfall.",
            "<b>Decision Phase:</b> A critical week to decide between full-time employment and freelance business.",
            "<b>Management Roles:</b> Leadership in a job setting is more auspicious than solo entrepreneurship now.",
            "<b>Startup Success:</b> Middle of the quarter is ideal for those launching a new startup.",
            "<b>Financial Hedging:</b> Maintain your current job while testing the waters for a side business.",
            "<b>Government Jobs:</b> Strong support for those appearing for civil service or public sector exams.",
            "<b>Corporate Ladder:</b> Internal promotions in a job environment are highly indicated this season."
        ]
    },
    "Travel & Relocation": {
        "icon": "✈️", "score": 70, "color": RL_ROYAL_BLUE,
        "points": [
            "<b>Short Trips:</b> Frequent short-distance travels for work will allow for networking.",
            "<b>Overseas Travel:</b> Long-distance travel is favored after the next lunar eclipse.",
            "<b>Relocation:</b> Moving homes or offices is supported and will bring better energy.",
            "<b>Visa/Docs:</b> Any stuck paperwork regarding travel will clear up smoothly.",
            "<b>Pilgrimage:</b> A spiritual journey to a water-side temple is highly auspicious.",
            "<b>Vehicle Safety:</b> Drive carefully on Tuesdays and Saturdays; check vehicle tires.",
            "<b>Vacation Planning:</b> Plan a family retreat to a hill station for mental detox.",
            "<b>Business Travel:</b> Trips for negotiation will yield 80% success rates.",
            "<b>Directions:</b> Travel towards the North or East brings maximum gains.",
            "<b>Delays:</b> Be prepared for minor flight/train delays; keep a flexible itinerary."
        ]
    },
    "Spiritual & Metaphysical Growth": {
        "icon": "🕉️", "score": 95, "color": RL_ROYAL_BLUE,
        "points": [
            "<b>Karmic Clearing:</b> Deep meditative states are easily accessible now.",
            "<b>Deity Worship:</b> Propitiating Lord Shiva or Vishnu will remove current obstacles.",
            "<b>Mantra Sadhana:</b> Starting a new Japa practice (e.g., Gayatri) is highly favored.",
            "<b>Charity (Dana):</b> Donating food on Thursdays improves Jupiter's blessings.",
            "<b>Intuition:</b> Your gut feelings are accurate; trust your inner voice.",
            "<b>Yogic Practices:</b> Incorporate Pranayama to balance inner Prana flow.",
            "<b>Scriptural Study:</b> Reading ancient texts/Gita will provide answers to life questions.",
            "<b>Guru Connection:</b> You may meet a mentor or spiritual guide soon.",
            "<b>Dream Messages:</b> Pay attention to vivid dreams; they carry subconscious guidance.",
            "<b>Silence (Mauna):</b> Practicing silence for 1 hour daily will recharge your aura."
        ]
    },
    "Event Forecasting": {
        "icon": "📅", "score": 80, "color": RL_MAROON,
        "points": [
            "<b>Exam Success:</b> Competitive exams or interviews will have positive outcomes.",
            "<b>Legal Matters:</b> Court cases or disputes are trending towards a settlement.",
            "<b>Social Gatherings:</b> You will be the center of attention at upcoming family events.",
            "<b>New Ventures:</b> Launching a product or website is auspicious this full moon.",
            "<b>Conflicts:</b> Avoid arguments with siblings; the energy is volatile there.",
            "<b>Celebrations:</b> A marriage or childbirth in the extended family is indicated.",
            "<b>Property Deals:</b> Buying/Selling agreements can be signed with confidence.",
            "<b>Political Favor:</b> Dealing with government authorities will be smooth.",
            "<b>Networking Events:</b> Attend industry meetups; they spark new ideas.",
            "<b>Creative Output:</b> Artistic endeavors (writing, music) will flow effortlessly."
        ]
    },
    "Education": {
        "icon": "🎓", "score": 75, "color": RL_ROYAL_BLUE,
        "points": [
            "<b>Higher Studies:</b> Applications for Masters/PhD have a high acceptance chance.",
            "<b>Skill Upgrade:</b> Technical skills (coding, AI, analysis) are favored.",
            "<b>Focus Levels:</b> Concentration is sharp, but distractions from phone need control.",
            "<b>Scholarships:</b> Financial aid for education is visible in the chart.",
            "<b>Mentorship:</b> Seek guidance from a senior professor; they hold the key.",
            "<b>Research:</b> Deep dive research projects will yield breakthrough results.",
            "<b>Peer Group:</b> Study groups will be more effective than solo study now.",
            "<b>Language Learning:</b> Great time to pick up a new language or communication skill.",
            "<b>Licensing:</b> Professional licensure exams will be cleared.",
            "<b>Teaching:</b> You may find joy in teaching or tutoring others."
        ]
    },
    "Children": {
        "icon": "👶", "score": 82, "color": RL_GOLD,
        "points": [
            "<b>Progeny:</b> Good window for planning a child if applicable.",
            "<b>Child's Health:</b> Monitor seasonal colds/coughs for younger children.",
            "<b>Academic Success:</b> Children will perform well in school/sports.",
            "<b>Bonding:</b> Spend quality time; the emotional bond needs strengthening.",
            "<b>Talent:</b> A latent creative talent in your child will surface.",
            "<b>Behavior:</b> Tech addiction in children needs gentle curbing.",
            "<b>Traveling:</b> A trip with children will be memorable and fun.",
            "<b>Investments:</b> Start a secure financial plan for your child's future.",
            "<b>Sibling Bond:</b> Relationship between siblings will improve.",
            "<b>Blessings:</b> Ancestral blessings are protecting the younger generation."
        ]
    }
}

ALL_CATEGORIES_LIST = list(LUCK_FACTORS_TEMPLATE.keys()) + ["Daily Luck Factor"] + list(LIFE_CATEGORIES.keys())

# --- LIVE TRANSIT CALCULATION ---
def standardize_nak(text):
    if not text: return ""
    # Standardize names to simple keys used in grid construction
    clean = text.split(' (')[0].split('(')[0].strip()
    mapping = {
        "Mrigashirsha": "Mriga", "Mrigasheerisham": "Mriga", "Mrigasira": "Mriga",
        "Punarvasu": "Punar", "Punarpoosam": "Punar",
        "Purva Phalguni": "PP", "Pooram": "PP",
        "Uttara Phalguni": "UP", "Uthiram": "UP",
        "Purva Ashadha": "PA", "Pooradam": "PA",
        "Uttara Ashadha": "UA", "Uthiradam": "UA",
        "Purva Bhadrapada": "PB", "Poorattathi": "PB", "Purva Bhadra": "PB",
        "Uttara Bhadrapada": "UB", "Uthirattathi": "UB", "Uttara Bhadra": "UB",
        "Shatabhisha": "Shatabh", "Sathayam": "Shatabh", "Shatabhishak": "Shatabh",
        "Dhanishta": "Dhanishta", "Avittam": "Dhanishta"
    }
    return mapping.get(clean, clean)

def get_sidereal_lon(tropical_lon_rad):
    # Lahiri Ayanamsa (Approx for 2026: ~24.22 deg)
    LAHIRI_AYANAMSA_DEG = 24.22 
    tropical_deg = math.degrees(tropical_lon_rad)
    sidereal_deg = (tropical_deg - LAHIRI_AYANAMSA_DEG) % 360
    return sidereal_deg

def get_nakshatra_name(sidereal_deg):
    """Convert sidereal longitude to Nakshatra name."""
    # 360 / 27 = 13.3333...
    nak_span = 360 / 27
    index = int(sidereal_deg / nak_span)
    
    # Ensure index is within bounds (0-26)
    standard_idx = index % 27
    
    # Direct mapping - NAKSHATRAS list has 27 items (no Abhijit)
    full_name = NAKSHATRAS[standard_idx]
    return standardize_nak(full_name)

def calculate_live_transits(on_date=None, return_degrees=False):
    """
    Calculate current planetary transits.
    
    Args:
        on_date: Date to calculate transits for (default: now)
        return_degrees: If True, return dict with 'nak' and 'deg' for each planet
    
    Returns:
        If return_degrees=False: dict of {planet: nakshatra_name}
        If return_degrees=True: dict of {planet: {'nak': name, 'deg': sidereal_longitude}}
    """
    try:
        if on_date is None:
            now = datetime.datetime.now()
        else:
            # If on_date is a date object, convert to datetime at noon
            if isinstance(on_date, datetime.date) and not isinstance(on_date, datetime.datetime):
                now = datetime.datetime.combine(on_date, datetime.time(12, 0))
            else:
                now = on_date
        results = {}
        
        # 1. Ephem Bodies
        bodies = {
            "Sun": ephem.Sun(), "Moon": ephem.Moon(), "Mars": ephem.Mars(),
            "Merc": ephem.Mercury(), "Jup": ephem.Jupiter(), "Ven": ephem.Venus(),
            "Sat": ephem.Saturn()
        }
        observer = ephem.Observer()
        observer.date = now
        
        for name, body in bodies.items():
            body.compute(observer)
            # Use ephem.Ecliptic to get longitude reliably
            sid = get_sidereal_lon(ephem.Ecliptic(body).lon)
            nak_name = get_nakshatra_name(sid)
            
            if return_degrees:
                results[name] = {'nak': nak_name, 'deg': round(sid, 2)}
            else:
                results[name] = nak_name
            
        # 2. Rahu/Ketu (Mean Node)
        # L = 125.04 - 1934.136 * T (T in centuries from J2000)
        jd = ephem.julian_date(now)
        t = (jd - 2451545.0) / 36525
        mean_node_trop = (125.04452 - 1934.136261 * t) % 360
        mean_node_sid = (mean_node_trop - 24.22) % 360
        
        rahu_nak = get_nakshatra_name(mean_node_sid)
        ketu_sid = (mean_node_sid + 180) % 360
        ketu_nak = get_nakshatra_name(ketu_sid)
        
        if return_degrees:
            results["Rahu"] = {'nak': rahu_nak, 'deg': round(mean_node_sid, 2)}
            results["Ketu"] = {'nak': ketu_nak, 'deg': round(ketu_sid, 2)}
            results["Lagna"] = {'nak': "UP", 'deg': 0.0}  # Default (Location dependent)
        else:
            results["Rahu"] = rahu_nak
            results["Ketu"] = ketu_nak
            results["Lagna"] = "UP"  # Default (Location dependent)
        
        return results
    except Exception as e:
        print(f"Error calculating transits: {e}")
        # Fallback to default values
        if return_degrees:
            return {
                "Sun": {'nak': "Shravana", 'deg': 0.0}, "Mars": {'nak': "Shravana", 'deg': 0.0},
                "Merc": {'nak': "Dhanishta", 'deg': 0.0}, "Moon": {'nak': "Magha", 'deg': 0.0},
                "Jup": {'nak': "Punar", 'deg': 0.0}, "Ven": {'nak': "Dhanishta", 'deg': 0.0},
                "Sat": {'nak': "UB", 'deg': 0.0}, "Rahu": {'nak': "Shatabh", 'deg': 0.0},
                "Ketu": {'nak': "PP", 'deg': 0.0}, "Lagna": {'nak': "UP", 'deg': 0.0}
            }
        else:
            return {
                "Sun": "Shravana", "Mars": "Shravana", "Merc": "Dhanishta",
                "Moon": "Magha", "Jup": "Punar", "Ven": "Dhanishta", "Sat": "UB",
                "Rahu": "Shatabh", "Ketu": "PP", "Lagna": "UP"
            }

# --- VEDHA LOGIC ---
def is_aligned(r1, c1, r2, c2):
    # Orthogonal
    if r1 == r2 or c1 == c2: return "Front"
    # Diagonal
    if abs(r1 - r2) == abs(c1 - c2): return "Cross"
    return None

def get_remedy(planet):
    remedies = {
        "Sun": "Offer Water to Sun at sunrise; Donate Wheat.",
        "Moon": "Donate Rice or Milk on Mondays.",
        "Mars": "Donate Red Lentils (Masoor Dal) on Tuesdays.",
        "Merc": "Donate Green Gram (Moong) on Wednesdays.",
        "Jup":  "Donate Chickpeas (Chana) on Thursdays.",
        "Ven":  "Donate White Beans/Clothes on Fridays.",
        "Sat":  "Light Sesame Oil Lamp; Donate Black Sesame.",
        "Rahu": "Donate Black Gram (Urad); Meditate.",
        "Ketu": "Donate Horse Gram (Kollu); Feed strays.",
        "Lagna": "Strengthen Lagna Lord."
    }
    return remedies.get(planet, "General Charity.")

TAMIL_NAK_MAP = {
    "Ashwini": "Ashwini", "Bharani": "Bharani", "Krittika": "Karthigai", "Rohini": "Rohini", 
    "Mriga": "Mrigasiram", "Ardra": "Thiruvathirai", "Punar": "Punarpoosam", "Pushya": "Poosam", 
    "Ashlesha": "Ayilyam", "Magha": "Magam", "PP": "Pooram", "UP": "Uthiram", 
    "Hasta": "Hastam", "Chitra": "Chithirai", "Swati": "Swathi", "Vishakha": "Visakam", 
    "Anuradha": "Anusham", "Jyeshtha": "Kettai", "Mula": "Moolam", "PA": "Pooradam", 
    "UA": "Uthiradam", "Shravana": "Thiruvonam", "Dhanishta": "Avittam", "Shatabh": "Sadayam", 
    "PB": "Poorattathi", "UB": "Uthirattathi", "Revati": "Revathi", "Abhijit": "Abhijit"
}
FULL_NAME_MAP = {
    "Mriga": "Mrigashira", "Punar": "Punarvasu", "PP": "Purva Phalguni", "UP": "Uttara Phalguni",
    "PA": "Purva Ashadha", "UA": "Uttara Ashadha", "Shatabh": "Shatabhisha", "PB": "Purva Bhadrapada",
    "UB": "Uttara Bhadrapada"
}

def get_fancy_nak_name(short_code):
    full = FULL_NAME_MAP.get(short_code, short_code)
    tamil = TAMIL_NAK_MAP.get(short_code, full)
    if full == tamil or not tamil: return full
    return f"{full}<br/>({tamil})"

def get_planet_score(planet_entry):
    # Input format: "Jup (T)" or "Sat (T)"
    p = planet_entry.split(' ')[0].strip()
    if p in ["Jup", "Ven", "Merc", "Moon"]: return 0.75 # Standard benefic weight
    if p in ["Sat", "Mars", "Sun", "Rahu", "Ketu"]: return -1.0 # Standard malefic weight
    return 0.0

def is_aligned(r1, c1, r2, c2):
    # Frontal (Horizontal)
    if r1 == r2: return "Frontal"
    # Frontal (Vertical)
    if c1 == c2: return "Frontal"
    # Diagonal (Left/Right)
    if abs(r1 - r2) == abs(c1 - c2): return "Diagonal"
    return None

def calculate_vedha_report(user_coords, transits, nak_coords, target_name="User Star"):
    ur, uc = user_coords
    hits = []
    active_planets = []
    vedha_pairs = []
    
    for planet, nak in transits.items():
        if nak not in nak_coords: continue
        pr, pc = nak_coords[nak]
        
        alignment = is_aligned(ur, uc, pr, pc)
        # Check for Conjunction (Same Cell)
        if (ur, uc) == (pr, pc): alignment = "Conjunction"
        
        if alignment:
            type_str = f"{alignment} Vedha"
            if alignment == "Conjunction": type_str = "Conjunction"
            
            cat = "General"
            
            # Categories based on Target
            if "Sign" in target_name: cat = "Health/Body"
            elif "Tithi" in target_name: cat = "Mental State"
            elif "Star" in target_name: 
                if planet in ["Sat", "Rahu", "Ketu"]: cat = "Stress/Health"
                else: cat = "Finance/Relation"
            
            # Use Fancy Name
            transit_nak_display = get_fancy_nak_name(nak)
            
            hits.append([
                target_name, f"{planet}<br/>(in {transit_nak_display})", f"{planet} (T)", 
                f"{type_str}", cat, get_remedy(planet)
            ])
            active_planets.append((pr, pc))
            vedha_pairs.append(((pr, pc), (ur, uc)))
            
    return hits, active_planets, vedha_pairs

# --- SCORING HELPERS (Moved to Global Scope) ---

def analyze_vedha_details(target_cell, transits, nak_mapping):
    ur, uc = target_cell
    benefics = []
    malefics = []
    
    for planet, nak in transits.items():
        if nak not in nak_mapping: continue
        pr, pc = nak_mapping[nak]
        if (ur == pr and uc == pc): # Conjunction
             p_base = planet.split(' ')[0]
             if p_base in ["Jup", "Ven", "Merc", "Moon"]: benefics.append(p_base)
             elif p_base in ["Sat", "Mars", "Sun", "Rahu", "Ketu"]: malefics.append(p_base)
             continue
             
        # Check Geometric Alignment
        is_hit = False
        r_diff = abs(ur - pr)
        c_diff = abs(uc - pc)
        
        if (ur == pr or uc == pc): is_hit = True # Front/Side
        elif (r_diff == c_diff): is_hit = True # Diagonal lines
        
        if is_hit:
            p_base = planet.split(' ')[0]
            if p_base in ["Jup", "Ven", "Merc", "Moon"]:
                if p_base not in benefics: benefics.append(p_base)
            elif p_base in ["Sat", "Mars", "Sun", "Rahu", "Ketu"]:
                if p_base not in malefics: malefics.append(p_base)
                
    return benefics, malefics

def find_grid_cell(query, grid_ref):
    if not query: return None
    q = query.lower().strip()
    for r in range(9):
        for c in range(9):
            # Clean cell text (remove HTML)
            cell_text = str(grid_ref[r][c]).replace("<b>","").replace("</b>","").replace("<br/>"," ").lower()
            # Check for token match
            if q == cell_text or q in cell_text.split():
                return (r, c)
            # Partial match for vowels/consonants
            if len(q) == 1 and q in cell_text: 
                return (r, c)
    return None

# --- GRID CONSTRUCTION HELPER ---
def get_sbc_grid_layout():
    grid = [["" for _ in range(9)] for _ in range(9)]
    top_naks = ["Ashwini", "Bharani", "Krittika", "Rohini", "Mriga", "Ardra", "Punar"]
    right_naks = ["Pushya", "Ashlesha", "Magha", "PP", "UP", "Hasta", "Chitra"]
    bottom_naks = ["Swati", "Vishakha", "Anuradha", "Jyeshtha", "Mula", "PA", "UA"] 
    left_naks = ["Abhijit", "Shravana", "Dhanishta", "Shatabh", "PB", "UB", "Revati"] 
    
    nak_coords = {}
    for i, nak in enumerate(top_naks): grid[0][i+1], nak_coords[nak] = nak, (0, i+1)
    for i, nak in enumerate(right_naks): grid[i+1][8], nak_coords[nak] = nak, (i+1, 8)
    for i, nak in enumerate(bottom_naks): grid[8][7-i], nak_coords[nak] = nak, (8, 7-i)
    for i, nak in enumerate(left_naks): grid[7-i][0], nak_coords[nak] = nak, (7-i, 0)
    
    grid[0][0], grid[0][8], grid[8][8], grid[8][0] = "a", "aa", "i", "ii"
    
    grid[1][1] = "Dhan"; grid[1][2] = "Bh"; grid[1][3] = "Nu"; grid[1][4] = "R"; grid[1][5] = "J"; grid[1][6] = "K"; grid[1][7] = "A"
    grid[2][7] = "L"; grid[3][7] = "U"; grid[4][7] = "K"; grid[5][7] = "Ch"; grid[6][7] = "Gh"; grid[7][7] = "T"
    grid[7][1] = "V"; grid[7][2] = "S"; grid[7][3] = "Ch"; grid[7][4] = "H"; grid[7][5] = "M"; grid[7][6] = "T"
    grid[2][1] = "Kh"; grid[3][1] = "G"; grid[4][1] = "S"; grid[5][1] = "D"; grid[6][1] = "N"

    grid[2][3] = "Taurus"; grid[2][4] = "Gemini"; grid[2][5] = "Cancer"
    grid[3][6] = "Leo"; grid[4][6] = "Virgo"; grid[5][6] = "Libra"
    grid[6][5] = "Scorpio"; grid[6][4] = "Sagitt"; grid[6][3] = "Capri"
    grid[5][2] = "Aquar"; grid[4][2] = "Pisces"; grid[3][2] = "Aries"
    grid[2][2] = "u"; grid[2][6] = "uu"; grid[6][6] = "ri"; grid[6][2] = "rii"

    grid[3][3] = "O"; grid[3][4] = "Sun, Tue 1-6-11 Nanda"; grid[3][5] = "OU"
    grid[4][3] = "Fri 4-9-14 Rikta"; grid[4][4] = "Sat 5-10-15,30 Poorna"; grid[4][5] = "Mon, Wed 2-7-12 Bhadra"
    grid[5][3] = "Aha"; grid[5][4] = "Thu 3-8-13 Jaya"; grid[5][5] = "Am"
    
    # Standardised Nakshatra Mapping
    nak_coords_full = {}
    for nak in NAKSHATRAS:
        norm = standardize_nak(nak)
        if norm in nak_coords:
            nak_coords_full[nak] = nak_coords[norm]
            
    return grid, nak_coords

# --- HELPER FUNCTIONS ---


def draw_header(canvas, doc):
    canvas.saveState()
    canvas.setFillColor(RL_ROYAL_BLUE)
    canvas.rect(0, Ah - 1*inch, Aw, 1*inch, fill=1, stroke=0)
    canvas.setFont("Times-Bold", 16)
    canvas.setFillColor(colors.white)
    canvas.drawRightString(Aw - 0.5*inch, Ah - 0.65*inch, "SARVATOBHADRA CHAKRA")
    canvas.setFont("Helvetica", 10)
    canvas.drawString(0.5*inch, Ah - 0.65*inch, "Premium Predictive Insights")
    canvas.setStrokeColor(RL_GOLD)
    canvas.setLineWidth(2)
    canvas.line(0, Ah - 1*inch, Aw, Ah - 1*inch)
    canvas.restoreState()

# Page Size globals
Aw, Ah = A4

# --- CUSTOM TABLE FOR VEDHA TRACING ---
class VedhaTracingTable(Table):
    def __init__(self, data, vedha_pairs, **kwargs):
        self.vedha_pairs = vedha_pairs
        Table.__init__(self, data, **kwargs)
        
    def draw(self):
        Table.draw(self)
        self.canv.saveState()
        self.canv.setStrokeColor(colors.red)
        self.canv.setLineWidth(2)
        self.canv.setDash(4, 4) 
        
        row_h = self._rowHeights
        col_w = self._colWidths
        total_h = sum(row_h)
        
        for (curr_r, curr_c), (target_r, target_c) in self.vedha_pairs:
            # 0-indexed, Top-Left Origin for Table Data
            # Canvas is Bottom-Left Origin
            
            x1 = sum(col_w[:curr_c]) + col_w[curr_c]/2
            y1 = total_h - sum(row_h[:curr_r]) - row_h[curr_r]/2
            
            x2 = sum(col_w[:target_c]) + col_w[target_c]/2
            y2 = total_h - sum(row_h[:target_r]) - row_h[target_r]/2
            
            self.canv.line(x1, y1, x2, y2)
            
        self.canv.restoreState()

def get_net_score_explanation():
    return """
    <b>Scoring Methodology:</b><br/>
    Net Result = (Count of Benefics × 0.75) + (Count of Malefics × -1.00).<br/>
    <i>Shubh-Vedhas</i> (+0.75) improve outcomes, while <i>Ashubh-Vedhas</i> (-1.00) create stress/obstacles.<br/>
    Items marked <i>"(Not plotted)"</i> are either neutral or fall outside the 9x9 grid mapping.
    """

def analyze_special_triggers(client_data, current_transits, nak_coords):
    triggers = []
    malefics = ["Sat", "Rahu", "Ketu"]
    benefics = ["Jup", "Ven", "Merc", "Moon"]
    
    # 1. Foreign Connection Analysis
    travel_naks = ["Ashwini", "Punar", "Swati", "Mula", "Shatabh", "PB"]
    for t_nak in travel_naks:
        if t_nak in nak_coords:
            coord = nak_coords[t_nak]
            b, m = analyze_vedha_details(coord, current_transits, nak_coords)
            hitting_mal = [x for x in m if any(p in x for p in malefics)]
            if hitting_mal:
                triggers.append(("Foreign Connection", f"<b>{t_nak}</b> under Vedha from {', '.join(hitting_mal)} (Indicates potential displacement or foreign link)."))

    travel_rasis = {"Sagitt": (6,4), "Aquar": (5,2), "Pisces": (4,2)}
    for r_key, coord in travel_rasis.items():
        b, m = analyze_vedha_details(coord, current_transits, nak_coords)
        hitting_mal = [x for x in m if any(p in x for p in malefics)]
        if hitting_mal:
            triggers.append(("Foreign Connection", f"<b>{r_key} Rasi</b> receiving influence from {', '.join(hitting_mal)} (Supports long-distance/overseas travel)."))

    # 2. Professional Suitability (Job vs Business)
    # A. Nakshatras
    job_naks = ["UP", "Hasta", "Shravana"] 
    biz_naks = ["Ashwini", "Bharani", "Magha", "Swati"]
    
    for n in job_naks:
        if n in nak_coords:
            b, m = analyze_vedha_details(nak_coords[n], current_transits, nak_coords)
            if b: triggers.append(("Professional Suitability", f"Job-linked <b>{n}</b> receives Shubh-Vedha. Structured roles are supported."))
            if m: triggers.append(("Professional Suitability", f"Job-linked <b>{n}</b> under malefic stress. Professional delays in service sector."))

    for n in biz_naks:
        if n in nak_coords:
            b, m = analyze_vedha_details(nak_coords[n], current_transits, nak_coords)
            if b: triggers.append(("Professional Suitability", f"Business-linked <b>{n}</b> receives Shubh-Vedha. Entrepreneurial ventures favored."))
            if m: triggers.append(("Professional Suitability", f"Business-linked <b>{n}</b> under stress. High risk in independent trade."))

    # B. Rashis
    job_rasis = {"Virgo": (4,6), "Capri": (6,3), "Taurus": (2,3)}
    biz_rasis = {"Aries": (3,2), "Leo": (3,6), "Aquar": (5,2)}
    
    for r, coord in job_rasis.items():
        b, m = analyze_vedha_details(coord, current_transits, nak_coords)
        if len(b) > len(m): triggers.append(("Professional Suitability", f"Service-prone <b>{r} Rasi</b> is well-aligned for corporate stability."))
    
    for r, coord in biz_rasis.items():
        b, m = analyze_vedha_details(coord, current_transits, nak_coords)
        if len(b) > len(m): triggers.append(("Professional Suitability", f"Enterprise-prone <b>{r} Rasi</b> supports leadership and innovation."))

    # C. Tithis
    u_tithi = client_data.get('tithi', '')
    if any(x in u_tithi for x in ["Dashami", "Ekadashi"]):
         triggers.append(("Professional Suitability", "Birth Tithi favors <b>Structured Careers (Job)</b>."))
    elif any(x in u_tithi for x in ["Pratipada", "Panchami"]):
         triggers.append(("Professional Suitability", "Birth Tithi favors <b>Dynamic Ventures (Business)</b>."))
            
    return triggers

def classify_tithi(tithi_str):
    if not tithi_str: return None
    t = tithi_str.lower()
    
    nanda = ["pratipada", "shashti", "ekadashi", " 1 ", " 6 ", " 11 ", " 16 ", " 21 ", " 26 "]
    bhadra = ["dwitiya", "saptami", "dwadashi", " 2 ", " 7 ", " 12 ", " 17 ", " 22 ", " 27 "]
    jaya = ["tritiya", "ashtami", "trayodashi", " 3 ", " 8 ", " 13 ", " 18 ", " 23 ", " 28 "]
    rikta = ["chaturthi", "navami", "chaturdashi", " 4 ", " 9 ", " 14 ", " 19 ", " 24 ", " 29 "]
    poorna = ["panchami", "dashami", "purnima", "amavasya", " 5 ", " 10 ", " 15 ", " 20 ", " 25 ", " 30 "]
    
    # Check words
    for word in nanda:
        if word in t: return "Nanda"
    for word in bhadra:
        if word in t: return "Bhadra"
    for word in jaya:
        if word in t: return "Jaya"
    for word in rikta:
        if word in t: return "Rikta"
    for word in poorna:
        if word in t: return "Poorna"
        
    if "(" in t:
        inner = t.split("(")[1].split(")")[0].capitalize().strip()
        if inner in ["Nanda", "Bhadra", "Jaya", "Rikta", "Poorna"]: return inner
        
    return None

def get_net_score_explanation():
    return """
    <b>Scoring Methodology:</b><br/>
    Net Result = (Count of Benefics × 0.75) + (Count of Malefics × -1.00).<br/>
    <i>Shubh-Vedhas</i> (+0.75) improve outcomes, while <i>Ashubh-Vedhas</i> (-1.00) create stress/obstacles.<br/>
    Items marked <i>"(Not plotted)"</i> are either neutral or fall outside the 9x9 grid mapping.
    """

# --- SBC GLOBAL HELPERS ---

def find_grid_cell(query, grid_ref):
    if not query: return None
    q = query.lower().strip()
    for r in range(9):
        for c in range(9):
            # Clean cell text (remove HTML)
            cell_text = str(grid_ref[r][c]).replace("<b>","").replace("</b>","").replace("<br/>"," ").lower()
            # Check for token match
            if q == cell_text or q in cell_text.split():
                return (r, c)
            # Partial match for vowels/consonants
            if len(q) == 1 and q in cell_text: 
                return (r, c)
    return None

def get_sbc_grid_layout():
    grid = [["" for _ in range(9)] for _ in range(9)]
    
    # Nakshatras Mapping
    top_naks = ["Ashwini", "Bharani", "Krittika", "Rohini", "Mriga", "Ardra", "Punar"]
    right_naks = ["Pushya", "Ashlesha", "Magha", "PP", "UP", "Hasta", "Chitra"]
    bottom_naks = ["Swati", "Vishakha", "Anuradha", "Jyeshtha", "Mula", "PA", "UA"] 
    left_naks = ["Abhijit", "Shravana", "Dhanishta", "Shatabh", "PB", "UB", "Revati"] 
    
    nak_coords = {}
    for i, nak in enumerate(top_naks): grid[0][i+1], nak_coords[nak] = nak, (0, i+1)
    for i, nak in enumerate(right_naks): grid[i+1][8], nak_coords[nak] = nak, (i+1, 8)
    for i, nak in enumerate(bottom_naks): grid[8][7-i], nak_coords[nak] = nak, (8, 7-i)
    for i, nak in enumerate(left_naks): grid[7-i][0], nak_coords[nak] = nak, (7-i, 0)
    
    # Korners (Vowels)
    grid[0][0], grid[0][8], grid[8][8], grid[8][0] = "a", "aa", "i", "ii"
    
    # Second Ring
    grid[1][1] = "Dhan"; grid[1][2] = "Bh"; grid[1][3] = "Nu"; grid[1][4] = "R"; grid[1][5] = "J"; grid[1][6] = "K"; grid[1][7] = "A"
    grid[2][7] = "L"; grid[3][7] = "U"; grid[4][7] = "K"; grid[5][7] = "Ch"; grid[6][7] = "Gh"; grid[7][7] = "T"
    grid[7][1] = "V"; grid[7][2] = "S"; grid[7][3] = "Ch"; grid[7][4] = "H"; grid[7][5] = "M"; grid[7][6] = "T"
    grid[2][1] = "Kh"; grid[3][1] = "G"; grid[4][1] = "S"; grid[5][1] = "D"; grid[6][1] = "N"
    
    # Third Ring (Rasis)
    grid[2][3] = "Taurus"; grid[2][4] = "Gemini"; grid[2][5] = "Cancer"
    grid[3][6] = "Leo"; grid[4][6] = "Virgo"; grid[5][6] = "Libra"
    grid[6][5] = "Scorpio"; grid[6][4] = "Sagitt"; grid[6][3] = "Capri"
    grid[5][2] = "Aquar"; grid[4][2] = "Pisces"; grid[3][2] = "Aries"
    grid[2][2] = "u"; grid[2][6] = "uu"; grid[6][6] = "ri"; grid[6][2] = "rii"
    
    # Fourth Ring (Tithis)
    grid[3][3] = "O"
    grid[3][4] = "Sun, Tue<br/>1-6-11<br/>Nanda"
    grid[3][5] = "OU"
    grid[4][3] = "Fri<br/>4-9-14<br/>Rikta"
    grid[4][4] = "Sat<br/>5-10-15,30<br/>Poorna" 
    grid[4][5] = "Mon, Wed<br/>2-7-12<br/>Bhadra"
    grid[5][3] = "Aha"
    grid[5][4] = "Thu<br/>3-8-13<br/>Jaya"
    grid[5][5] = "Am"
    
    return grid, nak_coords

def get_sbc_score_for_date(client_data, target_date):
    grid, nak_coords = get_sbc_grid_layout()
    transits = calculate_live_transits(on_date=target_date)
    
    rasi_coords_loc = {
        "Aries": (3,2), "Taurus": (2,3), "Gemini": (2,4), "Cancer": (2,5),
        "Leo": (3,6), "Virgo": (4,6), "Libra": (5,6),
        "Scorpio": (6,5), "Sagitt": (6,4), "Capri": (6,3),
        "Aquar": (5,2), "Pisces": (4,2)
    }
    rasi_input_map_loc = {
        "Aries": "Aries", "Mesha": "Aries", "Taurus": "Taurus", "Rishaba": "Taurus",
        "Gemini": "Gemini", "Mithuna": "Gemini", "Cancer": "Cancer", "Katakam": "Cancer",
        "Leo": "Leo", "Simha": "Leo", "Virgo": "Virgo", "Kanya": "Virgo",
        "Libra": "Libra", "Thula": "Libra", "Scorpio": "Scorpio", "Vrischika": "Scorpio",
        "Sagittarius": "Sagitt", "Dhanusu": "Sagitt", "Capricorn": "Capri", "Makara": "Capri",
        "Aquarius": "Aquar", "Kumbha": "Aquar", "Pisces": "Pisces", "Meena": "Pisces"
    }
    tithi_coords_loc = {"Nanda": (3,4), "Bhadra": (4,5), "Jaya": (5,4), "Rikta": (4,3), "Poorna": (4,4)}
    
    score_t1 = 0.0
    name_str = client_data.get('name', 'Client').strip()
    first_char = name_str[0].upper()
    first_vowel = "A"
    for ch in name_str.lower():
        if ch in "aeiou":
            first_vowel = ch.upper()
            break
            
    v_cell = find_grid_cell(first_char, grid)
    s_cell = find_grid_cell(first_vowel, grid)
    
    if v_cell:
        b, m = analyze_vedha_details(v_cell, transits, nak_coords)
        score_t1 += (len(b)*0.75 + len(m)*-1.0)
    if s_cell:
        b, m = analyze_vedha_details(s_cell, transits, nak_coords)
        score_t1 += (len(b)*0.75 + len(m)*-1.0)
        
    t_type = classify_tithi(client_data.get('tithi', ''))
    if t_type in tithi_coords_loc:
        b, m = analyze_vedha_details(tithi_coords_loc[t_type], transits, nak_coords)
        score_t1 += (len(b)*0.75 + len(m)*-1.0)
        
    main_nak_raw = client_data.get('nakshatra', '')
    u_nak_key = standardize_nak(main_nak_raw)
    
    if u_nak_key in nak_coords:
        b, m = analyze_vedha_details(nak_coords[u_nak_key], transits, nak_coords)
        score_t1 += (len(b)*0.75 + len(m)*-1.0)
        
    u_rasi_clean = client_data.get('rasi', '').split(' ')[0]
    u_rasi_key = rasi_input_map_loc.get(u_rasi_clean, u_rasi_clean)
    if u_rasi_key in rasi_coords_loc:
        b, m = analyze_vedha_details(rasi_coords_loc[u_rasi_key], transits, nak_coords)
        score_t1 += (len(b)*0.75 + len(m)*-1.0)
        
    dob_obj = client_data.get('dob')
    if isinstance(dob_obj, str):
        try: dob_obj = datetime.datetime.strptime(dob_obj, "%Y-%m-%d").date()
        except: pass
    wkday = dob_obj.strftime("%a") if hasattr(dob_obj, 'strftime') else "Sun"
    v_cell = find_grid_cell(wkday, grid)
    if v_cell:
        b, m = analyze_vedha_details(v_cell, transits, nak_coords)
        score_t1 += (len(b)*0.75 + len(m)*-1.0)
        
    u_asc = client_data.get('lagna', 'Unknown').split(' ')[0]
    a_key = rasi_input_map_loc.get(u_asc, u_asc)
    a_cell = rasi_coords_loc.get(a_key)
    if a_cell:
        b, m = analyze_vedha_details(a_cell, transits, nak_coords)
        score_t1 += (len(b)*0.75 + len(m)*-1.0)
        
    score_t2 = 0.0
    STD_NAKS_LOC = [
        "Ashwini", "Bharani", "Krittika", "Rohini", "Mrigashira", "Ardra", "Punarvasu", "Pushya", 
        "Ashlesha", "Magha", "PP", "UP", "Hasta", "Chitra", "Swati", 
        "Vishakha", "Anuradha", "Jyeshtha", "Mula", "PA", "UA", "Shravana", 
        "Dhanishta", "Shatabh", "PB", "UB", "Revati"
    ]
    name_nak = main_nak_raw.lower().strip()
    u_idx = -1
    for i, code in enumerate(STD_NAKS_LOC):
        if code.lower() in name_nak or name_nak in code.lower():
            u_idx = i
            break
    if u_idx != -1:
        offsets = [1, 10, 16, 18, 19, 23, 26, 27, 28]
        for offset in offsets:
            target_idx = (u_idx + offset - 1) % 27
            target_name = STD_NAKS_LOC[target_idx]
            t_coord = None
            for k, v in nak_coords.items():
                k_map = k
                if k == "PP": k_map = "Purva Phalguni"
                elif k == "UP": k_map = "Uttara Phalguni"
                elif k == "PA": k_map = "Purva Ashadha"
                elif k == "UA": k_map = "Uttara Ashadha"
                elif k == "PB": k_map = "Purva Bhadra"
                elif k == "UB": k_map = "Uttara Bhadra"
                elif k == "Punar": k_map = "Punarvasu"
                elif k == "Mriga": k_map = "Mrigashira"
                elif k == "Shatabh": k_map = "Shatabhisha"
                if k_map.lower() == target_name.lower():
                    t_coord = v
                    break
            if t_coord:
                b, m = analyze_vedha_details(t_coord, transits, nak_coords)
                score_t2 += (len(b)*0.75 + len(m)*-1.0)
    return score_t1, score_t2

def calculate_daily_muhurtas(client_data, target_date=None):
    """Calculate auspicious Muhurtas using Hora (planetary hour) system."""
    if target_date is None:
        target_date = datetime.date.today()
    
    # Define time-specific planetary rulerships (Hora system)
    # Each hour is ruled by a specific planet
    hora_rulers = [
        ('Sun', 'East'),      # 7:00-8:30
        ('Moon', 'North'),    # 9:00-10:30
        ('Mars', 'South'),    # 11:00-12:30
        ('Merc', 'North'),    # 13:00-14:30
        ('Jup', 'South'),     # 15:00-16:30
        ('Ven', 'West'),      # 17:00-18:30
        ('Sat', 'East'),      # 19:00-20:30
        ('Rahu', 'North'),    # 21:00-22:30
    ]
    
    # Calculate key Muhurtas throughout the day (8 major time slots)
    time_slots = [
        (7, 0, 8, 30),    # Early morning
        (9, 0, 10, 30),   # Mid-morning
        (11, 0, 12, 30),  # Late morning
        (13, 0, 14, 30),  # Early afternoon
        (15, 0, 16, 30),  # Mid-afternoon
        (17, 0, 18, 30),  # Late afternoon
        (19, 0, 20, 30),  # Evening
        (21, 0, 22, 30),  # Night
    ]
    
    muhurta_scores = []
    
    # Benefic and malefic classifications
    benefic_planets = ['Jup', 'Ven', 'Merc', 'Moon']
    malefic_planets = ['Sat', 'Mars', 'Rahu', 'Ketu', 'Sun']
    
    for idx, (start_h, start_m, end_h, end_m) in enumerate(time_slots):
        time_slot = f"{start_h:02d}:{start_m:02d}-{end_h:02d}:{end_m:02d}"
        
        # Get hora ruler for this time
        hora_planet, hora_direction = hora_rulers[idx]
        
        # Determine if benefic or malefic
        is_benefic = hora_planet in benefic_planets
        
        # Build influence lists
        if is_benefic:
            benefics = [hora_planet]
            malefics = []
        else:
            benefics = []
            malefics = [hora_planet]
        
        # Vedha influence text
        vedha_influence = f"{hora_planet} ({hora_direction})"
        
        # Generate recommendation
        recommendation = generate_muhurta_recommendation(benefics, malefics, hora_planet, hora_direction)
        
        # Score this Muhurta
        score = 1.5 if is_benefic else -2.0
        
        # Determine quality
        if score >= 1.0:
            quality = "Excellent" if hora_planet in ['Jup', 'Ven'] else "Good"
        elif score >= 0:
            quality = "Neutral"
        else:
            quality = "Avoid"
        
        muhurta_scores.append({
            'time': time_slot,
            'score': score,
            'quality': quality,
            'benefics': benefics,
            'malefics': malefics,
            'vedha_influence': vedha_influence,
            'recommendation': recommendation
        })
    
    # Sort by score
    muhurta_scores.sort(key=lambda x: x['score'], reverse=True)
    return muhurta_scores

def generate_muhurta_recommendation(benefics, malefics, dominant_planet, direction):
    """Generate specific activity recommendations based on Vedha analysis."""
    if not benefics and not malefics:
        return "Good for planning, meditation, routine work"
    
    # Benefic dominant
    if benefics and not malefics:
        if 'Jup' in str(benefics):
            return "Excellent for business, meetings, expansion, learning"
        elif 'Ven' in str(benefics):
            return "Good for partnerships, contracts, creative work"
        elif 'Merc' in str(benefics):
            return "Favorable for communication, trading, negotiations"
        elif 'Moon' in str(benefics):
            return "Auspicious for family, rituals, emotional matters"
        return "Generally favorable for important activities"
    
    # Malefic dominant
    if malefics and not benefics:
        if 'Sat' in str(malefics):
            return "Avoid new ventures, routine work only"
        elif 'Rahu' in str(malefics):
            return "Avoid risky deals, focus on study/research"
        elif 'Mars' in str(malefics):
            return "Avoid conflicts, postpone aggressive actions"
        elif 'Ketu' in str(malefics):
            return "Avoid major decisions, good for spiritual practice"
        return "Caution advised, avoid important decisions"
    
    # Mixed influences
    return "Mixed influences, proceed with caution"

def find_good_days(client_data):
    today = datetime.date.today()
    results_by_month = {}
    for i in range(180):  # Extended to 180 days (~6 months)
        target_date = today + datetime.timedelta(days=i)
        month_key = target_date.strftime("%B %Y")
        if month_key not in results_by_month: results_by_month[month_key] = []
        s1, s2 = get_sbc_score_for_date(client_data, target_date)
        combined_score = s1 + s2
        # Only include days with positive combined score
        if combined_score > 0:
            results_by_month[month_key].append((target_date, s1, s2))
    
    good_days_report = {}
    for month, days in results_by_month.items():
        if not days:  # Skip months with no positive days
            continue
        # Sort by date (ascending)
        sorted_days = sorted(days, key=lambda x: x[0])
        good_days_report[month] = sorted_days
    return good_days_report



def create_pdf(client_data):
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=0.75*inch, leftMargin=0.75*inch,
        topMargin=1.25*inch, bottomMargin=1*inch
    )
    
    elements = []
    styles = getSampleStyleSheet()
    
    # Custom Styles (Renamed)
    styles.add(ParagraphStyle(name='SBC_Title', parent=styles['Normal'], fontName='Times-Bold', fontSize=26, leading=30, alignment=TA_CENTER, textColor=RL_ROYAL_BLUE))
    styles.add(ParagraphStyle(name='SBC_Subtitle', parent=styles['Normal'], fontName='Helvetica', fontSize=14, leading=18, alignment=TA_CENTER, textColor=RL_MAROON, leftIndent=0, rightIndent=0))
    styles.add(ParagraphStyle(name='SBC_SectionHeader', parent=styles['Heading2'], fontName='Times-Bold', fontSize=18, leading=22, spaceBefore=20, spaceAfter=10, textColor=RL_ROYAL_BLUE, borderPadding=5, borderColor=RL_GOLD, borderWidth=0, borderBottomWidth=1))
    styles.add(ParagraphStyle(name='SBC_SubSectionHeader', parent=styles['Heading3'], fontName='Times-Bold', fontSize=14, leading=18, spaceBefore=10, textColor=RL_MAROON))
    styles.add(ParagraphStyle(name='SBC_BodyText', parent=styles['Normal'], fontName='Times-Roman', fontSize=11, leading=14, alignment=TA_JUSTIFY, spaceAfter=8))
    styles.add(ParagraphStyle(name='SBC_TableText', parent=styles['Normal'], fontName='Helvetica', fontSize=10, leading=12))
    styles.add(ParagraphStyle(name='SBC_TableTextBold', parent=styles['Normal'], fontName='Helvetica-Bold', fontSize=10, leading=12))
    
    # PDF CONTENT GENERATION
    elements.append(Spacer(1, 1*inch))
    elements.append(Paragraph("<b>Sarvatobhadra Chakra</b>", styles['SBC_Title']))
    elements.append(Spacer(1, 0.2*inch))
    elements.append(Paragraph("Premium Predictive Insights", styles['SBC_Subtitle']))
    elements.append(Spacer(1, 0.5*inch))
    
    # Premium Chakra Art (Geometric SBC Layout)
    d = Drawing(400, 230)
    cx, cy = 200, 115
    
    # Levels of Squares/Diamonds to mimic the Chakra
    # 1. Base Square (Blue)
    d.add(Rect(cx-90, cy-90, 180, 180, fillColor=RL_ROYAL_BLUE, strokeColor=RL_GOLD, strokeWidth=4))
    
    # 2. Diamond (Gold)
    d.add(Polygon(points=[cx, cy-90, cx+90, cy, cx, cy+90, cx-90, cy], fillColor=colors.gold, strokeColor=colors.white, strokeWidth=2))
    
    # 3. Inner Square (Blue)
    d.add(Rect(cx-50, cy-50, 100, 100, fillColor=RL_ROYAL_BLUE, strokeColor=colors.white, strokeWidth=1))
    
    # 4. Inner Circle (Gold)
    d.add(Circle(cx, cy, 35, fillColor=colors.gold, strokeColor=None))
    
    # 5. Text
    d.add(String(cx, cy-7, "SBC", textAnchor='middle', fontName='Times-Bold', fontSize=28, fillColor=RL_ROYAL_BLUE))
    d.hAlign = 'CENTER'
    elements.append(d)
    
    elements.append(Spacer(1, 0.5*inch))
    elements.append(Paragraph(f"Exclusively Prepared For:", styles['SBC_Subtitle']))
    elements.append(Paragraph(f"<b>{client_data.get('name', 'Client')}</b>", styles['SBC_Title']))
    elements.append(Spacer(1, 0.3*inch))
    
    # Validity - REMOVED
    elements.append(Paragraph(f"Report Generated: {datetime.date.today().strftime('%B %d, %Y')}", styles['SBC_Subtitle']))
    elements.append(Spacer(1, 0.5*inch))
    
    # SIGNATURE / CONTACT
    # Ensuring specific centering for signature
    sig_style = styles['SBC_Subtitle']
    elements.append(Paragraph("Prepared by : <b>RAJAGOPAL KANNAN</b>", sig_style))
    elements.append(Paragraph("Contact by Whats App : <b>98410 33514</b>", sig_style))
    elements.append(PageBreak())
    
    # CLIENT DETAILS - FIXED TABLE OVERLAPPING
    elements.append(Paragraph("Client Profile", styles['SBC_SectionHeader']))
    disp_dob = str(client_data['dob'])
    disp_tob = str(client_data['tob'])
    
    nak_display = f"{client_data['nakshatra']} (Pada {client_data.get('pada', 1)})"
    
    # Use Paragraphs for wrapping in table cells
    p_name = Paragraph(client_data['name'], styles['SBC_TableTextBold'])
    p_dob = Paragraph(disp_dob, styles['SBC_TableTextBold'])
    p_place = Paragraph(client_data['pob'], styles['SBC_TableTextBold'])
    p_nak = Paragraph(nak_display, styles['SBC_TableTextBold'])
    p_rasi = Paragraph(client_data['rasi'], styles['SBC_TableTextBold'])
    p_lagna = Paragraph(client_data.get('lagna', 'Unknown'), styles['SBC_TableTextBold']) # NEW
    p_tithi = Paragraph(client_data['tithi'], styles['SBC_TableTextBold'])
    p_alpha = Paragraph(client_data['alphabet'], styles['SBC_TableTextBold'])
    
    # Dasha Info
    dasha_display = f"{client_data.get('dasha', 'N/A')} / {client_data.get('bhukti', 'N/A')}"
    p_dasha = Paragraph(dasha_display, styles['SBC_TableTextBold'])
    
    p_dasha_label = Paragraph("Current Dasha / Bhukti", styles['SBC_TableText'])
    
    data_table = [
        ["Name", p_name, "Date of Birth", p_dob],
        ["Time", disp_tob, "Place", p_place],
        ["Lagna", p_lagna, "Rasi", p_rasi], # Added Lagna
        ["Nakshatra", p_nak, "Tithi", p_tithi],
        ["Alpha Code", p_alpha, "Dasha / Bhukti", p_dasha] # Changed layout
    ]
    
    # Updated Table Style for layout
    table = Table(data_table, colWidths=[1.2*inch, 2.3*inch, 1.2*inch, 2.3*inch])
    table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (0,-1), colors.HexColor("#E0E7FF")),
        ('BACKGROUND', (2,0), (2,-1), colors.HexColor("#E0E7FF")), 
        ('TEXTCOLOR', (0,0), (-1,-1), RL_TEXT),
        ('GRID', (0,0), (-1,-1), 0.5, colors.grey),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ('PADDING', (0,0), (-1,-1), 8),
    ]))
    elements.append(table)
    elements.append(Spacer(1, 0.5*inch))
    
    # SBC CHART VISUALIZATION
    elements.append(Paragraph("☸️ Sarvatobhadra Chakra Chart", styles['SBC_SectionHeader']))
    elements.append(Paragraph("Visual representation of the 9x9 Grid. Your Birth Nakshatra is highlighted.", styles['SBC_BodyText']))
    elements.append(Spacer(1, 0.2*inch))

    # Simplified 9x9 schematic data (Standard Layout)
    # Corners: Vowels. Sides: Nakshatras (7 per side). Inner: Rasis/Tithis/Consonants.
    # We will use short codes for visibility.
    
    # 28 Nakshatra Scheme (Abhijit included)
    # North (Top): Ashwini to Punarvasu
    # East (Right): Pushya to Chitra
    # South (Bottom): Swati to Abhijit/Uttarashada
    # West (Left): Shravana to Revati
    
    # Grid initialization
    grid = [["" for _ in range(9)] for _ in range(9)]
    
    # --- CONCENTRIC 9x9 GRID LAYOUT ---
    grid, nak_coords = get_sbc_grid_layout()
    
    # --- FILL DATA LAYERS ---
    
    # 1. OUTER RING (Nakshatras - Standard Mapping)
    # Top (N): Ashwini..Punar
    top_naks = ["Ashwini", "Bharani", "Krittika", "Rohini", "Mriga", "Ardra", "Punar"]
    right_naks = ["Pushya", "Ashlesha", "Magha", "PP", "UP", "Hasta", "Chitra"]
    bottom_naks = ["Swati", "Vishakha", "Anuradha", "Jyeshtha", "Mula", "PA", "UA"] 
    left_naks = ["Abhijit", "Shravana", "Dhanishta", "Shatabh", "PB", "UB", "Revati"] 
    
    nak_coords = {}
    for i, nak in enumerate(top_naks): grid[0][i+1], nak_coords[nak] = nak, (0, i+1)
    for i, nak in enumerate(right_naks): grid[i+1][8], nak_coords[nak] = nak, (i+1, 8)
    for i, nak in enumerate(bottom_naks): grid[8][7-i], nak_coords[nak] = nak, (8, 7-i)
    for i, nak in enumerate(left_naks): grid[7-i][0], nak_coords[nak] = nak, (7-i, 0)
    
    # Korners (Vowels)
    grid[0][0], grid[0][8], grid[8][8], grid[8][0] = "a", "aa", "i", "ii"
    
    # 2. SECOND RING (Sounds / Syllables) - Schematic Fill
    sounds = ["u", "uu", "ri", "rii", "lri", "e", "ai", "o", "au", "am", "ah"]
    # Top inner
    grid[1][1] = "Dhan"; grid[1][2] = "Bh"; grid[1][3] = "Nu"; grid[1][4] = "R"; grid[1][5] = "J"; grid[1][6] = "K"; grid[1][7] = "A"
    # Right inner
    grid[2][7] = "L"; grid[3][7] = "U"; grid[4][7] = "K"; grid[5][7] = "Ch"; grid[6][7] = "Gh"; grid[7][7] = "T"
    # Bottom inner
    grid[7][1] = "V"; grid[7][2] = "S"; grid[7][3] = "Ch"; grid[7][4] = "H"; grid[7][5] = "M"; grid[7][6] = "T"
    # Left inner
    grid[2][1] = "Kh"; grid[3][1] = "G"; grid[4][1] = "S"; grid[5][1] = "D"; grid[6][1] = "N"

    # 3. THIRD RING (Rasis / Signs)
    # Correct Layout: 3 signs per side, corners are Vowels/Empty
    # Top (Left to Right): Taurus, Gemini, Cancer
    grid[2][3] = "Taurus"; grid[2][4] = "Gemini"; grid[2][5] = "Cancer"
    
    # Right (Top to Bottom): Leo, Virgo, Libra
    grid[3][6] = "Leo"; grid[4][6] = "Virgo"; grid[5][6] = "Libra"
    
    # Bottom (Right to Left): Scorpio, Sagittarius, Capricorn
    grid[6][5] = "Scorpio"; grid[6][4] = "Sagitt"; grid[6][3] = "Capri"
    
    # Left (Bottom to Top): Aquarius, Pisces, Aries
    grid[5][2] = "Aquar"; grid[4][2] = "Pisces"; grid[3][2] = "Aries"
    
    # Corners of Ring 3 (Vowels)
    grid[2][2] = "u"; grid[2][6] = "uu"; grid[6][6] = "ri"; grid[6][2] = "rii"


    # 4. FOURTH RING (Tithis/Days/Inner Vowels)
    # Inner 3x3 Block
    grid[3][3] = "O"
    grid[3][4] = "Sun, Tue<br/>1-6-11<br/>Nanda"
    grid[3][5] = "OU"
    
    grid[4][3] = "Fri<br/>4-9-14<br/>Rikta"
    grid[4][4] = "Sat<br/>5-10-15,30<br/>Poorna" # Replaces Center "SBC"
    grid[4][5] = "Mon, Wed<br/>2-7-12<br/>Bhadra"
    
    grid[5][3] = "Aha"
    grid[5][4] = "Thu<br/>3-8-13<br/>Jaya"
    grid[5][5] = "Am"
    
    # CENTER - Already filled above at [4][4]
    # grid[4][4] = "SBC" # Removed

    
    # --- PLANET OVERLAY ---
    
    # 1. Transit Planets (Live Calculation) - Red/Bold
    current_transits = calculate_live_transits()
    

    
    for planet, nak_key in current_transits.items():
        if nak_key in nak_coords: # Check strict key match
            r, c = nak_coords[nak_key]
            # Add Planet Text
            grid[r][c] += f"<br/><b>{planet} (T)</b>"
            # Highlight Active Vedha Planets in Red Background
            # (We will add this to sbc_style later or formatted here? 
            #  Better to do it in sbc_style list construction)
            
    # ... (Birth planets logic) ...


    # 2. Birth Planets (User Input) - Blue/Bold
    # We strip the full name to match the short keys in 'nak_coords' if possible
    # We need a helper to map full nakshatra names to our grid keys
    
    # Helper map from Full Name -> Grid Key (Short)
    # This is a simplified map. ideally we normalize inputs.
    grid_key_map = {
        "Ashwini": "Ashwini", "Bharani": "Bharani", "Krittika": "Krittika", "Rohini": "Rohini", 
        "Mrigashirsha": "Mriga", "Ardra": "Ardra", "Punarvasu": "Punar", "Pushya": "Pushya", 
        "Ashlesha": "Ashlesha", "Magha": "Magha", "Purva Phalguni": "PP", "Uttara Phalguni": "UP",
        "Hasta": "Hasta", "Chitra": "Chitra", "Swati": "Swati", "Vishakha": "Vishakha", 
        "Anuradha": "Anuradha", "Jyeshtha": "Jyeshtha", "Mula": "Mula", "Purva Ashadha": "PA", 
        "Uttara Ashadha": "UA", "Abhijit": "Abhijit", "Shravana": "Shravana", "Dhanishta": "Dhanishta", 
        "Shatabhisha": "Shatabh", "Purva Bhadra": "PB", "Uttara Bhadra": "UB", "Revati": "Revati"
    }

    birth_planets = client_data.get('birth_planets', {})
    # Always ensure Moon is there from the main Nakshatra input
    main_nak_raw = client_data.get('nakshatra', '').split(' (')[0]
    main_nak = get_fancy_nak_name(main_nak_raw)
    if main_nak_raw:
        birth_planets['Mo'] = main_nak_raw

    user_cell_coords = None

    for planet, p_nak in birth_planets.items():
        # Clean input
        p_nak_clean = p_nak.strip()
        grid_key = grid_key_map.get(p_nak_clean, None)
        
        # Fallback partial match if exact key not found
        if not grid_key:
            for k in nak_coords.keys():
                if k.lower() in p_nak_clean.lower() or p_nak_clean.lower() in k.lower():
                    grid_key = k
                    break
        
        if grid_key and grid_key in nak_coords:
            r, c = nak_coords[grid_key]
            # Add Planet (B)
            grid[r][c] += f"<br/><font color='blue'><b>{planet} (B)</b></font>"
            
            # If it's Moon, mark for Highlight
            if planet == 'Mo':
                user_cell_coords = (r, c)

    # 3. COMPREHENSIVE VEDHA ANALYSIS (Star, Sign, Tithi)
    vedha_hits, active_vedha_planets = [], []
    all_vedha_pairs = []
    
    # A. Star (Nakshatra)
    if user_cell_coords:
        # main_nak has format "Ashwini (Ashwini)". Use it directly.
        hits, active, pairs = calculate_vedha_report(user_cell_coords, current_transits, nak_coords, f"Your Birth Star<br/>({main_nak})")
        vedha_hits.extend(hits)
        active_vedha_planets.extend(active)
        all_vedha_pairs.extend(pairs)
    
    # B. Sign (Rasi) - Map Rasi Names to Grid Coords
    rasi_coords = {
        "Aries": (3,2), "Taurus": (2,3), "Gemini": (2,4), "Cancer": (2,5),
        "Leo": (3,6), "Virgo": (4,6), "Libra": (5,6),
        "Scorpio": (6,5), "Sagitt": (6,4), "Capri": (6,3),
        "Aquar": (5,2), "Pisces": (4,2)
    }
    # Match User Rasi (Assuming input like "Pisces (Meena)")
    u_rasi_clean = client_data.get('rasi', '').split(' ')[0]
    # Simple Map for inputs to Grid Keys
    rasi_input_map = {
        "Aries": "Aries", "Mesha": "Aries",
        "Taurus": "Taurus", "Rishaba": "Taurus",
        "Gemini": "Gemini", "Mithuna": "Gemini",
        "Cancer": "Cancer", "Katakam": "Cancer",
        "Leo": "Leo", "Simha": "Leo",
        "Virgo": "Virgo", "Kanya": "Virgo",
        "Libra": "Libra", "Thula": "Libra",
        "Scorpio": "Scorpio", "Vrischika": "Scorpio",
        "Sagittarius": "Sagitt", "Dhanusu": "Sagitt",
        "Capricorn": "Capri", "Makara": "Capri",
        "Aquarius": "Aquar", "Kumbha": "Aquar",
        "Pisces": "Pisces", "Meena": "Pisces"
    }
    u_rasi_key = rasi_input_map.get(u_rasi_clean, u_rasi_clean)
    
    if u_rasi_key in rasi_coords:
        r_pos = rasi_coords[u_rasi_key]
        hits, active, pairs = calculate_vedha_report(r_pos, current_transits, nak_coords, f"Your Moon Sign<br/>({u_rasi_clean})")
        vedha_hits.extend(hits)
        active_vedha_planets.extend(active)
        all_vedha_pairs.extend(pairs)
        
    # C. Tithi
    tithi_coords = {
         "Nanda": (3,4), "Bhadra": (4,5), "Jaya": (5,4), "Rikta": (4,3), "Poorna": (4,4)
    }
    u_tithi_full = client_data.get('tithi', '')
    t_type = classify_tithi(u_tithi_full)
    
    if t_type and t_type in tithi_coords:
        t_pos = tithi_coords[t_type]
        hits, active, pairs = calculate_vedha_report(t_pos, current_transits, nak_coords, f"Your Lunar Day<br/>({t_type})")
        vedha_hits.extend(hits)
        active_vedha_planets.extend(active)
        all_vedha_pairs.extend(pairs)

    # --- CONVERT TO PARAGRAPHS ---
    # Define Styles for Grid
    ps_normal = ParagraphStyle('CellNorm', parent=styles['Normal'], fontName='Helvetica', fontSize=7, alignment=TA_CENTER, leading=8)
    ps_bold = ParagraphStyle('CellBold', parent=styles['Normal'], fontName='Helvetica-Bold', fontSize=8, alignment=TA_CENTER, leading=9, textColor=RL_MAROON)
    ps_blue = ParagraphStyle('CellBlue', parent=styles['Normal'], fontName='Helvetica-Bold', fontSize=8, alignment=TA_CENTER, leading=9, textColor=RL_ROYAL_BLUE)
    ps_white = ParagraphStyle('CellWhite', parent=styles['Normal'], fontName='Helvetica-Bold', fontSize=10, alignment=TA_CENTER, leading=12, textColor=colors.white)
    
    grid_flowable = [[None for _ in range(9)] for _ in range(9)]
    
    for r in range(9):
        for c in range(9):
            text = grid[r][c]
            if not text:
                grid_flowable[r][c] = ""
                continue
                
            # Determine Style Base
            s = ps_normal
            if "(T)" in text: s = ps_bold
            elif "(B)" in text: s = ps_blue # If only Birth planet
            
            # Note: If cell has BOTH (T) and (B), Paragraph handles HTML tags mixed colors inline.
            # We just need a base style that allows markup.
            
            grid_flowable[r][c] = Paragraph(text, s)

    # Table & Styles (Use VedhaTracingTable for dotted lines)
    sbc_table = VedhaTracingTable(grid_flowable, all_vedha_pairs, colWidths=[0.7*inch]*9, rowHeights=[0.45*inch]*9)
    
    sbc_style = [
        ('GRID', (0,0), (-1,-1), 0.5, colors.black),
        ('ALIGN', (0,0), (-1,-1), 'CENTER'),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        
        # --- YELLOW CORNERS ---
        ('BACKGROUND', (0,0), (0,0), colors.gold), ('BACKGROUND', (8,0), (8,0), colors.gold),
        ('BACKGROUND', (0,8), (0,8), colors.gold), ('BACKGROUND', (8,8), (8,8), colors.gold),
        ('BACKGROUND', (1,1), (1,1), colors.gold), ('BACKGROUND', (7,1), (7,1), colors.gold),
        ('BACKGROUND', (1,7), (1,7), colors.gold), ('BACKGROUND', (7,7), (7,7), colors.gold),
        ('BACKGROUND', (2,2), (2,2), colors.gold), ('BACKGROUND', (6,2), (6,2), colors.gold),
        ('BACKGROUND', (2,6), (2,6), colors.gold), ('BACKGROUND', (6,6), (6,6), colors.gold),
        ('BACKGROUND', (3,3), (3,3), colors.gold), ('BACKGROUND', (5,3), (5,3), colors.gold),
        ('BACKGROUND', (3,5), (3,5), colors.gold), ('BACKGROUND', (5,5), (5,5), colors.gold),
        
        # --- COLORED BORDERS ---
        ('BOX', (1,1), (7,7), 1.5, colors.red), ('INNERGRID', (1,1), (7,7), 0.5, colors.black),
        ('BOX', (2,2), (6,6), 1.5, colors.blue),
        ('BOX', (3,3), (5,5), 1.5, colors.green),
        
        # Center
        ('BACKGROUND', (4,4), (4,4), colors.HexColor("#BBDEFB")),
    ]
    
    # Highlight User Moon (Background only)
    if user_cell_coords:
        c, r = user_cell_coords[1], user_cell_coords[0] 
        sbc_style.append(('BACKGROUND', (c,r), (c,r), colors.HexColor("#00E676"))) 

    # Highlight Vedha Causing Planets (Light Red)
    for (vr, vc) in active_vedha_planets:
        sbc_style.append(('BACKGROUND', (vc, vr), (vc, vr), colors.HexColor("#FFCDD2")))

    sbc_table.setStyle(TableStyle(sbc_style))
    elements.append(sbc_table)
    
    # Legend
    legend_text = "<b>Legend:</b> <font color='maroon'><b>Planet (T)</b></font> = Transit | <font color='blue'><b>Planet (B)</b></font> = Birth Position | <font color='#00E676'><b>Green Box</b></font> = Your Moon | <font color='#FFCDD2'><b>Red Box</b></font> = Vedha Active"
    elements.append(Spacer(1, 0.1*inch))
    elements.append(Paragraph(legend_text, styles['SBC_BodyText']))
    elements.append(Spacer(1, 0.4*inch))
    
    # VEDHA ANALYSIS (NEW DETAILED SECTION)
    elements.append(PageBreak())
    elements.append(Paragraph("👁️ Vedha (Obstruction) Analysis", styles['SBC_SectionHeader']))
    
    # Educational Content
    vedha_intro = """
    In the Sarvatobhadra Chakra (SBC), <b>Vedha</b> (literally "Obstruction") is the central technique used to identify blockages or challenges. 
    A planetary transit causing Vedha on your birth stars can indicate delays or specific issues.
    """
    elements.append(Paragraph(vedha_intro, styles['SBC_BodyText']))
    
    steps_text = """
    <b>How Vedha is Analyzed:</b><br/>
    1. <b>Construct Grid:</b> Your birth details are mapped to the 9x9 grid.<br/>
    2. <b>Identify Reference:</b> Your Janma Nakshatra is the anchor point.<br/>
    3. <b>Locate Vedha:</b> We identify positions that "obstruct" your birth star.<br/>
    4. <b>Check Transits:</b> Planets (Saturn, Jupiter, Rahu) transiting these points create the effect.<br/>
    5. <b>Category Impact:</b> The specific life area (Career, Health) affected is pinpointed.<br/>
    6. <b>Remedies:</b> Specific remedial measures are prescribed to allow the energy to flow.
    """
    elements.append(Paragraph(steps_text, styles['SBC_BodyText']))
    elements.append(Spacer(1, 0.1*inch))
    
    # --- TABLE 1: BIRTH DATA BASED ANALYSIS ---
    total_t1_score = 0.0
    t1_rows = []
    t1_header = ["Factor", "Your Value", "Shubh-Vedhas (Benefic)", "Ashubh-Vedhas (Malefic)"]

    # Factor 1 & 2: Varna/Swar (Already have first_char, first_vowel)
    name_str = client_data.get('name', 'Client').strip()
    first_char = name_str[0].upper()
    first_vowel = "A"
    for ch in name_str.lower():
        if ch in "aeiou":
            first_vowel = ch.upper()
            break
            
    varna_cell = find_grid_cell(first_char, grid)
    swar_cell = find_grid_cell(first_vowel, grid)


    # Factor 6: Vaar
    dob_obj = client_data.get('dob')
    if isinstance(dob_obj, str):
        try: dob_obj = datetime.datetime.strptime(dob_obj, "%Y-%m-%d").date()
        except: pass
    wkday_name = dob_obj.strftime("%a") if hasattr(dob_obj, 'strftime') else "Sun"
    vaar_cell = find_grid_cell(wkday_name, grid)
    
    # Factor 7: Ascendant
    u_asc = client_data.get('lagna', 'Unknown').split(' ')[0]
    asc_key = rasi_input_map.get(u_asc, u_asc)
    asc_cell = rasi_coords.get(asc_key)

    # Build Rows
    factors = [
        ("1. Varna (Akshar)", f"{first_char} (Sound)", varna_cell),
        ("2. Swar (Vowel)", f"{first_vowel} (Sound)", swar_cell),
        ("3. Tithi (Birth)", f"{client_data.get('tithi','-')} ({t_type})", t_pos if t_type in tithi_coords else None),
        ("4. Nakshatra", Paragraph(main_nak, styles['SBC_TableText']), user_cell_coords),
        ("5. Chandra-Rasi", f"{u_rasi_clean}", rasi_coords.get(u_rasi_key)),
        ("6. Vaar (Weekday)", f"{wkday_name}-day", vaar_cell),
        ("7. Ascendant", f"{u_asc}", asc_cell)
    ]
    
    t1_ben_count, t1_mal_count = 0, 0
    
    for label, val, cell in factors:
        if cell:
            ben, mal = analyze_vedha_details(cell, current_transits, nak_coords)
            
            t1_ben_count += len(ben)
            t1_mal_count += len(mal)
            
            # Update Score
            s = (len(ben) * 0.75) + (len(mal) * -1.0)
            total_t1_score += s
            
            ben_str = ", ".join(ben) if ben else "-"
            mal_str = ", ".join(mal) if mal else "-"
            t1_rows.append([label, val, ben_str, mal_str])
        else:
            t1_rows.append([label, val, "-", "- (Not plotted)"])
            
    # Render Table 1
    d1 = [t1_header] + t1_rows
    d1_ready = []
    for row in d1:
        d1_ready.append([c if isinstance(c, Paragraph) else Paragraph(f"<b>{c}</b>" if row==d1[0] else str(c), styles['SBC_TableText']) for c in row])
        
    table1 = Table(d1_ready, colWidths=[1.5*inch, 2*inch, 2*inch, 2*inch])
    table1.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor("#BBDEFB")),
        ('GRID', (0,0), (-1,-1), 0.5, colors.grey),
        ('TEXTCOLOR', (2,1), (2,-1), colors.blue), # Benefics Blue
        ('TEXTCOLOR', (3,1), (3,-1), colors.red),  # Malefics Red
        ('VALIGN', (0,0), (-1,-1), 'TOP'),
    ]))
    elements.append(table1)
    
    c1 = "blue" if total_t1_score >= 0 else "red"
    summary_text_1 = f"<font color='blue'>Benefic Vedhas = {t1_ben_count}</font> &nbsp;&nbsp; <font color='red'>Malefic Vedhas = {t1_mal_count}</font> &nbsp;&nbsp; <b>NET = <font color='{c1}'>{total_t1_score:.2f}</font></b>"
    elements.append(Paragraph(summary_text_1, styles['SBC_BodyText']))
    elements.append(Spacer(1, 0.2*inch))
    elements.append(Paragraph(get_net_score_explanation(), styles['SBC_BodyText']))
    elements.append(Spacer(1, 0.3*inch))
    
    
    # --- TABLE 2: SENSITIVE POINTS ---
    elements.append(PageBreak())
    elements.append(Paragraph("<b>Table 2: Vedha Details for Janmaadi-Karmaadi (Sensitive Points)</b>", styles['SBC_SubSectionHeader']))
    
    STD_NAKS = ["Ashwini", "Bharani", "Krittika", "Rohini", "Mrigashira", "Ardra", "Punarvasu", "Pushya", "Ashlesha", "Magha", "PP", "UP", "Hasta", "Chitra", "Swati", "Vishakha", "Anuradha", "Jyeshtha", "Mula", "PA", "UA", "Shravana", "Dhanishta", "Shatabh", "PB", "UB", "Revati"]
    def get_nak_index_loc(name_str):
        name = name_str.lower().strip()
        for i, code in enumerate(STD_NAKS):
            if code.lower() in name or name in code.lower(): return i
        return -1

    t2_header = ["Point", "Nakshatra", "Shubh-Vedhas", "Ashubh-Vedhas"]
    t2_rows = []
    u_nak = client_data.get('nakshatra', '').split(' ')[0]
    u_idx = get_nak_index_loc(u_nak)
    
    sensitive_map = [(1, "(1st) Janma (Birth)"), (10, "(10th) Karma (Work)"), (16, "(16th) Sanghaatik (Debt/Loss)"), (18, "(18th) Samudayik (Setback)"), (19, "(19th) Aadhan (Conception)"), (23, "(23rd) Vinaash (Destruction)"), (26, "(26th) Rajya-Jaati (Community)"), (27, "(27th) Desh (Nation)"), (28, "(28th) Abhishek (Power)")]
    
    sanghaatik_malefics, sanghaatik_benefics, karma_malefics, vinaash_malefics = 0, 0, 0, 0
    total_t2_score, t2_ben_count, t2_mal_count = 0, 0, 0
    
    if u_idx != -1:
        for offset, label in sensitive_map:
             target_idx = (u_idx + offset - 1) % 27
             target_name = STD_NAKS[target_idx]
             t_coord = nak_coords.get(standardize_nak(target_name))
             
             ben_list, mal_list = [], []
             if t_coord: ben_list, mal_list = analyze_vedha_details(t_coord, current_transits, nak_coords)
             nb, nm = len(ben_list), len(mal_list)
             t2_ben_count += nb; t2_mal_count += nm
             if offset == 10: karma_malefics = nm
             if offset == 16: sanghaatik_benefics, sanghaatik_malefics = nb, nm
             if offset == 23: vinaash_malefics = nm
             points = (nb * 0.75) + (nm * -1.0)
             total_t2_score += points
             t2_rows.append([label, Paragraph(get_fancy_nak_name(target_name), styles['SBC_TableText']), ", ".join(ben_list) if ben_list else "-", ", ".join(mal_list) if mal_list else "-"])

    d2 = [t2_header] + t2_rows
    d2_ready = []
    for row in d2: d2_ready.append([c if isinstance(c, Paragraph) else Paragraph(f"<b>{c}</b>" if row==d2[0] else str(c), styles['SBC_TableText']) for c in row])
    table2 = Table(d2_ready, colWidths=[2*inch, 1.5*inch, 2*inch, 2*inch])
    table2.setStyle(TableStyle([('BACKGROUND', (0,0), (-1,0), colors.HexColor("#E0F7FA")), ('GRID', (0,0), (-1,-1), 0.5, colors.grey), ('TEXTCOLOR', (2,1), (2,-1), colors.blue), ('TEXTCOLOR', (3,1), (3,-1), colors.red)]))
    elements.append(table2)
    c2 = "blue" if total_t2_score >= 0 else "red"
    elements.append(Paragraph(f"<font color='blue'>Benefic Vedhas = {t2_ben_count}</font> &nbsp;&nbsp; <font color='red'>Malefic Vedhas = {t2_mal_count}</font> &nbsp;&nbsp; <b>NET = <font color='{c2}'>{total_t2_score:.2f}</font></b>", styles['SBC_BodyText']))
    elements.append(Spacer(1, 0.2*inch))
    elements.append(Paragraph(get_net_score_explanation(), styles['SBC_BodyText']))
    elements.append(Spacer(1, 0.3*inch))

    # --- FINANCIAL IMPLICATIONS & STRATEGY (DETAILED) ---
    elements.append(Paragraph("<b>💸 Financial Implications & Strategy</b>", styles['SBC_SectionHeader']))
    
    # Financial Implications (5 Points)
    elements.append(Paragraph("<b>Financial Implications</b>", styles['SBC_SubSectionHeader']))
    implications = []
    
    # Imp 1: Core Trend
    if total_t1_score < -3.0: implications.append("<b>Core Instability:</b> Heavy malefic cluster on birth coordinates suggests high risk of capital erosion.")
    elif total_t1_score > 0: implications.append("<b>Positive Foundation:</b> Current personal transit cycle supports wealth accumulation and asset growth.")
    else: implications.append("<b>Neutral Stability:</b> Core financial foundation is stable; neither extreme gains nor losses indicated.")

    # Imp 2: Transactional Quality
    if total_t2_score < -2.0: implications.append("<b>Transactional Friction:</b> Obstructions on sensitive functional points indicate delays in payments or credit issues.")
    else: implications.append("<b>Flow Factor:</b> Smooth execution of financial transactions and timely realization of receivables expected.")

    # Imp 3: Loss Exposure (Sanghaatik)
    if sanghaatik_malefics > 0: implications.append(f"<b>Core Risk:</b> {sanghaatik_malefics} malefic(s) on Sanghaatik star suggests 'Debt or Loss' exposure. Avoid new borrowings.")
    else: implications.append("<b>Debt Safety:</b> No malefic stress on Sanghaatik point; current debt positions are likely safe.")

    # Imp 4: Work/Career Impact (Karma)
    if karma_malefics > 0: implications.append(f"<b>Career Drag:</b> Obstructions on Karma point may lead to restricted cash flow from professional services/business.")
    else: implications.append("<b>Professional Support:</b> Your source of income remains healthy and unaffected by major planetary obstacles.")

    # Imp 5: Destructive Elements (Vinaash)
    if vinaash_malefics > 0: implications.append(f"<b>Sudden Outflows:</b> Presence of malefic influence on Vinaash star warns of unexpected maintenance or repair costs.")
    else: implications.append("<b>Maintenance Control:</b> No signs of sudden or 'destructive' financial outflows in this cycle.")

    for imp in implications:
        elements.append(Paragraph(f"• {imp}", styles['SBC_BodyText']))
    
    elements.append(Spacer(1, 0.2*inch))
    # Financial Strategy (5 Points)
    elements.append(Paragraph("<b>Financial Strategy</b>", styles['SBC_SubSectionHeader']))
    strategies = []

    # Strat 1: Asset Allocation
    if total_t1_score + total_t2_score < -5: strategies.append("<b>Liquidity First:</b> Maintain 70% of portfolio in liquid cash or cash equivalents. Do not enter long-term lock-ins.")
    elif total_t1_score + total_t2_score > 2: strategies.append("<b>Growth Mode:</b> Deploy surplus into growth assets; current SBC trend favors equities or business expansion.")
    else: strategies.append("<b>Balanced Approach:</b> Keep a 50-50 ratio between safe bonds and moderate-risk assets.")

    # Strat 2: Trading Stance
    if sanghaatik_malefics > 0: strategies.append("<b>Defensive Stance:</b> Stop-loss orders must be significantly tighter than usual. Avoid 'averaging down' in losing trades.")
    else: strategies.append("<b>Standard Position:</b> Use normal risk-reward ratios; no special hedging required for existing portfolio.")

    # Strat 3: New Ventures
    if total_t2_score < -1: strategies.append("<b>Wait & Watch:</b> Postpone signing new financial contracts or starting new ventures for at least 7 days.")
    else: strategies.append("<b>Green Light:</b> Favorable for initiating new partnerships or signing wealth-related documents.")

    # Strat 4: Expenditure Control
    if vinaash_malefics > 0: strategies.append("<b>Buffer Creation:</b> Create a 15% emergency buffer specifically for unforeseen personal or technical repairs.")
    else: strategies.append("<b>Reinvestment:</b> Focus on reinvesting dividends or profits back into core high-interest zones.")

    # Strat 5: Remedial Timing
    strategies.append("<b>Timing Strategy:</b> Execute major buy/sell orders during 'Shubh-Vedha' hours (typically morning sessions for your current cycle).")

    for strat in strategies:
        elements.append(Paragraph(f"• {strat}", styles['SBC_BodyText']))
    
    elements.append(Spacer(1, 0.4*inch))


    # LUCK FACTORS - DYNAMIC GENERATION
    # --- LIFE CATEGORIES SELECTION ---
    selected_areas = client_data.get('focus_areas', [])
    if not selected_areas:
        selected_areas = ALL_CATEGORIES_LIST
    
    # Generate dynamic Daily Luck Factor
    LUCK_FACTORS = dict(LUCK_FACTORS_TEMPLATE)  # Copy template
    
    if "Daily Luck Factor" in selected_areas:
        # Calculate today's best Muhurtas
        today_muhurtas = calculate_daily_muhurtas(client_data)
        
        # Format best hours
        if today_muhurtas:
            best_times = [m['time'] for m in today_muhurtas[:3]]
            best_hours_text = f"Best hours: {', '.join(best_times)}"
        else:
            best_hours_text = "Best hours: 10:00-10:48, 14:00-14:48"
        
        LUCK_FACTORS["Daily Luck Factor"] = [
            "Influence of daily star is favorable.",
            best_hours_text,
            "Energy flow is stable.",
            "Avoid conflicts in evening.",
            "Good for short travels."
        ]
        
    selected_luck = [area for area in selected_areas if area in LUCK_FACTORS]
    
    if selected_luck:
        elements.append(Paragraph("🌟 Critical Luck Factors", styles['SBC_SectionHeader']))
        elements.append(Paragraph("Overview of time-based energy cycles.", styles['SBC_BodyText']))
        elements.append(Spacer(1, 0.2*inch))
        
        for area in selected_luck:
            points = LUCK_FACTORS[area]
            elements.append(Paragraph(f"<b>{area}</b>", styles['SBC_SubSectionHeader']))
            for pt in points:
                elements.append(Paragraph(f"• {pt}", styles['SBC_BodyText']))
            elements.append(Spacer(1, 0.1*inch))
        elements.append(Spacer(1, 0.3*inch))
    
    # --- TODAY'S AUSPICIOUS HOURS (MUHURTA ANALYSIS) ---
    if "Daily Luck Factor" in selected_areas:
        elements.append(Paragraph("🕐 Today's Auspicious Hours (Muhurta Analysis)", styles['SBC_SectionHeader']))
        elements.append(Paragraph("Based on Sarvatobhadra Chakra Vedha analysis, the following time slots are most favorable for important activities today.", styles['SBC_BodyText']))
        elements.append(Spacer(1, 0.2*inch))
        
        # Calculate Muhurtas for today
        today_muhurtas = calculate_daily_muhurtas(client_data)
        
        if today_muhurtas:
            muhurta_data = [["Time Slot", "Vedha Influence", "Recommendation"]]
            
            for m in today_muhurtas:
                # Color code based on quality
                if m['quality'] == "Excellent":
                    time_color = "green"
                elif m['quality'] == "Good":
                    time_color = "blue"
                elif m['quality'] == "Neutral":
                    time_color = "orange"
                else:
                    time_color = "red"
                
                muhurta_data.append([
                    Paragraph(f"<font color='{time_color}'><b>{m['time']}</b></font>", styles['SBC_TableText']),
                    Paragraph(m['vedha_influence'], styles['SBC_TableText']),
                    Paragraph(m['recommendation'], styles['SBC_TableText'])
                ])
            
            muhurta_table = Table(muhurta_data, colWidths=[1.5*inch, 2.5*inch, 3*inch])
            muhurta_table.setStyle(TableStyle([
                ('BACKGROUND', (0,0), (-1,0), colors.HexColor("#E3F2FD")),
                ('GRID', (0,0), (-1,-1), 0.5, colors.grey),
                ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
                ('PADDING', (0,0), (-1,-1), 6),
            ]))
            elements.append(muhurta_table)
            
            # Add summary of best hours
            elements.append(Spacer(1, 0.2*inch))
            best_hours = [m for m in today_muhurtas if m['quality'] in ['Excellent', 'Good']]
            if best_hours:
                best_times_text = ", ".join([m['time'] for m in best_hours[:3]])
                elements.append(Paragraph(f"<b>✅ Best Hours Today:</b> {best_times_text}", styles['SBC_BodyText']))
            
            avoid_hours = [m for m in today_muhurtas if m['quality'] == 'Avoid']
            if avoid_hours:
                avoid_times_text = ", ".join([m['time'] for m in avoid_hours[:2]])
                elements.append(Paragraph(f"<b>⚠️ Avoid Hours:</b> {avoid_times_text}", styles['SBC_BodyText']))
        else:
            elements.append(Paragraph("Muhurta calculation unavailable for today.", styles['SBC_BodyText']))
        
        elements.append(Spacer(1, 0.3*inch))

    # --- STRATEGIC SPECIALIZED ANALYSIS (FOREIGN/PROFESSION) ---
    special_findings = analyze_special_triggers(client_data, current_transits, nak_coords)
    
    # Filter findings based on selected areas
    relevant_findings = []
    if "Foreign Connections" in selected_areas:
        relevant_findings.extend([f for f in special_findings if f[0] == "Foreign Connection"])
    if "Job vs Business (Suitability)" in selected_areas:
        relevant_findings.extend([f for f in special_findings if f[0] == "Professional Suitability"])

    if relevant_findings:
        elements.append(Paragraph("🌐 Strategic Specialized Analysis", styles['SBC_SectionHeader']))
        elements.append(Paragraph("Advanced diagnostics based on directional Vedhas and specific Nakshatra triggers.", styles['SBC_BodyText']))
        
        diag_data = [["Category", "Diagnostic Finding"]]
        for cat, msg in relevant_findings:
            diag_data.append([cat, Paragraph(msg, styles['SBC_TableText'])])
            
        diag_table = Table(diag_data, colWidths=[1.8*inch, 5.2*inch])
        diag_table.setStyle(TableStyle([
            ('BACKGROUND', (0,0), (-1,0), colors.HexColor("#FFF9C4")),
            ('GRID', (0,0), (-1,-1), 0.5, colors.grey),
            ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ]))
        elements.append(diag_table)
        elements.append(Spacer(1, 0.3*inch))

    # PREDICTION CATEGORIES
    selected_life = [area for area in selected_areas if area in LIFE_CATEGORIES]
    
    if selected_life:
        elements.append(Paragraph("🔮 Category-wise Predictions", styles['SBC_SectionHeader']))
        for area in selected_life:
            content = LIFE_CATEGORIES[area]
            header_text = f"{content['icon']}  {area} (Score: {content['score']}/100)"
            elements.append(Paragraph(header_text, styles['SBC_SubSectionHeader']))
            
            # Print 5+ points
            for pt in content['points']:
                elements.append(Paragraph(f"• {pt}", styles['SBC_BodyText']))
            
            # Visual Score Bar
            d_chart = Drawing(400, 30)
            d_chart.add(Rect(0, 0, 300, 15, fillColor=colors.lightgrey, strokeColor=None))
            bar_width = (content['score'] / 100) * 300
            d_chart.add(Rect(0, 0, bar_width, 15, fillColor=content['color'], strokeColor=None))
            d_chart.add(String(310, 3, f"{content['score']}/100", fontName='Helvetica-Bold', fontSize=10))
            elements.append(d_chart)
            elements.append(Spacer(1, 0.2*inch))

    # --- DYNAMIC REMEDIES (10+ Points) ---
    elements.append(PageBreak())
    elements.append(Paragraph("🛡️ Remedies & Recommendations", styles['SBC_SectionHeader']))
    
    # Identify Malefic Planets causing Vedha
    malefic_offenders = []
    if t1_mal_count > 0 or t2_mal_count > 0:
        # Collect unique malefics from both tables
        # (This is approximate as we don't have a flat list here, but we can infer from the hits list)
        for h in vedha_hits:
            p_code = h[2].split(' ')[0] # E.g. "Sat"
            if p_code in ["Sat", "Mars", "Sun", "Rahu", "Ketu"] and p_code not in malefic_offenders:
                malefic_offenders.append(p_code)
    
    # Base remedies
    dynamic_remedies = []
    for p in malefic_offenders:
        dynamic_remedies.append(f"<b>Priority Remedy for {p}:</b> {get_remedy(p)}")
        
    # Standard supportive remedies
    std_remedies = [
        "Mantra: Om Namah Shivaya (108 times daily).",
        "Ritual: Light a ghee lamp on your lucky days.",
        "Wellness: Drink water stored in copper vessel.",
        "Color Therapy: Avoid dark grey or black during stressful transits.",
        "Direction: Meditate facing North-East for clarity.",
        "Charity: Donate appropriate items as mentioned in the Vedha table.",
        f"Gemstone: Consult an expert for {client_data['nakshatra']} compatible stones.",
        "Vedic Shanti: Perform a Navagraha Shanti if malefic Vedha exceeds 3 points."
    ]
    
    # Build combined list
    final_remedies = dynamic_remedies + std_remedies[:(12 - len(dynamic_remedies))]
    
    for r in final_remedies:
        elements.append(Paragraph(f"• {r}", styles['SBC_BodyText']))
        
    elements.append(Spacer(1, 0.5*inch))
    
    # --- DYNAMIC SUMMARY & CLOSING NOTES ---
    elements.append(Paragraph("Summary & Closing Notes", styles['SBC_SectionHeader']))
    elements.append(Spacer(1, 0.2*inch))
    
    # Calculate Dynamic Luck Factor
    total_net = total_t1_score + total_t2_score
    luck_percent = 70 + (total_net * 3) 
    luck_percent = max(30, min(95, int(luck_percent))) 
    
    dynamic_summary = []
    if total_net > 2:
        dynamic_summary.append("<b>Overall:</b> The current transit period is highly positive and expansive.")
    elif total_net < -2:
        dynamic_summary.append("<b>Overall:</b> This is a period of significant karmic testing and requires caution.")
    else:
        dynamic_summary.append("<b>Overall:</b> The period offers balanced energy with manageable challenges.")

    if t1_mal_count > 1:
        dynamic_summary.append(f"<b>Core Factors:</b> Obstructions on your birth coordinates (Table 1) suggest temporary hurdles.")
    else:
        dynamic_summary.append("<b>Core Factors:</b> Your primary astrological factors are well-aligned at this time.")

    if sanghaatik_malefics > 0:
        dynamic_summary.append("<b>Financial:</b> Exposure on the Sanghaatik points suggests risk in investments.")
    else:
        dynamic_summary.append("<b>Financial:</b> Your financial coordinates are relatively stable.")

    # malefic_offenders is dummy/simplified here, check from Table 2 results if needed
    mal_offenders = [] # Placeholder or link to actual analysis
    
    if total_net > 0:
        dynamic_summary.append(f"<b>Personal Profile:</b> {client_data.get('name')} is entering a phase where {selected_areas[0] if selected_areas else 'core goals'} will receive cosmic support.")
    else:
        dynamic_summary.append(f"<b>Personal Profile:</b> {client_data.get('name')}'s chart suggests a period of internal consolidation regarding {selected_areas[0] if selected_areas else 'key life areas'}.")
    
    dynamic_summary.append(f"<b>Luck Factor:</b> Your overall luck factor is <b>{luck_percent}% favorable</b> based on current Vedha analysis.")
    dynamic_summary.append("<b>Duration:</b> Remedies suggested should be followed for at least 41 days for best results.")
    dynamic_summary.append("<b>Cycle:</b> Period of higher yields expected post next major transit phase.")
    dynamic_summary.append("<b>Review:</b> A fresh analysis is recommended every quarter or after significant life events.")
    dynamic_summary.append("<b>Note:</b> This report is generated based on Sarvatobhadra Chakra rules for the current time.")

    for pt in dynamic_summary:
       elements.append(Paragraph(f"• {pt}", styles['SBC_BodyText']))

    elements.append(Spacer(1, 0.4*inch))
    
    # Move Auspicious Days Forecast to new page
    elements.append(PageBreak()) 
    elements.append(Paragraph("📅 Auspicious Days Forecast", styles['SBC_SectionHeader']))
    elements.append(Paragraph("The following days are identified as the most auspicious based on your Sarvatobhadra Chakra alignment (Combined scores of Table 1 & Table 2).", styles['SBC_BodyText']))
    elements.append(Spacer(1, 0.2*inch))
    
    good_days_data = find_good_days(client_data)
    
    # Check if there are NO positive days in the first 5 months (Feb-May)
    early_months = ['February 2026', 'March 2026', 'April 2026', 'May 2026']
    has_early_positive_days = any(month in good_days_data for month in early_months)
    
    if not has_early_positive_days and good_days_data:
        # Has June+ data but no Feb-May data - show explanation first
        elements.append(Paragraph("<b>⚠️ Challenging Transit Period (February - May 2026)</b>", styles['SBC_SubSectionHeader']))
        elements.append(Paragraph(
            "Based on current Sarvatobhadra Chakra analysis, no days with positive combined scores were found from February through May 2026. "
            "This indicates a <b>challenging astrological period with heavy malefic influences</b> during these months.",
            styles['SBC_BodyText']
        ))
        elements.append(Spacer(1, 0.2*inch))
        
        # Add specific astrological observations
        elements.append(Paragraph("<b>🔍 Astrological Observations</b>", styles['SBC_SubSectionHeader']))
        
        # Analyze current transits to show specific challenges
        current_transits = calculate_live_transits()
        grid, nak_coords = get_sbc_grid_layout()
        birth_nak = standardize_nak(client_data.get('nakshatra', ''))
        birth_nak_coord = nak_coords.get(birth_nak) if birth_nak in nak_coords else None
        
        observations = []
        
        if birth_nak_coord:
            benefics, malefics = analyze_vedha_details(birth_nak_coord, current_transits, nak_coords)
            
            if malefics:
                mal_list = ", ".join(malefics[:3])  # Show top 3
                observations.append(f"<b>Birth Nakshatra Affliction:</b> Your birth Nakshatra ({birth_nak}) is currently under Vedha from {mal_list}. This creates obstacles in personal initiatives and overall well-being.")
            
            if len(malefics) > len(benefics):
                observations.append(f"<b>Malefic Dominance:</b> {len(malefics)} malefic influences versus {len(benefics)} benefic influences on your core chart points, indicating a period of significant resistance.")
        
        # Check Table 2 sensitive points
        observations.append(f"<b>Sensitive Points Impact:</b> Analysis of Janmaadi-Karmaadi points shows consistent negative scores, indicating challenges in professional execution, financial flow, and karmic fulfillment.")
        
        # Add Dasha-specific observation
        current_dasha = client_data.get('dasha', 'Unknown')
        current_bhukti = client_data.get('bhukti', 'Unknown')
        observations.append(f"<b>Dasha Period:</b> Current Mahadasha ({current_dasha}) and Bhukti ({current_bhukti}) combination is not receiving favorable transit support, compounding the challenging nature of this period.")
        
        # Rasi-specific
        rasi = client_data.get('rasi', 'Unknown')
        observations.append(f"<b>Rasi Transit:</b> Malefic planets are transiting through or aspecting your birth Rasi ({rasi}), creating additional stress on your foundational life areas.")
        
        for obs in observations:
            elements.append(Paragraph(f"• {obs}", styles['SBC_BodyText']))
            elements.append(Spacer(1, 0.05*inch))
        
        elements.append(Spacer(1, 0.2*inch))
        
        # Guidance section
        elements.append(Paragraph("<b>📋 Guidance for This Period</b>", styles['SBC_SubSectionHeader']))
        
        challenging_period_guidance = [
            "<b>Remedial Measures:</b> Intensify your remedial practices - daily prayers to your birth Nakshatra deity, mantra chanting, charity on relevant days (especially Saturdays for Saturn, Tuesdays for Mars/Rahu), and temple visits are highly recommended.",
            
            "<b>Conservative Approach:</b> Avoid major financial commitments, new business ventures, property purchases, or significant life changes during this period. Maintain status quo and focus on consolidation.",
            
            "<b>Health Vigilance:</b> Pay extra attention to health matters. Follow a disciplined routine, avoid risky activities, and consult medical professionals for any concerns promptly. Preventive care is crucial.",
            
            "<b>Relationship Care:</b> Exercise patience in personal and professional relationships. Misunderstandings may arise more easily - practice clear communication, avoid conflicts, and be diplomatic.",
            
            "<b>Financial Caution:</b> Preserve capital rather than seeking growth. Avoid speculative investments, lending money, or taking on new debts. Build emergency reserves of at least 6 months' expenses.",
            
            "<b>Spiritual Growth:</b> Use this challenging period for inner development. Meditation, self-reflection, spiritual studies, and karma yoga can transform obstacles into opportunities for soul growth.",
            
            "<b>Timing Strategy:</b> For unavoidable important activities, consult the daily Muhurta analysis in this report to choose the least unfavorable time slots. Even in challenging periods, some hours are better than others.",
            
            "<b>Patience & Faith:</b> Remember that all astrological periods are temporary. This challenging phase will pass. Maintain faith, continue your spiritual practices, and avoid making decisions from fear or desperation.",
            
            "<b>Quarterly Review:</b> Generate a fresh SBC analysis every 3 months to identify when favorable transits begin to return. The situation will improve as planets move into better positions.",
            
            "<b>Professional Consultation:</b> Consider consulting with a qualified Vedic astrologer for personalized remedies specific to your complete birth chart, including gemstone recommendations and specific mantras."
        ]
        
        for guidance in challenging_period_guidance:
            elements.append(Paragraph(f"• {guidance}", styles['SBC_BodyText']))
            elements.append(Spacer(1, 0.05*inch))
        
        elements.append(Spacer(1, 0.2*inch))
        elements.append(Paragraph(
            "<b>Note:</b> While no fully auspicious days are available, refer to the Muhurta Analysis section for the best available time slots each day. "
            "Focus on the 'Good' and 'Neutral' quality hours for essential activities.",
            styles['SBC_BodyText']
        ))
    
    # Always show available auspicious days (if any exist)
    if good_days_data:
        if not has_early_positive_days:
            # Already showed explanation above, now show June+ results
            elements.append(Spacer(1, 0.3*inch))
            elements.append(Paragraph("<b>📅 Auspicious Days (June 2026 Onwards)</b>", styles['SBC_SubSectionHeader']))
            elements.append(Paragraph(
                "The following months show improvement with positive auspicious days:",
                styles['SBC_BodyText']
            ))
            elements.append(Spacer(1, 0.2*inch))
        
        for month, days in good_days_data.items():
            elements.append(Paragraph(f"<b>{month}</b>", styles['SBC_SubSectionHeader']))
            for d in days:
                date_str = d[0].strftime('%d %B, %Y (%a)')
                s1_str = f"<font color='green'>{d[1]:+.2f}</font>"
                s2_str = f"<font color='green'>{d[2]:+.2f}</font>"
                comb_score = d[1] + d[2]
                elements.append(Paragraph(f"• <b>{date_str}:</b> Table 1: {s1_str} | Table 2: {s2_str} | <b>Combined: {comb_score:+.2f}</b>", styles['SBC_BodyText']))
            elements.append(Spacer(1, 0.1*inch))
    elif not good_days_data:
        # Completely no auspicious days in entire 180 day period
        # Show full challenging period explanation (already shown above in the if not has_early_positive_days block)
        # Just need to add the guidance section here
        elements.append(Spacer(1, 0.2*inch))
        elements.append(Paragraph("<b>📋 Guidance for This Period</b>", styles['SBC_SubSectionHeader']))
        
        challenging_period_guidance = [
            "<b>Remedial Measures:</b> Intensify your remedial practices - daily prayers to your birth Nakshatra deity, mantra chanting, charity on relevant days (especially Saturdays for Saturn, Tuesdays for Mars/Rahu), and temple visits are highly recommended.",
            
            "<b>Conservative Approach:</b> Avoid major financial commitments, new business ventures, property purchases, or significant life changes during this period. Maintain status quo and focus on consolidation.",
            
            "<b>Health Vigilance:</b> Pay extra attention to health matters. Follow a disciplined routine, avoid risky activities, and consult medical professionals for any concerns promptly. Preventive care is crucial.",
            
            "<b>Relationship Care:</b> Exercise patience in personal and professional relationships. Misunderstandings may arise more easily - practice clear communication, avoid conflicts, and be diplomatic.",
            
            "<b>Financial Caution:</b> Preserve capital rather than seeking growth. Avoid speculative investments, lending money, or taking on new debts. Build emergency reserves of at least 6 months' expenses.",
            
            "<b>Spiritual Growth:</b> Use this challenging period for inner development. Meditation, self-reflection, spiritual studies, and karma yoga can transform obstacles into opportunities for soul growth.",
            
            "<b>Timing Strategy:</b> For unavoidable important activities, consult the daily Muhurta analysis in this report to choose the least unfavorable time slots. Even in challenging periods, some hours are better than others.",
            
            "<b>Patience & Faith:</b> Remember that all astrological periods are temporary. This challenging phase will pass. Maintain faith, continue your spiritual practices, and avoid making decisions from fear or desperation.",
            
            "<b>Quarterly Review:</b> Generate a fresh SBC analysis every 3 months to identify when favorable transits begin to return. The situation will improve as planets move into better positions.",
            
            "<b>Professional Consultation:</b> Consider consulting with a qualified Vedic astrologer for personalized remedies specific to your complete birth chart, including gemstone recommendations and specific mantras."
        ]
        
        for guidance in challenging_period_guidance:
            elements.append(Paragraph(f"• {guidance}", styles['SBC_BodyText']))
            elements.append(Spacer(1, 0.05*inch))
        
        elements.append(Spacer(1, 0.2*inch))
        elements.append(Paragraph(
            "<b>Note:</b> While no fully auspicious days are available, refer to the Muhurta Analysis section for the best available time slots each day. "
            "Focus on the 'Good' and 'Neutral' quality hours for essential activities.",
            styles['SBC_BodyText']
        ))
    
    elements.append(Spacer(1, 0.5*inch))



    
    # --- DISCLAIMER SECTION ---
    elements.append(Paragraph("<b>Disclaimer & Terms of Use</b>", styles['SBC_SubSectionHeader']))
    disclaimer_text = """
    This report is generated based on the principles of Sarvatobhadra Chakra and Vedic Astrology. 
    Astrological predictions are for educational and guidance purposes only. They do not constitute 
    financial, professional, or legal advice. Results may vary based on individual karmic factors 
    and accuracy of birth data provided. Users are advised to exercise their own discretion and 
    judgment before making significant life decisions.
    """
    elements.append(Paragraph(disclaimer_text, styles['SBC_BodyText']))

    doc.build(elements, onFirstPage=draw_header, onLaterPages=draw_header)
    buffer.seek(0)
    return buffer

# --- MAIN UI ---

def main():
    # Load Profiles State
    if 'profiles_loaded' not in st.session_state:
        st.session_state['profiles_loaded'] = load_profiles()

    st.title("🔮 Sarvatobhadra Chakra")
    st.markdown("### Premium Predictive Insights Generator")

    # SIDEBAR: LOAD/DELETE PROFILES
    with st.sidebar:
        st.header("📂 Profiles")
        profiles = load_profiles() 
        profile_names = [p.get('name', 'Unknown') for p in profiles]
        
        # Function to load profile into session state
        def load_profile_data():
            sel_name = st.session_state.get('profile_selector')
            if sel_name and sel_name != "-- New Profile --":
                data = next((p for p in profiles if p.get('name') == sel_name), None)
                if data:
                    st.session_state['input_name'] = data.get('name', '')
                    try: st.session_state['input_dob'] = datetime.datetime.strptime(data.get('dob'), '%Y-%m-%d').date()
                    except: pass
                    
                    try: st.session_state['input_tob'] = datetime.datetime.strptime(data.get('tob'), '%H:%M:%S').time()
                    except: pass
                
                    st.session_state['input_pob'] = data.get('pob', '')
                    st.session_state['input_gender'] = data.get('gender', 'Male')
                    
                    if data.get('nakshatra') in NAKSHATRAS: st.session_state['input_nakshatra'] = data.get('nakshatra')
                    if data.get('rasi') in RASIS: st.session_state['input_rasi'] = data.get('rasi')
                    
                    st.session_state['input_pada'] = data.get('pada', 1)
                    st.session_state['input_dasha'] = data.get('dasha', 'Ketu')
                    st.session_state['input_bhukti'] = data.get('bhukti', 'Ketu')
                    st.session_state['input_tithi'] = data.get('tithi', TITHIS[0] if data.get('tithi') in TITHIS else TITHIS[0])
                    st.session_state['input_alphabet'] = data.get('alphabet', '')
                    # Default to ALL categories if focus_areas is empty or missing
                    saved_focus = data.get('focus_areas', [])
                    st.session_state['input_focus'] = saved_focus if saved_focus else ALL_CATEGORIES_LIST
                    
                    
                    bp_data = data.get('birth_planets', {})
                    saved_lagna = data.get('lagna', '—')
                    if saved_lagna not in NAKSHATRAS and saved_lagna != '—': saved_lagna = '—'
                    st.session_state['bp_lagna'] = saved_lagna

                    st.session_state['bp_sun'] = bp_data.get('Sun', '—')
                    st.session_state['bp_mars'] = bp_data.get('Mars', '—')
                    st.session_state['bp_merc'] = bp_data.get('Merc', '—')
                    st.session_state['bp_jup'] = bp_data.get('Jup', '—')
                    st.session_state['bp_ven'] = bp_data.get('Ven', '—')
                    st.session_state['bp_sat'] = bp_data.get('Sat', '—')
                    st.session_state['bp_rahu'] = bp_data.get('Rahu', '—')
                    st.session_state['bp_ketu'] = bp_data.get('Ketu', '—')

        selected_profile_name = st.selectbox("Select Profile", ["-- New Profile --"] + profile_names, 
                                            key="profile_selector", on_change=load_profile_data)
        
        if selected_profile_name != "-- New Profile --":
            if st.button("🗑️ Delete Profile", use_container_width=True):
                delete_profile_from_disk(selected_profile_name)
                st.rerun()
    
    # Callback to auto-fill alphabet
    def update_alphabet():
        name_val = st.session_state.get('input_name', '')
        if name_val:
            first_char = name_val.strip()[0].upper()
            st.session_state['input_alphabet'] = first_char

    st.subheader("Client Details")
    c1, c2 = st.columns(2)
    with c1:
        name = st.text_input("Name", key="input_name", on_change=update_alphabet)
        dob = st.date_input("DOB", key="input_dob", min_value=datetime.date(1900,1,1))
        tob = st.time_input("TOB", key="input_tob", value=datetime.time(10,0), step=60)
    with c2:
        pob = st.text_input("Place", key="input_pob")
        gender = st.selectbox("Gender", ["Male", "Female", "Other"], key="input_gender")
        
    st.subheader("Astrological Inputs")
    c1, c2 = st.columns(2)
    with c1: 
        nakshatra = st.selectbox("Nakshatra", NAKSHATRAS, key="input_nakshatra")
        pada = st.selectbox("Pada (Quarter)", [1, 2, 3, 4], key="input_pada")
        # Dasha Input
        dasha_list = ["Ketu", "Venus (Shukra)", "Sun (Surya)", "Moon (Chandra)", "Mars (Kuja)", "Rahu", "Jupiter (Guru)", "Saturn (Shani)", "Mercury (Budha)"]
        current_dasha = st.selectbox("Current Mahadasha", dasha_list, key="input_dasha")
    with c2: 
        rasi = st.selectbox("Rasi", RASIS, key="input_rasi")
        # tithi moved down effectively via layout logic, but let's keep it clean
        tithi = st.selectbox("Tithi", TITHIS, key="input_tithi")
        
        # Spacer or logic alignment
        st.write("") # Spacer for alignment if needed
        st.write("") 
        
        # Bhukti Input
        current_bhukti = st.selectbox("Current Bhukti", dasha_list, key="input_bhukti")
    
    alphabet = st.text_input("SBC Alphabet (First Letter/Sound of Name)", max_chars=1, 
                           help="Enter the first letter of your name (e.g., 'R' for Rajagopal). This is the 'Nama Akshara' used for the Chakra.",
                           key="input_alphabet").upper()
    
    # ADVANCED: BIRTH PLANETS INPUT (NEW)
    with st.expander("Advanced: Birth Planetary Positions (Optional)"):
        st.caption("Select Nakshatra for each planet to display on the chart in BLUE. Leave as '—' if unknown.")
        
        col_p1, col_p2 = st.columns(2)
        nak_options = ["—"] + NAKSHATRAS
        
        with col_p1:
            lagna_nak = st.selectbox("Lagna (Asc)", nak_options, key="bp_lagna") # Moved Here
            sun_nak = st.selectbox("Sun (Su)", nak_options, key="bp_sun")
            mars_nak = st.selectbox("Mars (Ma)", nak_options, key="bp_mars")
            merc_nak = st.selectbox("Mercury (Me)", nak_options, key="bp_merc")
            jup_nak = st.selectbox("Jupiter (Ju)", nak_options, key="bp_jup")
        
        with col_p2:
            st.write("")
            st.write("") # Spacers to align
            ven_nak = st.selectbox("Venus (Ve)", nak_options, key="bp_ven")
            sat_nak = st.selectbox("Saturn (Sa)", nak_options, key="bp_sat")
            rahu_nak = st.selectbox("Rahu (Ra)", nak_options, key="bp_rahu")
            ketu_nak = st.selectbox("Ketu (Ke)", nak_options, key="bp_ketu")
    
    st.subheader("Report Configuration")
    with st.expander("Select Report Categories (Click to View/Edit)", expanded=False):
        focus_areas = st.multiselect(
            "Select Categories:",
            ALL_CATEGORIES_LIST,
            default=ALL_CATEGORIES_LIST,
            key="input_focus"
        )
    
    st.markdown("---")
    b1, b2 = st.columns([1, 4])
    save = b1.button("💾 Save Profile")
    gen = b2.button("Generate Premium Report")

    # LOGIC TO HANDLE MISSING ALPHABET AUTOMATICALLY
    safe_alphabet = alphabet
    if not safe_alphabet and name:
        safe_alphabet = name.strip()[0].upper()
    
    # AUTO-CALCULATE VALIDITY (1 Year)
    auto_valid_till = datetime.date.today() + datetime.timedelta(days=365)
        
    if save:
        if name:
            b_planets = {
                "Lagna": lagna_nak, "Sun": sun_nak, "Mars": mars_nak, "Merc": merc_nak, "Jup": jup_nak, 
                "Ven": ven_nak, "Sat": sat_nak, "Rahu": rahu_nak, "Ketu": ketu_nak
            }
            # Remove unset
            b_planets = {k: v for k, v in b_planets.items() if v != "—"}
            
            data = {"name": name, "dob": str(dob), "tob": str(tob), "pob": pob, "gender": gender,
                    "nakshatra": nakshatra, "lagna": lagna_nak, "pada": pada, "rasi": rasi, "tithi": tithi,
                    "dasha": current_dasha, "bhukti": current_bhukti,
                    "alphabet": safe_alphabet, "focus_areas": focus_areas, "valid_till": auto_valid_till,
                    "birth_planets": b_planets}
            
            # Correct Persistence Logic: Load current list first
            profiles = load_profiles()
            # check if exists
            updated = False
            for i, p in enumerate(profiles):
                if p['name'] == name:
                    profiles[i] = data
                    updated = True
                    break
            if not updated:
                profiles.append(data)
            
            save_profiles(profiles)
            st.success(f"✅ Successfully Saved Profile: {name}")
            st.rerun() # Rerun to refresh the sidebar list
        else:
            st.error("⚠️ Please enter a 'Name' to save the profile.")
        
    if gen:
        missing_fields = []
        if not name: missing_fields.append("Name")
        if not pob: missing_fields.append("Place of Birth")
        
        if not missing_fields:
            b_planets = {
                "Lagna": lagna_nak, "Sun": sun_nak, "Mars": mars_nak, "Merc": merc_nak, "Jup": jup_nak, 
                "Ven": ven_nak, "Sat": sat_nak, "Rahu": rahu_nak, "Ketu": ketu_nak
            }
            # Remove unset
            b_planets = {k: v for k, v in b_planets.items() if v != "—"}
            
            data = {"name": name, "dob": str(dob), "tob": str(tob), "pob": pob, "gender": gender,
                "nakshatra": nakshatra, "lagna": lagna_nak, "pada": pada, "rasi": rasi, "tithi": tithi,
                "dasha": current_dasha, "bhukti": current_bhukti,
                "alphabet": safe_alphabet, "focus_areas": focus_areas, "valid_till": auto_valid_till,
                "birth_planets": b_planets}
                
            with st.spinner("Generating Premium Report..."):
                pdf = create_pdf(data)
            st.success("✅ Report Generated Successfully!")
            st.download_button("📥 Download PDF Report", pdf, f"SBC_{name.replace(' ', '_')}.pdf", "application/pdf")
        else:
            st.error(f"⚠️ Missing required fields: {', '.join(missing_fields)}")
            
if __name__ == "__main__":
    main()
