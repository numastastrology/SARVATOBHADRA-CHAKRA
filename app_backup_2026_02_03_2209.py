import streamlit as st
import datetime
import io
import json
import os
import random
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.units import inch, cm
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak, Image as PImage
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_JUSTIFY
from reportlab.graphics.shapes import Drawing, Circle, Rect, String, Group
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

# --- PROFILE MANAGEMENT ---
PROFILES_FILE = "profiles.json"

def load_profiles():
    if not os.path.exists(PROFILES_FILE):
        return {}
    try:
        with open(PROFILES_FILE, 'r') as f:
            return json.load(f)
    except:
        return {}

def save_profile_to_disk(name, data):
    profiles = load_profiles()
    # Serialize dates
    data['dob'] = str(data['dob'])
    data['tob'] = str(data['tob'])
    if 'valid_till' in data: data['valid_till'] = str(data['valid_till'])
    
    profiles[name] = data
    with open(PROFILES_FILE, 'w') as f:
        json.dump(profiles, f, indent=4)

def delete_profile_from_disk(name):
    profiles = load_profiles()
    if name in profiles:
        del profiles[name]
        with open(PROFILES_FILE, 'w') as f:
            json.dump(profiles, f, indent=4)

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
LUCK_FACTORS = {
    "Daily Luck Factor": ["Influence of daily star is favorable.", "Best hours: 10 AM - 12 PM.", "Energy flow is stable.", "Avoid conflicts in evening.", "Good for short travels."],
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

ALL_CATEGORIES_LIST = list(LUCK_FACTORS.keys()) + list(LIFE_CATEGORIES.keys())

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
    styles.add(ParagraphStyle(name='SBC_Subtitle', parent=styles['Normal'], fontName='Helvetica', fontSize=14, leading=18, alignment=TA_CENTER, textColor=RL_MAROON))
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
    
    # Chakra Art
    d = Drawing(400, 200)
    d.add(Circle(200, 100, 80, fillColor=RL_ROYAL_BLUE, strokeColor=RL_GOLD, strokeWidth=2))
    d.add(Circle(200, 100, 60, fillColor=None, strokeColor=colors.white, strokeWidth=1))
    d.add(Circle(200, 100, 40, fillColor=colors.gold, strokeColor=None))
    d.add(String(200, 100, "SBC", textAnchor='middle', fontName='Times-Bold', fontSize=20, fillColor=RL_ROYAL_BLUE))
    elements.append(d)
    
    elements.append(Spacer(1, 1*inch))
    elements.append(Paragraph(f"Exclusively Prepared For:", styles['SBC_Subtitle']))
    elements.append(Paragraph(f"<b>{client_data.get('name', 'Client')}</b>", styles['SBC_Title']))
    elements.append(Spacer(1, 0.2*inch))
    
    # Validity
    valid_till = client_data.get('valid_till', str(datetime.date.today()))
    elements.append(Paragraph(f"Report Generated: {datetime.date.today().strftime('%B %d, %Y')}", styles['SBC_Subtitle']))
    elements.append(Paragraph(f"<b>Valid Till: {valid_till}</b>", styles['SBC_Subtitle']))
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
    p_tithi = Paragraph(client_data['tithi'], styles['SBC_TableTextBold'])
    p_alpha = Paragraph(client_data['alphabet'], styles['SBC_TableTextBold'])
    
    # Dasha Info
    dasha_display = f"{client_data.get('dasha', 'N/A')} / {client_data.get('bhukti', 'N/A')}"
    p_dasha = Paragraph(dasha_display, styles['SBC_TableTextBold'])
    
    p_dasha_label = Paragraph("Current Dasha / Bhukti", styles['SBC_TableText'])
    
    data_table = [
        ["Name", p_name, "Date of Birth", p_dob],
        ["Time", disp_tob, "Place", p_place],
        ["Nakshatra", p_nak, "Rasi", p_rasi],
        ["Tithi", p_tithi, "Alpha Code", p_alpha],
        [p_dasha_label, p_dasha, "", ""]
    ]
    
    # Merging last row for Dasha
    table = Table(data_table, colWidths=[1.2*inch, 2.3*inch, 1.2*inch, 2.3*inch])
    table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (0,-1), colors.HexColor("#E0E7FF")),
        ('BACKGROUND', (2,0), (2,-2), colors.HexColor("#E0E7FF")), # Skip merge cell background?
        ('SPAN', (1,4), (3,4)), # Merge Dasha Value cells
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
    # Ring 1 (Outer): Nakshatras (Indices 0 and 8)
    # Ring 2: Vowels / Sounds (Indices 1 and 7)
    # Ring 3: Rasis (Indices 2 and 6)
    # Ring 4: Tithis / Constellations (Indices 3 and 5)
    # Center: Purna (Index 4)

    # Grid initialization
    grid = [["" for _ in range(9)] for _ in range(9)]
    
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
    rasis = ["Aries", "Taurus", "Gemini", "Cancer", "Leo", "Virgo", "Libra", "Scorpio", "Sagitt", "Capri", "Aquar", "Pisces"]
    # Mapping rasis to corners of 3rd ring
    grid[2][2] = "Aries"; grid[2][3] = "Taurus"; grid[2][4] = "Gemini"; grid[2][5] = "Cancer"; grid[2][6] = "Leo"
    grid[3][6] = "Virgo"; grid[4][6] = "Libra"; grid[5][6] = "Scorpio"
    grid[6][6] = "Sagitt"; grid[6][5] = "Capri"; grid[6][4] = "Aquar"; grid[6][3] = "Pisces"; grid[6][2] = "Aries"
    grid[5][2] = "Pisces"; grid[4][2] = "Aquar"; grid[3][2] = "Capri"

    # 4. FOURTH RING (Tithis/Days)
    grid[3][3] = "Nanda"; grid[3][4] = "Bhadra"; grid[3][5] = "Jaya"
    grid[4][5] = "Rikta"; grid[5][5] = "Purna"; grid[5][4] = "Nanda"; grid[5][3] = "Bhadra"
    grid[4][3] = "Jaya"
    
    # CENTER
    grid[4][4] = "SBC" # Brahma Nabhi
    
    # --- PLANET OVERLAY ---
    
    # 1. Transit Planets (Approx Feb 2026) - Red/Bold
    current_transits = {
        "Sun": "Dhanishta", "Mars": "Mula", "Merc": "Shravana",
        "Jup": "Ardra", "Ven": "Dhanishta", "Sat": "UB",
        "Rahu": "Revati", "Ketu": "Chitra"
    }
    
    for planet, nak_key in current_transits.items():
        if nak_key in nak_coords: # Check strict key match
            r, c = nak_coords[nak_key]
            grid[r][c] += f"<br/><b>{planet} (T)</b>"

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
    main_nak = client_data.get('nakshatra', '').split(' (')[0]
    if main_nak:
        birth_planets['Mo'] = main_nak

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
            if r==4 and c==4: s = ps_white
            elif "(T)" in text: s = ps_bold
            elif "(B)" in text: s = ps_blue # If only Birth planet
            
            # Note: If cell has BOTH (T) and (B), Paragraph handles HTML tags mixed colors inline.
            # We just need a base style that allows markup.
            
            grid_flowable[r][c] = Paragraph(text, s)

    # Table & Styles
    sbc_table = Table(grid_flowable, colWidths=[0.7*inch]*9, rowHeights=[0.45*inch]*9)
    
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
        ('BACKGROUND', (4,4), (4,4), RL_ROYAL_BLUE),
    ]
    
    # Highlight User Moon (Background only)
    if user_cell_coords:
        c, r = user_cell_coords[1], user_cell_coords[0] 
        sbc_style.append(('BACKGROUND', (c,r), (c,r), colors.HexColor("#00E676"))) 
    
    sbc_table.setStyle(TableStyle(sbc_style))
    elements.append(sbc_table)
    
    # Legend
    legend_text = "<b>Legend:</b> <font color='maroon'><b>Planet (T)</b></font> = Transit | <font color='blue'><b>Planet (B)</b></font> = Birth Position | <font color='#00E676'><b>Green Box</b></font> = Your Moon"
    elements.append(Spacer(1, 0.1*inch))
    elements.append(Paragraph(legend_text, styles['SBC_BodyText']))
    elements.append(Spacer(1, 0.4*inch))
    
    # VEDHA ANALYSIS (NEW DETAILED SECTION)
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
    
    # Vedha Worksheet / Table
    elements.append(Paragraph("<b>📋 Personal Vedha Analysis Worksheet</b>", styles['SBC_SubSectionHeader']))
    
    # Logic to populate table based on user input (Simulated for Demo)
    u_nak = client_data.get('nakshatra', 'Unknown').split(' ')[0]
    u_rasi = client_data.get('rasi', 'Unknown').split(' ')[0]
    u_tithi = client_data.get('tithi', 'Unknown').split(' ')[0]
    
    # Mock Data for illustration of the new columns
    items = [
        # Element, Counterpart, Transit, Prediction, Category, Remedy
        [u_nak + " (Star)", "Swati (Frontal)", "Saturn (T)", "Delays in promotion; patience required.", "Career", "Light Sesame Oil Lamp on Sat"],
        [u_rasi + " (Sign)", "Mars/Leo", "Mars (T)", "Impulsive spending; avoid debt.", "Finance", "Donate Red Lentils on Tue"],
        [u_tithi + " (Day)", "Krishna 5", "None", "Flow is unobstructed; good vitality.", "Health", "Hydrate; Sun Salutations"],
        ["Alpha '" + (client_data.get('alphabet', 'A')) + "'", "Vowel E/Ai", "Rahu (T)", "Miscommunication in close bonds.", "Relationship", "Meditate on Durga Yantra"]
    ]
    
    # Table Header
    cols = ["Element / Factor", "Vedha Counterpart", "Active Transit", "Effect / Prediction", "Category Impact", "Suggested Remedy"]
    table_data = [cols] + items
    
    # Convert row items to Paragraphs for wrapping
    final_table_data = []
    for row in table_data:
        processed_row = []
        for cell in row:
            # Header styling vs Body styling
            if row == table_data[0]:
                processed_row.append(Paragraph(f"<b>{cell}</b>", styles['SBC_TableText']))
            else:
                processed_row.append(Paragraph(str(cell), styles['SBC_TableText']))
        final_table_data.append(processed_row)

    # 6 Columns
    v_table = Table(final_table_data, colWidths=[1.1*inch, 1.1*inch, 0.8*inch, 1.4*inch, 0.9*inch, 1.4*inch])
    v_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), RL_ROYAL_BLUE),     # Header BG
        ('TEXTCOLOR', (0,0), (-1,0), colors.white),      # Header Text
        ('ALIGN', (0,0), (-1,-1), 'LEFT'),
        ('VALIGN', (0,0), (-1,-1), 'TOP'),
        ('GRID', (0,0), (-1,-1), 0.5, colors.grey),
        ('PADDING', (0,0), (-1,-1), 6),
        ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.white, colors.HexColor("#F2F2F2")]),
    ]))
    
    elements.append(v_table)
    elements.append(Spacer(1, 0.3*inch))

    # LUCK FACTORS
    selected_areas = client_data.get('focus_areas', [])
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

    # REMEDIES (10 Points)
    elements.append(PageBreak())
    elements.append(Paragraph("🛡️ Remedies & Recommendations", styles['SBC_SectionHeader']))
    remedies = [
        "Mantra: Om Namah Shivaya (108 times daily).",
        "Gemstone: Yellow Sapphire (Consult required for weight/metal).",
        "Ritual: Light a ghee lamp on Thursdays.",
        "Donation: Donate yellow food items on Thursday.",
        "Color Therapy: Wear more shades of yellow and white.",
        "Direction: Meditate facing North-East.",
        "Fasting: avoid salt on Thursdays if heavy affliction seen.",
        "Yantra: Sri Yantra worship recommended.",
        "Deity: Lord Dakshinamurthy.",
        "Avoid: Black clothes on Saturdays.",
        "Caution: Careful while driving on Tuesdays.",
        "Wellness: Drink water stored in copper vessel."
    ]
    for r in remedies:
        elements.append(Paragraph(f"• {r}", styles['SBC_BodyText']))
        
    elements.append(Spacer(1, 0.5*inch))
    
    # SUMMARY (10 Points)
    elements.append(Paragraph("Summary & Closing Notes", styles['SBC_SectionHeader']))
    summary_pts = [
        "The current period is transformative for career.",
        "Financial stability is assured but requires discipline.",
        "Health is robust, minor checks needed.",
        "Relationships are entering a golden phase.",
        "Spiritual progress is highly indicated.",
        "Travel brings education and gain.",
        "Luck factors are 70% favorable overall.",
        "Vedha analysis suggests minor obstructions from Mars.",
        "Remedies suggested should be followed for 41 days.",
        "Next review recommended after 6 months."
    ]
    for pt in summary_pts:
       elements.append(Paragraph(f"{pt}", styles['SBC_BodyText']))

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

    # SIDEBAR: LOAD/DELETE PROFILES (Moved to Top for State Safety)
    with st.sidebar:
        st.header("📂 Profiles")
        profiles = load_profiles() 
        profile_names = list(profiles.keys())
        selected_profile = st.selectbox("Select Profile", ["-- New Profile --"] + profile_names)
        
        c1_side, c2_side = st.columns(2)
        if c1_side.button("Load"):
            if selected_profile != "-- New Profile --":
                data = profiles[selected_profile]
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
                
                # Load Dasha/Bhukti if exists
                st.session_state['input_dasha'] = data.get('dasha', 'Ketu')
                st.session_state['input_bhukti'] = data.get('bhukti', 'Ketu')
                
                st.session_state['input_tithi'] = data.get('tithi', TITHIS[0] if data.get('tithi') in TITHIS else TITHIS[0])
                st.session_state['input_alphabet'] = data.get('alphabet', '')
                st.session_state['input_focus'] = data.get('focus_areas', [])
                # st.rerun() # Not strictly needed if at top, but safer for refresh

        if c2_side.button("Delete"):
            if selected_profile != "-- New Profile --":
                delete_profile_from_disk(selected_profile)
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
        tob = st.time_input("TOB", key="input_tob", value=datetime.time(10,0))
    with c2:
        pob = st.text_input("Place", key="input_pob")
        gender = st.selectbox("Gender", ["Male", "Female", "Other"], key="input_gender")
        # valid_till is now automated (Calculated on Save/Gen)
        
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
        tithi = st.selectbox("Tithi", TITHIS, key="input_tithi")
        # Bhukti Input
        current_bhukti = st.selectbox("Current Bhukti", dasha_list, key="input_bhukti")
    
    alphabet = st.text_input("SBC Alphabet (First Letter/Sound of Name)", max_chars=1, 
                           help="Enter the first letter of your name (e.g., 'R' for Rajagopal). This is the 'Nama Akshara' used for the Chakra.",
                           key="input_alphabet").upper()
    
    # ADVANCED: BIRTH PLANETS INPUT (NEW)
    with st.expander("Advanced: Birth Planetary Positions (Optional)"):
        st.caption("Select Nakshatra for each planet to display on the chart in BLUE. Leave as '—' if unknown.")
        
        # Options: Dash + Full List of Nakshatras (Stripped of extra info)
        # NAKSHATRAS list has "Ashwini (Aries)", so we want clean names if possible, but using full list is safer for matching.
        
        col_p1, col_p2 = st.columns(2)
        nak_options = ["—"] + NAKSHATRAS
        
        with col_p1:
            sun_nak = st.selectbox("Sun (Su)", nak_options, key="bp_sun")
            mars_nak = st.selectbox("Mars (Ma)", nak_options, key="bp_mars")
            merc_nak = st.selectbox("Mercury (Me)", nak_options, key="bp_merc")
            jup_nak = st.selectbox("Jupiter (Ju)", nak_options, key="bp_jup")
        
        with col_p2:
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
            data = {"name": name, "dob": dob, "tob": tob, "pob": pob, "gender": gender,
                    "nakshatra": nakshatra, "pada": pada, "rasi": rasi, "tithi": tithi,
                    "dasha": current_dasha, "bhukti": current_bhukti,
                    "alphabet": safe_alphabet, "focus_areas": focus_areas, "valid_till": auto_valid_till}
            save_profile_to_disk(name, data)
            st.success(f"Saved Profile: {name}")
        else:
            st.error("⚠️ Please enter a 'Name' to save the profile.")
        
    if gen:
        missing_fields = []
        if not name: missing_fields.append("Name")
        if not pob: missing_fields.append("Place of Birth")
        # Validation allows auto-filled alphabet
        
        if not missing_fields:
            data = {"name": name, "dob": dob, "tob": tob, "pob": pob, "gender": gender,
                "nakshatra": nakshatra, "pada": pada, "rasi": rasi, "tithi": tithi,
                "dasha": current_dasha, "bhukti": current_bhukti,
                "alphabet": safe_alphabet, "focus_areas": focus_areas, "valid_till": auto_valid_till}
            with st.spinner("Generating Premium Report..."):
                pdf = create_pdf(data)
            st.success("✅ Report Generated Successfully!")
            st.download_button("📥 Download PDF Report", pdf, f"SBC_{name.replace(' ', '_')}.pdf", "application/pdf")
        else:
            st.error(f"⚠️ Missing required fields: {', '.join(missing_fields)}")
            
if __name__ == "__main__":
    main()
