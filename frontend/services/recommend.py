"""
The ranking: turn the visitor's form answers into an ordered list of matches.

IMPORTANT FOR THE PROJECT
-------------------------
Everything in this file is plain Python. There is no Streamlit here, and no
file is opened. The one public function takes the answers and the data as
arguments and returns a list, so:

  * it can be tested on its own, without starting a web server,
  * it can move to a FastAPI endpoint later without a single change.

The page is responsible for fetching the data (through services/data.py) and
handing it in. This file only decides the order.

How a university is scored
--------------------------
First we remove the ones that cannot work for the student at all:
  - the wrong type of university (unless they said "Either")
  - the wrong province        (unless they said "Any province")

Everything left gets points, and the list is sorted by points:
  - the major they want            +50
  - a yearly fee inside the budget +30
  - the province they asked for    +20

Rule we never break: MISSING DATA NEVER REMOVES A UNIVERSITY. We have no fee
for 18 of the 29 real universities. Those still appear - they simply do not
earn the budget points, and the reason text tells the student to ask.
A missing fee is not the same as a fee that is too high.
"""

from __future__ import annotations

# ---------------------------------------------------------------------------
# The points. Change them here only.
# ---------------------------------------------------------------------------
# The major matters most: it is the thing a student cannot compromise on.
POINTS_MAJOR = 50
# Money comes next: a university they cannot afford is not a real option.
POINTS_BUDGET = 30
# Province last: travelling further is inconvenient, not impossible.
POINTS_PROVINCE = 20

# The two "no preference" answers used by the form (utils/validation.py).
ANY_PROVINCE = "Any province"
NOT_SURE = "Not sure yet"
EITHER_TYPE = "Either"

# The highest score a university can reach, used to show a percentage.
MAX_POINTS = POINTS_MAJOR + POINTS_BUDGET + POINTS_PROVINCE


# ---------------------------------------------------------------------------
# Small helpers - one question each
# ---------------------------------------------------------------------------

def _wants_this_type(profile: dict, university: dict) -> bool:
    """False only when the student asked for a type this university is not."""
    chosen = profile.get("uni_type") or EITHER_TYPE
    if chosen == EITHER_TYPE:
        return True
    return university.get("type") == chosen


def _wants_this_province(profile: dict, university: dict) -> bool:
    """False only when the student named a province and this is not it."""
    chosen = profile.get("province") or ANY_PROVINCE
    if chosen == ANY_PROVINCE:
        return True
    return university.get("province") == chosen


def _words(text: str) -> set:
    """
    Turn a major name into a set of plain words.

    'Bachelor of Law - National' -> {'bachelor', 'of', 'law', 'national'}

    Every character that is not a letter becomes a space, so brackets,
    hyphens and '&' cannot stop two names from matching. A final 's' is
    dropped from each word so 'Laws' and 'Law' count as the same word.
    """
    letters_only = "".join(c.lower() if c.isalpha() else " " for c in str(text))
    words = set()
    for word in letters_only.split():
        words.add(word[:-1] if word.endswith("s") and len(word) > 3 else word)
    return words


# Words that say nothing about the subject, so they are ignored when two
# major names are compared.
FILLER_WORDS = {"bachelor", "master", "of", "and", "in", "the", "degree",
                "program", "programme", "national", "international"}


def _same_major(wanted: str, offered: str) -> bool:
    """
    Do these two major names mean the same subject?

    We cannot compare them letter for letter, because our two data sources
    name things differently. The Ministry file says 'Law'; the detail CSVs
    collected from the universities say 'Bachelor of Law - National'.

    So we compare the meaningful words instead: it is a match when one name's
    words are all contained in the other's.
    """
    wanted_words = _words(wanted) - FILLER_WORDS
    offered_words = _words(offered) - FILLER_WORDS
    if not wanted_words or not offered_words:
        return False
    return wanted_words <= offered_words or offered_words <= wanted_words


def _offers_major(profile: dict, university: dict) -> bool:
    """
    True when this university teaches the major the student asked for.

    "Not sure yet" means the student has no preference, so nothing can match
    and no points are given.
    """
    wanted = (profile.get("major") or NOT_SURE).strip()
    if wanted.lower() == NOT_SURE.lower():
        return False
    return any(_same_major(wanted, m) for m in university.get("majors", []))


def _fee_fits_budget(profile: dict, university: dict):
    """
    Does the yearly fee fit what the student can pay?

    Returns True, False, or None when we simply do not know the fee.
    None is NOT a failure - see the rule at the top of this file.
    """
    if profile.get("no_budget_limit"):
        return True            # any fee is acceptable

    budget = profile.get("budget")
    if budget is None:
        return True            # no budget given, so nothing to fail

    low = university.get("fee_low")
    if low is None:
        return None            # fee not published - we do not know

    # The lowest fee is what decides: a university is affordable if ANY of
    # its courses fits the budget, even when its dearest course does not.
    return float(low) <= float(budget)


# ---------------------------------------------------------------------------
# The one public function
# ---------------------------------------------------------------------------

def rank_universities(profile: dict, universities: list) -> list:
    """
    Score and order the universities for one student.

    profile      - the answers from the form (see utils/forms.py)
    universities - a list of dictionaries. Each one needs:
                   id, name, type, province, majors (a list),
                   fee_low and fee_high (a number, or None when not published)

    Returns a list of dictionaries, best match first:
        {"university": <the dictionary passed in>,
         "score": 80, "percent": 80, "reasons": ["...", "..."]}

    An empty list means nothing survived the filters.
    """
    results = []

    for university in universities:
        # --- Step 1: the two things that rule a university out ------------
        if not _wants_this_type(profile, university):
            continue
        if not _wants_this_province(profile, university):
            continue

        # --- Step 2: add up the points, collecting a reason for each ------
        score = 0
        reasons = []

        if _offers_major(profile, university):
            score += POINTS_MAJOR
            reasons.append(f"Teaches {profile['major']}")

        fits = _fee_fits_budget(profile, university)
        if fits is True:
            score += POINTS_BUDGET
            if profile.get("no_budget_limit") or profile.get("budget") is None:
                reasons.append("You set no budget limit")
            else:
                reasons.append(f"Fees start within your ${int(profile['budget']):,} budget")
        elif fits is False:
            reasons.append("Fees are above your budget")
        else:
            # fits is None: we have no fee for this university.
            reasons.append("Fee not published - ask the university")

        if _wants_this_province(profile, university) and profile.get("province") != ANY_PROVINCE:
            score += POINTS_PROVINCE
            reasons.append(f"In {university['province']}")

        # A university that matched nothing still deserves one honest line.
        if not reasons:
            reasons.append("Matches the type of university you chose")

        results.append(
            {
                "university": university,
                "score": score,
                "percent": round(score / MAX_POINTS * 100),
                "reasons": reasons,
            }
        )

    # --- Step 3: best first. Equal scores are ordered by name, so the list
    # never jumps around between two runs with the same answers.
    results.sort(key=lambda row: (-row["score"], row["university"]["name"]))
    return results


def explain_scoring() -> list:
    """
    The scoring rules in plain words, so a page can show the student how the
    order was decided. Keeping this next to the points means the explanation
    can never drift away from the code.
    """
    return [
        f"Teaches the major you asked for: +{POINTS_MAJOR}",
        f"Fees start inside your budget: +{POINTS_BUDGET}",
        f"In the province you asked for: +{POINTS_PROVINCE}",
        "A university with no published fee is still shown, and never counted as too expensive.",
    ]
