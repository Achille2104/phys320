"""Turn an on-screen caption (full of symbols) into text a TTS voice can read naturally.

Rule-based first pass; anything that still sounds wrong is fixed by hand in overrides.json
(keyed by the caption id, see extract.py)."""
import re

NUM = {0: "zero", 1: "one", 2: "two", 3: "three", 4: "four", 5: "five", 6: "six", 7: "seven", 8: "eight",
       9: "nine", 10: "ten", 11: "eleven", 12: "twelve", 13: "thirteen", 14: "fourteen", 15: "fifteen",
       16: "sixteen", 17: "seventeen", 18: "eighteen", 19: "nineteen", 20: "twenty", 30: "thirty", 33: "thirty-three",
       53: "fifty-three", 44: "forty-four", 45: "forty-five", 57: "fifty-seven"}
SUP = str.maketrans("⁰¹²³⁴⁵⁶⁷⁸⁹⁻", "0123456789-")
SUPC = "⁰¹²³⁴⁵⁶⁷⁸⁹⁻"
FRAC = {"1/3": "one third", "-1/3": "minus one third", "−1/3": "minus one third", "5/3": "five thirds",
        "4/3": "four thirds", "2/3": "two thirds", "3/2": "three halves", "1/2": "one half", "1−α": "one minus alpha"}


def n2w(s):
    s = s.replace("−", "-")
    neg = s.startswith("-")
    v = int(s.lstrip("-"))
    w = NUM.get(v, str(v))
    return ("minus " if neg else "") + w


def power_word(e):
    e = e.replace("−", "-")
    if e == "2":
        return "squared"
    if e == "3":
        return "cubed"
    return "to the " + n2w(e) if not e.startswith("-") else "to the minus " + n2w(e[1:])


def spoken(t):
    s = t
    # ---- whole-phrase replacements (before symbol handling) -----------------
    rep = [
        ("g cm⁻³", " grams per cubic centimetre"), ("cm⁻³", " per cubic centimetre"),
        ("erg/s", " ergs per second"), ("km/s", " kilometres per second"), ("erg s⁻¹", " ergs per second"),
        ("C/O", "carbon-oxygen"), ("O/Ne", "oxygen-neon"), ("dE/dt", "d E by d t"),
        ("H→He", "hydrogen to helium"), ("H → He", "hydrogen to helium"),
        ("e.g.", "for example"), ("i.e.", "that is"), ("etc.", "and so on"), ("vs.", "versus"), (" vs ", " versus "),
        ("ℓ", "ell"), ("Ṗ", "P-dot"), ("Ṁ", "M-dot"), ("m̈", "m double-dot"), ("⊥", " perpendicular"),
        ("½", "^(1/2)"), ("⅓", "one third"), ("⅖", "two fifths"), ("√", "the square root of "),
        ("≳", "at least about"), ("≲", "at most about"), ("≤", "at most"), ("≫", "much greater than"),
        ("↔", "and"), ("②", "two"), ("∫", "integral of"),
    ]
    for a, b in rep:
        s = s.replace(a, b)
    # solar units
    s = re.sub(r"M/M☉", "M over M-sun", s)
    s = re.sub(r"L/L☉", "L over L-sun", s)
    s = re.sub(r"(\b1(?:\.0)?)\s*M☉", r"\1 solar mass", s)
    s = re.sub(r"(\d)\s*M☉", r"\1 solar masses", s)
    s = re.sub(r"(\d)\s*L☉", r"\1 solar luminosities", s)
    s = s.replace("M☉", "solar masses").replace("L☉", "solar luminosities").replace("R☉", "solar radii")
    # powers of ten: a×10ⁿ, 10ⁿ
    s = re.sub(r"(\d+(?:\.\d+)?)\s*×\s*10([" + SUPC + r"]+)", lambda m: f"{m.group(1)} times ten to the {n2w(m.group(2).translate(SUP))}", s)
    s = re.sub(r"\b10([" + SUPC + r"]+)", lambda m: f"ten to the {n2w(m.group(1).translate(SUP))}", s)
    # x^(a/b) and x^a
    s = re.sub(r"\^\(([^)]+)\)", lambda m: " to the " + FRAC.get(m.group(1), m.group(1).replace("/", " over ")), s)
    s = re.sub(r"\^([−\-]?\d+(?:\.\d+)?)", lambda m: " to the " + m.group(1).replace("−", "minus ").replace("-", "minus "), s)
    s = re.sub(r"\^α", " to the alpha", s)
    # superscripts on symbols
    s = re.sub(r"([A-Za-zα-ωℓ)])([" + SUPC + r"]+)", lambda m: f"{m.group(1)} {power_word(m.group(2).translate(SUP))}", s)
    # subscripts
    subs = {"r_s": "r-s", "v_esc": "v-escape", "P_min": "P-min", "P_rad": "P-rad", "P_e": "P-e", "P_c": "P-c",
            "m_e": "m-e", "m_p": "m-p", "m_n": "m-n", "n_e": "n-e", "p_F": "p-F", "ρ_q": "rho-q", "λ_e": "lambda-e",
            "λ_p": "lambda-p", "M_Ch": "M-Chandrasekhar", "L_Edd": "L-Eddington", "τ_MS": "tau-MS"}
    for a, b in subs.items():
        s = s.replace(a, b)
    s = s.replace("₀", "-zero").replace("₁", "-one")
    # operators
    s = re.sub(r"(\d)\s*×(?=[\s,.)]|$)", r"\1 times", s)          # "10×"
    s = s.replace("×", " times ")
    s = s.replace("∝", " proportional to ").replace("≈", " approximately ").replace("=", " equals ")
    s = s.replace("→", ", to ").replace(" < ", " less than ").replace(" > ", " greater than ")
    s = re.sub(r"~\s*(?=[\d(a-z])", "about ", s).replace("~", "roughly")
    s = re.sub(r"(\d)\s*[–-]\s*(\d)", r"\1 to \2", s)
    s = s.replace("—", ", ").replace("–", ", ").replace("−", "minus ")
    # division
    s = re.sub(r"(?<=[\w)²³])\s*/\s*(?=[\w(])", " over ", s)
    # greek
    for a, b in {"α": "alpha", "λ": "lambda", "τ": "tau", "ρ": "rho", "π": "pi", "σ": "sigma", "η": "eta",
                 "ω": "omega", "γ": "gamma", "ν": "nu", "Δ": "delta"}.items():
        s = s.replace(a, f" {b} ")
    # units & abbreviations
    s = re.sub(r"(\d)\s*%", r"\1 percent", s)
    s = re.sub(r"(\d)\s*yr\b", r"\1 years", s).replace(" yr", " years")
    s = re.sub(r"(\d)\s*Myr\b", r"\1 million years", s)
    s = re.sub(r"(\d)\s*km\b", r"\1 kilometres", s)
    s = re.sub(r"(\d)\s*cm\b", r"\1 centimetres", s)
    s = re.sub(r"(\d)\s*ms\b", r"\1 milliseconds", s)
    s = re.sub(r"(\d)\s*K\b", r"\1 kelvin", s)
    s = re.sub(r"(\d)\s*G\b", r"\1 gauss", s)
    s = re.sub(r"(\d)\s*s\b", r"\1 seconds", s)
    s = re.sub(r"(\d)\s*erg\b", r"\1 ergs", s)
    s = re.sub(r"(\d)\s*MeV\b", r"\1 M-e-V", s)
    s = re.sub(r"\bMS\b", "main sequence", s)
    s = re.sub(r"\bHR\b", "H-R", s)
    s = re.sub(r"\bAGB\b", "A-G-B", s)
    s = re.sub(r"\bWDs?\b", "white dwarf", s)
    s = re.sub(r"\bNS\b", "neutron star", s)
    s = re.sub(r"\bBH\b", "black hole", s)
    s = re.sub(r"\bSN\b", "supernova", s)
    s = re.sub(r"\bAD\b", "A-D", s)
    # tidy
    s = re.sub(r"\(\s*", "(", s)
    s = re.sub(r"\s+([,.;:!?)])", r"\1", s)
    s = re.sub(r",\s*,", ",", s)
    s = re.sub(r"\s{2,}", " ", s).strip()
    s = s.replace("(", ", ").replace(")", ",")
    s = re.sub(r",\s*([.,;:!?])", r"\1", s)
    s = re.sub(r"\s+,", ",", s)
    s = re.sub(r"\s{2,}", " ", s)
    return s.strip(" ,")


if __name__ == "__main__":
    import json, os, sys
    here = os.path.dirname(os.path.abspath(__file__))
    items = json.load(open(os.path.join(here, "captions.json")))
    for it in items:
        if it["kind"] == "section":
            continue
        print(f"[{it['id']}] {it['scene']}:{it['line']}\n  {spoken(it['text'])}\n")
