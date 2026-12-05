"""
All the custom look-and-feel of the website is kept in this one file.

Why one file?
So that changing a colour or a spacing is done in a single place, and every
page looks the same. Pages only need to call `apply_style()` once at the top.
"""

import streamlit as st

# ===========================================================================
# EVERY COLOUR ON THE WEBSITE IS IN THIS ONE BLOCK.
#
# Nothing below this block contains a colour of its own, so this is the only
# place you ever need to edit. Each line says exactly what it paints.
#
# Rule of thumb for any box: a DARK background needs light text, a PALE
# background needs dark text. Otherwise the words disappear.
# ===========================================================================

# --- The brand -------------------------------------------------------------
BLUE = "#1a56db"        # buttons, links, the step numbers
DARK_BLUE = "#15317e"   # headings, and the dark end of the hero banner
GOLD = "#f0b429"        # the word "Cambodia" in the hero headline

# --- Text ------------------------------------------------------------------
WHITE = "#ffffff"       # text on top of anything dark; card backgrounds
GREY_TEXT = "#5b6779"   # section subtitles and the footer
HERO_TEXT = "#dbe5ff"   # the pale blue sentence under the hero headline

# --- Backgrounds and lines -------------------------------------------------
LIGHT_BG = "#f5f7fb"    # page background behind the cards
CARD_BG = WHITE         # inside of every bordered card
BORDER = "#e3e8f0"      # card borders and the line above the footer

# --- Shadows and see-through colours ---------------------------------------
# A see-through colour needs its red/green/blue numbers, not a "#" value,
# because CSS writes it as rgba(red, green, blue, how-solid).
# These two are the same colours as DARK_BLUE and WHITE above.
DARK_BLUE_RGB = "21, 49, 126"   # DARK_BLUE, used for the shade over the hero photo
WHITE_RGB = "255, 255, 255"     # WHITE, used for the name button on the hero
CARD_SHADOW = "rgba(20, 40, 80, 0.06)"    # soft shadow under every card
BUTTON_SHADOW = "rgba(0, 0, 0, 0.25)"     # shadow under the hero name button

# --- The "Welcome back" box (Home and Find My University) ------------------
# Streamlit's st.success() is green by default. These three repaint it.
# The values below are Streamlit's own green, so it looks normal.
WELCOME_BG = "#eafaf1"      # pale green background
WELCOME_BORDER = "#8fd9b6"  # the line around it
WELCOME_TEXT = "#177233"    # the words and the tick icon


# The CSS below is plain web styling. Streamlit lets us inject it as HTML.
CUSTOM_CSS = f"""
<style>
/* ---------- 1. Hide the parts of Streamlit we do not need ---------- */
/* NOTE: we do NOT hide the whole header, because the top navigation
   menu lives inside it. We only hide the menu button and the footer. */
[data-testid="stMainMenu"] {{ visibility: hidden; }}
[data-testid="stAppDeployButton"] {{ display: none; }}
[data-testid="stStatusWidget"] {{ display: none; }}
footer {{ visibility: hidden; height: 0; }}

/* ---------- 2. Page spacing ---------- */
.block-container {{
    padding-top: 2rem;
    padding-bottom: 3rem;
    max-width: 1150px;
}}

/* ---------- 3. The hero (big blue banner at the top of Home) ---------- */
.hero {{
    background: linear-gradient(135deg, {DARK_BLUE} 0%, {BLUE} 100%);
    color: {WHITE};
    border-radius: 18px;
    padding: 46px 40px 40px 40px;
    margin-bottom: 26px;
}}
.hero h1 {{
    color: {WHITE};
    font-size: 2.5rem;
    line-height: 1.15;
    margin: 0 0 12px 0;
    font-weight: 700;
}}
.hero p {{
    color: {HERO_TEXT};
    font-size: 1.08rem;
    margin: 0;
    max-width: 640px;
}}
.hero .accent {{ color: {GOLD}; }}

/* The Home hero with changing university photos behind the text.
   The photos and their timing are set in app.py (HERO_SLIDES). */
.hero.hero-photo {{
    position: relative;
    overflow: hidden;
    min-height: 300px;
    padding-bottom: 70px;          /* room for the university name button */
    background: {DARK_BLUE};       /* shown for a moment before a photo loads */
}}
.hero-slide {{
    position: absolute;
    inset: 0;
    background-size: cover;
    background-position: center;
    opacity: 0;
}}
/* Dark blue shade over the photo so the white text stays easy to read. */
.hero-shade {{
    position: absolute;
    inset: 0;
    background: linear-gradient(100deg,
        rgba({DARK_BLUE_RGB}, 0.85) 0%,
        rgba({DARK_BLUE_RGB}, 0.55) 45%,
        rgba({DARK_BLUE_RGB}, 0.05) 100%);
}}
.hero-text {{ position: relative; }}

/* The box around the hero, so the name buttons can sit on top of it. */
.st-key-hero_box {{ position: relative; gap: 0; }}
/* Each name button: bottom right corner of the hero. */
[class*="st-key-hero_link_"] {{
    position: absolute;
    right: 22px;
    bottom: 48px;                  /* the hero has a 26px bottom margin */
    width: auto !important;
    opacity: 0;
    z-index: 2;
}}
[class*="st-key-hero_link_"] button {{
    background: rgba({WHITE_RGB}, 0.92);
    color: {DARK_BLUE};
    border: none;
    border-radius: 999px;
    padding: 6px 16px;
    font-weight: 600;
    box-shadow: 0 2px 10px {BUTTON_SHADOW};
}}
[class*="st-key-hero_link_"] button:hover {{
    background: {GOLD};
    color: {DARK_BLUE};
}}
/* People who ask their device for less motion get the first photo only. */
@media (prefers-reduced-motion: reduce) {{
    .hero-slide, [class*="st-key-hero_link_"] {{ animation: none !important; }}
    .hero-slide-0, .st-key-hero_link_0 {{ opacity: 1; visibility: visible; }}
}}

/* ---------- The "Welcome back" box ----------
   st.success() is green by default. The message is wrapped in a container
   with key="welcome_back" (see utils/forms.py), which Streamlit turns into
   the class .st-key-welcome_back, and that is what we repaint here.

   Two things make this fiddly, and both rules below are needed:
   1. The green background is NOT on the outer stAlert box - it sits on the
      stAlertContainer inside it. Painting only the outer box leaves the
      green showing, so we paint both.
   2. The text and the tick icon are coloured on the elements inside, which
      is why the second rule uses "*" to reach all of them.
   "!important" is needed because Streamlit's own stylesheet is more
   specific than ours. */
.st-key-welcome_back [data-testid="stAlert"],
.st-key-welcome_back [data-testid="stAlertContainer"] {{
    background-color: {WELCOME_BG} !important;
    border-radius: 8px;
}}
.st-key-welcome_back [data-testid="stAlert"] {{
    border: 1px solid {WELCOME_BORDER};
}}
.st-key-welcome_back [data-testid="stAlert"] * {{
    color: {WELCOME_TEXT} !important;
}}

/* ---------- 4. Section titles ---------- */

.section-title {{
    font-size: 1.45rem;
    font-weight: 700;
    color: {DARK_BLUE};
    margin: 30px 0 6px 0;
}}
.section-subtitle {{
    color: {GREY_TEXT};
    margin: 0 0 14px 0;
    font-size: 0.97rem;
}}

/* ---------- 5. Cards (Streamlit containers with border=True) ---------- */
[data-testid="stVerticalBlockBorderWrapper"] {{
    border-radius: 14px;
    border: 1px solid {BORDER};
    background: {CARD_BG};
    box-shadow: 0 1px 3px {CARD_SHADOW};
}}
.card-icon {{ font-size: 2rem; line-height: 1; }}
.card-title {{
    font-size: 1.18rem;
    font-weight: 700;
    color: {DARK_BLUE};
    margin: 8px 0 4px 0;
}}
.card-text {{
    color: {GREY_TEXT};
    font-size: 0.95rem;
    min-height: 62px;
    margin-bottom: 8px;
}}

/* ---------- 6. Buttons ---------- */
.stButton > button {{
    border-radius: 9px;
    font-weight: 600;
    padding: 0.5rem 1rem;
}}

/* A "tertiary" button is used for a university name, so it should look
   like a clickable title, not like a box. */
.stButton > button[kind="tertiary"] {{
    font-size: 1.18rem;
    font-weight: 700;
    color: {DARK_BLUE};
    padding: 0 0 2px 0;
    text-align: left;
}}
.stButton > button[kind="tertiary"]:hover {{
    color: {BLUE};
    text-decoration: underline;
}}

/* Show a hand cursor on table rows, because clicking one opens a page. */
[data-testid="stDataFrame"] div[role="row"] {{ cursor: pointer; }}

/* ---------- 7. "How it works" steps ---------- */
.step-number {{
    display: inline-flex;
    align-items: center;
    justify-content: center;
    width: 34px; height: 34px;
    border-radius: 50%;
    background: {BLUE};
    color: {WHITE};
    font-weight: 700;
    margin-bottom: 8px;
}}

/* ---------- 8. Footer ---------- */
.site-footer {{
    margin-top: 42px;
    padding-top: 20px;
    border-top: 1px solid {BORDER};
    color: {GREY_TEXT};
    font-size: 0.87rem;
    line-height: 1.6;
}}
.site-footer strong {{ color: {DARK_BLUE}; }}

/* ---------- 9. Phone-sized screens ---------- */
@media (max-width: 640px) {{
    .hero {{ padding: 28px 20px; }}
    .hero.hero-photo {{ min-height: 260px; padding-bottom: 80px; }}
    .hero h1 {{ font-size: 1.75rem; }}
    [class*="st-key-hero_link_"] {{ right: 12px; left: 12px; bottom: 40px; }}
    .block-container {{ padding-left: 1rem; padding-right: 1rem; }}
    .card-text {{ min-height: 0; }}
}}
</style>
"""


# ---------------------------------------------------------------------------
# The four functions every page is allowed to call.
#
# They exist so no page ever writes raw HTML of its own: a page asks for "a
# section title" and gets the same one everywhere. Change the look here and
# the whole site changes together.
#
# unsafe_allow_html=True is needed because Streamlit escapes HTML by default.
# It is safe here only because every string below is written by us - never
# text typed in by a visitor.
# ---------------------------------------------------------------------------

def apply_style():
    """Add the custom CSS to the page. Call this once at the top of every page."""
    # main() in app.py calls this once, before any page is drawn.
    st.markdown(CUSTOM_CSS, unsafe_allow_html=True)


def section_title(title: str, subtitle: str = ""):
    """Show a consistent section heading, with an optional grey line under it."""
    st.markdown(f'<div class="section-title">{title}</div>', unsafe_allow_html=True)
    if subtitle:
        st.markdown(f'<div class="section-subtitle">{subtitle}</div>', unsafe_allow_html=True)


def card_header(icon: str, title: str, text: str):
    """Show the icon + title + description part of a card."""
    st.markdown(
        f'<div class="card-icon">{icon}</div>'
        f'<div class="card-title">{title}</div>'
        f'<div class="card-text">{text}</div>',
        unsafe_allow_html=True,
    )


def site_footer():
    """
    The same footer on every page.

    It names our data sources and warns the visitor to confirm details with
    the university. Keeping it in one function means the warning cannot go
    missing from a page by accident - every page ends by calling this.
    """
    st.markdown(
        """
        <div class="site-footer">
        <strong>Data sources:</strong> Public university information comes from the
        Ministry of Education, Youth and Sport (MOEYS), Cambodia -
        document <em>MOEYS_KH__15.08.2017.pdf</em>, file last updated 02/07/2018.
        Detailed majors and fees were collected by our team (see the About page). Private universities have not been added yet.<br><br>
        <strong>Please note:</strong> this information may be out of date. Always
        confirm majors, fees and admission requirements directly with the
        university before you apply.<br><br>
        Cambodia University Recommendation - student project for
        <em>Web Application Development for Data Science</em>,
        Year 3 Data Science, Royal University of Phnom Penh.
        </div>
        """,
        unsafe_allow_html=True,
    )
