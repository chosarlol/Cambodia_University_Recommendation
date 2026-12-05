"""
Results page - the ranked list of universities.

The scoring itself is NOT in this file. It lives in services/recommend.py as
a pure Python function, so it can move to a FastAPI backend later. This page
only does three things:

  1. read the answers the form saved in st.session_state,
  2. fetch the data and hand it to the ranking,
  3. draw the ordered list, with the reasons for each match.
"""

import streamlit as st

from services import data, recommend
from utils import state, style, validation

st.title("📋 Your results")

# Everything on this page comes from the answers the visitor gave in the form.
# They were saved into st.session_state by utils/forms.py.
profile = state.get_profile()

# --- Nobody has filled in the form yet ------------------------------------
# st.stop() below ends the script here, so the rest of the page never runs
# and we do not have to indent everything that follows inside an "else".
if not profile:
    st.info("You have not told us what you are looking for yet.")
    st.write("Fill in the short form and your ranked list will appear here.")
    if st.button("Go to the form", type="primary"):
        st.switch_page("pages/recommend.py")
    style.site_footer()
    st.stop()

# --- Friendly summary of what the visitor asked for -----------------------
# The name is optional in the form, so we greet by name only when we have one.
greeting = f"Here are your matches, {profile['name']}." if profile.get("name") else "Here are your matches."
st.subheader(greeting)
st.markdown(f"You are looking for {validation.describe_profile(profile)}.")

col_edit, col_clear = st.columns([1, 3])
with col_edit:
    if st.button("✏️ Change my answers"):
        st.switch_page("pages/recommend.py")

st.divider()


# --- Hand the data to the ranking -----------------------------------------
def build_university_list() -> list:
    """
    Turn the data table into the plain list of dictionaries that
    services/recommend.py expects.

    The ranking must stay a pure function, so it never reads a file and never
    calls services/data.py. This page fetches everything and passes it in.
    """
    table = data.load_universities()

    plain = []
    for _, row in table.iterrows():
        low, high = data.get_tuition_range(row["id"])
        plain.append(
            {
                "id": row["id"],
                "name": row["name"],
                "type": row["type"],
                "province": row["province"],
                "majors": row["majors"],
                "fee_low": low,
                "fee_high": high,
                "is_sample": row["is_sample"],
            }
        )
    return plain


ranked = recommend.rank_universities(profile, build_university_list())

# --- Nothing survived the filters -----------------------------------------
if not ranked:
    st.error("No university matches all of your choices.")
    st.write(
        "Try choosing **Either** for the type, **Any province**, or "
        "**Not sure yet** for the major."
    )
    style.site_footer()
    st.stop()

# --- The ranked list -------------------------------------------------------
st.markdown(f"**{len(ranked)}** universities match, best first.")

with st.expander("How is this order decided?"):
    for line in recommend.explain_scoring():
        st.write(f"- {line}")

for position, result in enumerate(ranked, start=1):
    university = result["university"]
    uni_id = university["id"]

    with st.container(border=True):
        col_text, col_score = st.columns([4, 1], vertical_alignment="center")

        with col_text:
            # Clicking the name opens that university's own page.
            if st.button(f"{position}. {university['name']}",
                         key=f"res_open_{uni_id}", type="tertiary"):
                state.open_university(uni_id)
                st.switch_page("pages/detail.py")

            st.caption(
                f"{university['type']} · {university['province']} · "
                f"{data.format_tuition_markdown(uni_id)}"
            )

            # The reasons are what turn a number into an explanation.
            for reason in result["reasons"]:
                st.write(f"✓ {reason}")

        with col_score:
            st.metric("Match", f"{result['percent']}%")
            saved = state.is_favorite(uni_id)
            if st.button("★ Saved" if saved else "☆ Favorite",
                         key=f"res_fav_{uni_id}", width="stretch"):
                state.toggle_favorite(uni_id)
                st.rerun()

style.site_footer()
