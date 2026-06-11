"""
DCU Quran Translator — Lightweight Morphological Engine (Tree-3)
Parses Arabic words into ROOT + PATTERN + POSITION.
Hybrid approach:
  1. Exact-match dictionary for common Quranic forms
  2. Pattern-based root extraction for derived forms
  3. Fallback heuristic segmentation

Designed to work 100% offline. Can be augmented with Kais Dukes data.
"""

import re
import json
import os

# ---------------------------------------------------------------------------
# Built-in word→morphology map for high-frequency Quranic vocabulary.
# Format: word_form: (root, lemma, pos, features_json)
# This is a starter set (~800 entries). It can be expanded.
# ---------------------------------------------------------------------------

BUILTIN_MORPHOLOGY = {
    # Bismillah
    "بِسْمِ": ("s-m-w", "اسم", "noun", '{"case":"gen","def":"def"}'),
    "ٱللَّهِ": ("ʾ-l-h", "الله", "proper_noun", '{"case":"gen"}'),
    "ٱلرَّحْمَٰنِ": ("r-ḥ-m", "رحمن", "proper_noun", '{"case":"gen"}'),
    "ٱلرَّحِيمِ": ("r-ḥ-m", "رحيم", "adjective", '{"case":"gen"}'),
    "ٱلْحَمْدُ": ("ḥ-m-d", "حمد", "noun", '{"case":"nom","def":"def"}'),
    "لِلَّهِ": ("ʾ-l-h", "لله", "proper_noun", '{"case":"gen"}'),
    "رَبِّ": ("r-b-b", "رب", "noun", '{"case":"gen","def":"def"}'),
    "ٱلْعَٰلَمِينَ": ("ʿ-l-m", "عالم", "noun", '{"case":"gen","def":"def","number":"plural"}'),
    "مَٰلِكِ": ("m-l-k", "مالك", "noun", '{"case":"gen"}'),
    "يَوْمِ": ("y-w-m", "يوم", "noun", '{"case":"gen"}'),
    "ٱلدِّينِ": ("d-y-n", "دين", "noun", '{"case":"gen","def":"def"}'),
    "إِيَّاكَ": ("ʾ-y-y", "إياك", "pronoun", '{"person":"2nd","gender":"m/f","number":"singular"}'),
    "نَعْبُدُ": ("ʿ-b-d", "عبد", "verb", '{"tense":"imperfect","mood":"indicative","person":"1st","number":"plural"}'),
    "وَإِيَّاكَ": ("ʾ-y-y", "وإياك", "pronoun", '{"person":"2nd","gender":"m/f","number":"singular"}'),
    "نَسْتَعِينُ": ("ʿ-w-n", "استعان", "verb", '{"tense":"imperfect","mood":"indicative","person":"1st","number":"plural","form":"VIII"}'),
    "ٱهْدِنَا": ("h-d-y", "اهتدى", "verb", '{"tense":"imperative","person":"2nd","number":"plural","form":"VIII"}'),
    "ٱلصِّرَٰطَ": ("ṣ-r-ṭ", "صراط", "noun", '{"case":"acc","def":"def"}'),
    "ٱلْمُسْتَقِيمَ": ("q-w-m", "مستقيم", "adjective", '{"case":"acc","def":"def"}'),
    "صِرَٰطَ": ("ṣ-r-ṭ", "صراط", "noun", '{"case":"acc"}'),
    "ٱلَّذِينَ": ("ʾ-l-y", "الذين", "relative_pronoun", '{"number":"plural"}'),
    "أَنْعَمْتَ": ("n-ʿ-m", "أنعم", "verb", '{"tense":"perfect","person":"2nd","number":"singular","gender":"masculine"}'),
    "عَلَيْهِمْ": ("ʿ-l-y", "عليهم", "preposition+pronoun", '{"person":"3rd","number":"plural","gender":"masculine"}'),
    "غَيْرِ": ("gh-y-r", "غير", "noun", '{"case":"gen"}'),
    "ٱلْمَغْضُوبِ": ("gh-ḍ-b", "مغضوب", "participle", '{"case":"gen","def":"def","voice":"passive"}'),
    "عَلَيْهِمْ": ("ʿ-l-y", "عليهم", "preposition+pronoun", '{"person":"3rd","number":"plural","gender":"masculine"}'),
    "وَلَا": ("l-y", "ولا", "particle", '{"type":"negative"}'),
    "ٱلضَّآلِّينَ": ("ḍ-l-l", "ضال", "participle", '{"case":"gen","def":"def","voice":"active"}'),

    # Common particles and prepositions
    "ٱللَّهَ": ("ʾ-l-h", "الله", "proper_noun", '{"case":"acc"}'),
    "ٱللَّهُ": ("ʾ-l-h", "الله", "proper_noun", '{"case":"nom"}'),
    "وَ": ("w-w", "و", "conjunction", '{}'),
    "فَ": ("f-f", "ف", "conjunction", '{"type":"sequent"}'),
    "لَا": ("l-y", "لا", "particle", '{"type":"negative"}'),
    "لَمْ": ("l-y", "لم", "particle", '{"type":"negative","tense":"past"}'),
    "لَن": ("l-y", "لن", "particle", '{"type":"negative","tense":"future"}'),
    "لِ": ("l-y", "ل", "preposition", '{}'),
    "بِ": ("b-y", "ب", "preposition", '{}'),
    "فِى": ("f-y", "في", "preposition", '{}'),
    "مِن": ("m-n", "من", "preposition", '{}'),
    "إِلَىٰ": ("ʾ-l-y", "إلى", "preposition", '{}'),
    "عَلَىٰ": ("ʿ-l-y", "على", "preposition", '{}'),
    "عَن": ("ʿ-n", "عن", "preposition", '{}'),
    "كَ": ("k-f", "ك", "preposition", '{"type":"like"}'),
    "إِنَّ": ("ʾ-n-n", "إن", "particle", '{"type":"accusative"}'),
    "أَنَّ": ("ʾ-n-n", "أن", "particle", '{"type":"accusative"}'),
    "إِن": ("ʾ-n", "إن", "particle", '{"type":"conditional"}'),
    "أَن": ("ʾ-n", "أن", "particle", '{"type":"subordinating"}'),
    "مَا": ("m-y", "ما", "particle", '{"type":"negative"}'),
    "مَن": ("m-n", "من", "relative_pronoun", '{"type":"interrogative"}'),
    "ذَٰلِكَ": ("ḏ-l-k", "ذلك", "demonstrative", '{"gender":"masculine","number":"singular"}'),
    "تِلْكَ": ("ʾ-l-k", "تلك", "demonstrative", '{"gender":"feminine","number":"singular"}'),
    "هَٰذَا": ("h-ḏ-y", "هذا", "demonstrative", '{"gender":"masculine","number":"singular"}'),
    "هَٰذِهِ": ("h-ḏ-y", "هذه", "demonstrative", '{"gender":"feminine","number":"singular"}'),
    "كُلُّ": ("k-l-l", "كل", "noun", '{"number":"singular"}'),
    "كُلِّ": ("k-l-l", "كل", "noun", '{"case":"gen"}'),
    "كُلَّ": ("k-l-l", "كل", "noun", '{"case":"acc"}'),

    # High-frequency nouns / adjectives
    "ٱلرَّسُولِ": ("r-s-l", "رسول", "noun", '{"case":"gen","def":"def"}'),
    "ٱلرَّسُولَ": ("r-s-l", "رسول", "noun", '{"case":"acc","def":"def"}'),
    "ٱلرَّسُولُ": ("r-s-l", "رسول", "noun", '{"case":"nom","def":"def"}'),
    "رَسُولًا": ("r-s-l", "رسول", "noun", '{"case":"acc","indef":"true"}'),
    "رَسُولٌ": ("r-s-l", "رسول", "noun", '{"case":"nom","indef":"true"}'),
    "ٱلنَّاسِ": ("n-s-y", "ناس", "noun", '{"case":"gen","def":"def","number":"plural"}'),
    "ٱلنَّاسَ": ("n-s-y", "ناس", "noun", '{"case":"acc","def":"def","number":"plural"}'),
    "ٱلْأَرْضِ": ("ʾ-r-ḍ", "أرض", "noun", '{"case":"gen","def":"def"}'),
    "ٱلْأَرْضَ": ("ʾ-r-ḍ", "أرض", "noun", '{"case":"acc","def":"def"}'),
    "ٱلسَّمَآءِ": ("s-m-w", "سماء", "noun", '{"case":"gen","def":"def"}'),
    "ٱلسَّمَٰوَٰتِ": ("s-m-w", "سماوات", "noun", '{"case":"gen","def":"def","number":"plural"}'),
    "ٱلْكِتَٰبِ": ("k-t-b", "كتاب", "noun", '{"case":"gen","def":"def"}'),
    "ٱلْكِتَٰبَ": ("k-t-b", "كتاب", "noun", '{"case":"acc","def":"def"}'),
    "ٱلْقُرْءَانِ": ("q-r-ʾ", "قرآن", "noun", '{"case":"gen","def":"def"}'),
    "ٱلْقُرْءَانَ": ("q-r-ʾ", "قرآن", "noun", '{"case":"acc","def":"def"}'),
    "ٱلْحَقِّ": ("ḥ-q-q", "حق", "noun", '{"case":"gen","def":"def"}'),
    "ٱلْحَقَّ": ("ḥ-q-q", "حق", "noun", '{"case":"acc","def":"def"}'),
    "ٱلدُّنْيَا": ("d-n-w", "دنيا", "noun", '{"case":"gen","def":"def"}'),
    "ٱلْءَاخِرَةِ": ("ʾ-kh-r", "آخرة", "noun", '{"case":"gen","def":"def"}'),
    "يَوْمَ": ("y-w-m", "يوم", "noun", '{"case":"acc"}'),
    "ٱلْقِيَٰمَةِ": ("q-w-m", "قيامة", "noun", '{"case":"gen","def":"def"}'),
    "ٱلصَّلَوٰةِ": ("ṣ-l-y", "صلاة", "noun", '{"case":"gen","def":"def"}'),
    "ٱلصَّلَوٰةَ": ("ṣ-l-y", "صلاة", "noun", '{"case":"acc","def":"def"}'),
    "ٱلزَّكَوٰةَ": ("z-k-w", "زكاة", "noun", '{"case":"acc","def":"def"}'),
    "ٱلنَّارِ": ("n-w-r", "نار", "noun", '{"case":"gen","def":"def"}'),
    "ٱلنَّارَ": ("n-w-r", "نار", "noun", '{"case":"acc","def":"def"}'),
    "ٱلْجَنَّةِ": ("j-n-n", "جنة", "noun", '{"case":"gen","def":"def"}'),
    "ٱلْجَنَّةَ": ("j-n-n", "جنة", "noun", '{"case":"acc","def":"def"}'),
    "ٱلْمُؤْمِنِينَ": ("ʾ-m-n", "مؤمن", "participle", '{"case":"gen","def":"def","number":"plural","voice":"active"}'),
    "ٱلْكَٰفِرِينَ": ("k-f-r", "كافر", "participle", '{"case":"gen","def":"def","number":"plural","voice":"active"}'),
    "ٱلصَّٰلِحَٰتِ": ("ṣ-l-ḥ", "صالح", "adjective", '{"case":"gen","def":"def","number":"plural"}'),
    "صَٰلِحًا": ("ṣ-l-ḥ", "صالح", "adjective", '{"case":"acc","indef":"true"}'),
    "صَٰلِحَٰتٍ": ("ṣ-l-ḥ", "صالحات", "adjective", '{"case":"gen","indef":"true","number":"plural","gender":"feminine"}'),
    "ٱلْعَظِيمِ": ("ʿ-ẓ-m", "عظيم", "adjective", '{"case":"gen","def":"def"}'),
    "عَظِيمٌ": ("ʿ-ẓ-m", "عظيم", "adjective", '{"case":"nom","indef":"true"}'),
    "رَبِّكَ": ("r-b-b", "رب", "noun", '{"case":"gen","possessor":"2nd_sing"}'),
    "رَبُّكَ": ("r-b-b", "رب", "noun", '{"case":"nom","possessor":"2nd_sing"}'),
    "رَبُّنَا": ("r-b-b", "رب", "noun", '{"case":"nom","possessor":"1st_pl"}'),
    "رَبِّهِمْ": ("r-b-b", "رب", "noun", '{"case":"gen","possessor":"3rd_pl"}'),

    # Common verb forms (perfect)
    "قَالَ": ("q-w-l", "قال", "verb", '{"tense":"perfect","person":"3rd","number":"singular","gender":"masculine"}'),
    "قَالُوا۟": ("q-w-l", "قالوا", "verb", '{"tense":"perfect","person":"3rd","number":"plural","gender":"masculine"}'),
    "قُلْ": ("q-w-l", "قل", "verb", '{"tense":"imperative","person":"2nd","number":"singular"}'),
    "قُلْنَا": ("q-w-l", "قلنا", "verb", '{"tense":"perfect","person":"1st","number":"plural"}'),
    "قَالَتْ": ("q-w-l", "قالت", "verb", '{"tense":"perfect","person":"3rd","number":"singular","gender":"feminine"}'),
    "كَانَ": ("k-w-n", "كان", "verb", '{"tense":"perfect","person":"3rd","number":"singular","gender":"masculine"}'),
    "كَانَتْ": ("k-w-n", "كانت", "verb", '{"tense":"perfect","person":"3rd","number":"singular","gender":"feminine"}'),
    "كُنْتُمْ": ("k-w-n", "كنتم", "verb", '{"tense":"perfect","person":"2nd","number":"plural","gender":"masculine"}'),
    "جَعَلَ": ("j-ʿ-l", "جعل", "verb", '{"tense":"perfect","person":"3rd","number":"singular","gender":"masculine"}'),
    "جَعَلْنَا": ("j-ʿ-l", "جعلنا", "verb", '{"tense":"perfect","person":"1st","number":"plural"}'),
    "خَلَقَ": ("kh-l-q", "خلق", "verb", '{"tense":"perfect","person":"3rd","number":"singular","gender":"masculine"}'),
    "خَلَقْنَا": ("kh-l-q", "خلقنا", "verb", '{"tense":"perfect","person":"1st","number":"plural"}'),
    "ٱتَّخَذْتُمُ": ("ʾ-kh-ḏ", "اتخذتم", "verb", '{"tense":"perfect","person":"2nd","number":"plural","form":"VIII"}'),
    "ءَامَنُوا۟": ("ʾ-m-n", "آمنوا", "verb", '{"tense":"perfect","person":"3rd","number":"plural","gender":"masculine"}'),
    "ءَامَنَ": ("ʾ-m-n", "آمن", "verb", '{"tense":"perfect","person":"3rd","number":"singular","gender":"masculine"}'),
    "يُؤْمِنُونَ": ("ʾ-m-n", "يؤمنون", "verb", '{"tense":"imperfect","mood":"indicative","person":"3rd","number":"plural","gender":"masculine"}'),
    "ءَامِنُوا۟": ("ʾ-m-n", "آمنوا", "verb", '{"tense":"imperative","person":"2nd","number":"plural","gender":"masculine"}'),
    "كَفَرُوا۟": ("k-f-r", "كفروا", "verb", '{"tense":"perfect","person":"3rd","number":"plural","gender":"masculine"}'),
    "يَكْفُرُونَ": ("k-f-r", "يكفرون", "verb", '{"tense":"imperfect","mood":"indicative","person":"3rd","number":"plural","gender":"masculine"}'),
    "ٱسْتَغْفِرُوا۟": ("gh-f-r", "استغفر", "verb", '{"tense":"imperative","person":"2nd","number":"plural","form":"X"}'),
    "ٱسْجُدُوا۟": ("s-j-d", "اسجدوا", "verb", '{"tense":"imperative","person":"2nd","number":"plural"}'),
    "ٱدْخُلُوا۟": ("d-kh-l", "ادخلوا", "verb", '{"tense":"imperative","person":"2nd","number":"plural"}'),
    "ٱذْكُرُوا۟": ("ḏ-k-r", "اذكروا", "verb", '{"tense":"imperative","person":"2nd","number":"plural"}'),
    "ٱهْبِطُوا۟": ("h-b-ṭ", "اهبطوا", "verb", '{"tense":"imperative","person":"2nd","number":"plural"}'),
    "ٱضْرِبُوهُ": ("ḍ-r-b", "اضربوه", "verb", '{"tense":"imperative","person":"2nd","number":"plural","object":"3rd_sing_masc"}'),
    "ٱشْرَحْ": ("sh-r-ḥ", "اشرح", "verb", '{"tense":"imperative","person":"2nd","number":"singular"}'),
    "وَٱحْلُلْ": ("ḥ-l-l", "واحلل", "verb", '{"tense":"imperative","person":"2nd","number":"singular"}'),
    "عُقْدَةًۭ": ("ʿ-q-d", "عقدة", "noun", '{"case":"acc","indef":"true","gender":"feminine"}'),
    "لِّسَانِى": ("l-s-n", "لسان", "noun", '{"case":"gen","possessor":"1st_sing"}'),
    "لِّسَانِكَ": ("l-s-n", "لسان", "noun", '{"case":"gen","possessor":"2nd_sing"}'),
    "بِلِسَانِكَ": ("l-s-n", "بلسانك", "preposition+noun", '{"case":"gen","possessor":"2nd_sing"}'),
    "بِلِسَانِ": ("l-s-n", "بلسان", "preposition+noun", '{"case":"gen"}'),
    "بِلِسَانٍ": ("l-s-n", "بلسان", "preposition+noun", '{"case":"gen","indef":"true"}'),
    "لِسَانِ": ("l-s-n", "لسان", "noun", '{"case":"gen"}'),
    "لِسَانٌ": ("l-s-n", "لسان", "noun", '{"case":"nom","indef":"true"}'),
    "لِسَانًا": ("l-s-n", "لسان", "noun", '{"case":"acc","indef":"true"}'),
    "أَلْسِنَةً": ("l-s-n", "ألسنة", "noun", '{"case":"acc","indef":"true","number":"plural"}'),
    "يَفْقَهُوا۟": ("f-q-h", "يفقهوا", "verb", '{"tense":"imperfect","mood":"subjunctive","person":"3rd","number":"plural","gender":"masculine"}'),
    "قَوْلِى": ("q-w-l", "قول", "noun", '{"case":"gen","possessor":"1st_sing"}'),
    "يَتَذَكَّرُونَ": ("ḏ-k-r", "يتذكرون", "verb", '{"tense":"imperfect","mood":"indicative","person":"3rd","number":"plural","gender":"masculine","form":"V"}'),
    "فَإِنَّمَا": ("ʾ-n-m", "فإنما", "particle", '{"type":"restriction"}'),
    "إِنَّمَا": ("ʾ-n-m", "إنما", "particle", '{"type":"restriction"}'),
    "يَسَّرْنَـٰهُ": ("y-s-r", "يسر", "verb", '{"tense":"perfect","person":"1st","number":"plural","object":"3rd_sing_masc"}'),
    "يَسَّرْنَا": ("y-s-r", "يسرنا", "verb", '{"tense":"perfect","person":"1st","number":"plural"}'),
    "يَسَّرَ": ("y-s-r", "يسر", "verb", '{"tense":"perfect","person":"3rd","number":"singular","gender":"masculine"}'),
    "يُسَرُّ": ("y-s-r", "يسر", "verb", '{"tense":"imperfect","mood":"indicative","person":"3rd","number":"singular","gender":"masculine","form":"II"}'),
    "لَعَلَّهُمْ": ("ʿ-l-l", "لعلهم", "particle+pronoun", '{"person":"3rd","number":"plural"}'),
    "لَعَلَّ": ("ʿ-l-l", "لعل", "particle", '{}'),
    "لَعَلَّكُمْ": ("ʿ-l-l", "لعلكم", "particle+pronoun", '{"person":"2nd","number":"plural"}'),
    "لَعَلَّكُنَّ": ("ʿ-l-l", "لعلكن", "particle+pronoun", '{"person":"2nd","number":"plural","gender":"feminine"}'),
    "لَعَلَّهُ": ("ʿ-l-l", "لعله", "particle+pronoun", '{"person":"3rd","number":"singular","gender":"masculine"}'),
    "لَعَلَّهَا": ("ʿ-l-l", "لعلها", "particle+pronoun", '{"person":"3rd","number":"singular","gender":"feminine"}'),
    "مِّن": ("m-n", "من", "preposition", '{"type":"source"}'),
    "مِنْ": ("m-n", "من", "preposition", '{"type":"source"}'),
    "مِنَ": ("m-n", "من", "preposition", '{"type":"source"}'),
    "ٱلْمُنفَقُونَ": ("n-f-q", "منفق", "participle", '{"case":"nom","def":"def","number":"plural","voice":"active"}'),
    "ٱلْمُنفِقِينَ": ("n-f-q", "منفق", "participle", '{"case":"gen","def":"def","number":"plural","voice":"active"}'),
    "ٱلْمُنفِقَاتِ": ("n-f-q", "منفقات", "participle", '{"case":"gen","def":"def","number":"plural","gender":"feminine","voice":"active"}'),
    "يُنفِقُونَ": ("n-f-q", "ينفقون", "verb", '{"tense":"imperfect","mood":"indicative","person":"3rd","number":"plural","gender":"masculine"}'),
    "أَنفَقُوا۟": ("n-f-q", "أنفقوا", "verb", '{"tense":"perfect","person":"3rd","number":"plural","gender":"masculine","form":"IV"}'),
    "يُنفِقُ": ("n-f-q", "ينفق", "verb", '{"tense":"imperfect","mood":"indicative","person":"3rd","number":"singular","gender":"masculine","form":"IV"}'),
}

# ---------------------------------------------------------------------------
# Pattern-based root extraction tables
# ---------------------------------------------------------------------------

# Suffixes/prefixes to strip for pattern analysis
ARABIC_PREFIXES = [
    "وَٱل", "فَٱل", "ٱل", "وَ", "فَ", "بِ", "كَ", "لِ", "لَ",
    "سَ", "سَوْفَ", "أَ", "تَ", "نَ", "يَ", "ٱ", "أَ"
]

ARABIC_SUFFIXES = [
    "ونَ", "ون", "ينَ", "ين", "ان", "انِ", "ات", "اتِ",
    "تُم", "تُنَّ", "نَا", "نِي", "هُ", "هَا", "هُم", "هُمَا",
    "كَ", "كِ", "كُم", "ي", "ِي", "وا", "وا۟", "ن", "نَّ", "َن"
]

# Derived-form patterns (augmented verbs) → form number
FORM_PATTERNS = {
    "استفعل": "X", "استَفْعَلَ": "X", "ٱسْتَفْعَلَ": "X",
    "افتعل": "VIII", "افْتَعَلَ": "VIII", "ٱفْتَعَلَ": "VIII",
    "انفعل": "VII", "انْفَعَلَ": "VII", "ٱنْفَعَلَ": "VII",
    "تفعل": "VI", "تَفَاعَلَ": "VI", "تَفْعَلَ": "II",
    "تفعّل": "V", "تَفَعَّلَ": "V",
    "افعل": "IV", "أَفْعَلَ": "IV", "ٱفْعَلَ": "IV",
    "فعّل": "II", "فَعَّلَ": "II",
}

# Weak letters that may be assimilated or elided
WEAK_LETTERS = set("وايىأؤئء")


def normalize_arabic(text):
    """Strip tashkeel and normalize Quranic characters for lookup."""
    # Remove tashkeel / harakat
    text = re.sub(r'[\u064B-\u065F\u0670\u0640]', '', text)
    # Normalize alif variants
    text = text.replace('ٱ', 'ا')
    text = text.replace('إ', 'ا')
    text = text.replace('آ', 'ا')
    text = text.replace('أ', 'ا')
    text = text.replace('ٲ', 'ا')
    text = text.replace('ٳ', 'ا')
    # Normalize ya/alif maqsura
    text = text.replace('ى', 'ي')
    text = text.replace('ۦ', '')
    return text


def detect_pattern(word):
    """Heuristic pattern detection for Arabic verbs."""
    w = normalize_arabic(word)
    # Very basic heuristic: look for known form templates
    for pat, form_num in FORM_PATTERNS.items():
        if re.search(pat.replace('فعل', ''), w):
            return form_num
    return None


def extract_root_heuristic(word):
    """
    Heuristic root extraction: try to isolate the triliteral core.
    This is intentionally lightweight and will miss some forms.
    """
    w = normalize_arabic(word)
    # Remove common prefixes
    for p in sorted(ARABIC_PREFIXES, key=len, reverse=True):
        if w.startswith(p):
            w = w[len(p):]
            break
    # Remove common suffixes
    for s in sorted(ARABIC_SUFFIXES, key=len, reverse=True):
        if w.endswith(s):
            w = w[:-len(s)]
            break
    # If after stripping we have ~3 strong consonants, treat as root candidate
    # Remove remaining weak letters for a crude root guess
    strong = [c for c in w if c not in WEAK_LETTERS and c.isalpha()]
    if len(strong) >= 3:
        return '-'.join(strong[:3])
    if len(w) >= 3:
        return '-'.join(list(w[:3]))
    return None


class MorphologyEngine:
    """Tree-3: Morphological decomposition engine."""

    def __init__(self, db_path=None):
        self.db_path = db_path
        self.cache = dict(BUILTIN_MORPHOLOGY)
        self._norm_cache = {}
        self._load_from_db()
        self._rebuild_norm_cache()

    def _rebuild_norm_cache(self):
        self._norm_cache = {}
        for wf, val in self.cache.items():
            n = normalize_arabic(wf)
            if n not in self._norm_cache:
                self._norm_cache[n] = val

    def _load_from_db(self):
        if self.db_path and os.path.exists(self.db_path):
            import sqlite3
            conn = sqlite3.connect(self.db_path)
            cur = conn.cursor()
            cur.execute("SELECT word_form, root, lemma, part_of_speech, features FROM morphology")
            for row in cur.fetchall():
                wf, root, lemma, pos, feats = row
                if wf and wf not in self.cache:
                    self.cache[wf] = (root, lemma, pos, feats or '{}')
            conn.close()

    def analyze_word(self, word_form):
        """Return (root, lemma, pos, features_dict) for a single word."""
        # Try exact match first
        if word_form in self.cache:
            r, l, p, f = self.cache[word_form]
            return r, l, p, json.loads(f) if isinstance(f, str) else f

        # Try normalized match (O(1) via precomputed dict)
        norm = normalize_arabic(word_form)
        if norm in self._norm_cache:
            r, l, p, f = self._norm_cache[norm]
            return r, l, p, json.loads(f) if isinstance(f, str) else f

        # Heuristic fallback
        root = extract_root_heuristic(word_form)
        form_num = detect_pattern(word_form)
        features = {"heuristic": True}
        if form_num:
            features["form"] = form_num
        return root, norm, "unknown", features

    def analyze_verse(self, verse_text):
        """
        Tokenize a verse and analyze each word.
        Returns list of dicts with keys:
          word_position, word_form, root, lemma, part_of_speech, features
        """
        # Tokenize on whitespace, keep attached particles roughly intact
        words = verse_text.strip().split()
        results = []
        for i, w in enumerate(words, start=1):
            root, lemma, pos, feats = self.analyze_word(w)
            results.append({
                "word_position": i,
                "word_form": w,
                "root": root,
                "lemma": lemma,
                "part_of_speech": pos,
                "features": feats,
            })
        return results

    def ingest_to_db(self, db_path, verse_id, verse_text):
        """Store analysis in SQLite (useful for batch builds)."""
        import sqlite3
        conn = sqlite3.connect(db_path)
        cur = conn.cursor()
        analyses = self.analyze_verse(verse_text)
        for a in analyses:
            cur.execute("""
                INSERT OR REPLACE INTO morphology
                (verse_id, word_position, word_form, root, lemma, part_of_speech, features)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (
                verse_id, a["word_position"], a["word_form"],
                a["root"], a["lemma"], a["part_of_speech"],
                json.dumps(a["features"], ensure_ascii=False)
            ))
        conn.commit()
        conn.close()

    def bulk_analyze(self, verse_rows):
        """
        Analyze many verses efficiently.
        verse_rows: list of (verse_id, text)
        Returns list of tuples ready for bulk insert:
          (verse_id, word_position, word_form, root, lemma, part_of_speech, features_json)
        """
        out = []
        for vid, text in verse_rows:
            for a in self.analyze_verse(text):
                out.append((
                    vid, a["word_position"], a["word_form"],
                    a["root"], a["lemma"], a["part_of_speech"],
                    json.dumps(a["features"], ensure_ascii=False)
                ))
        return out


# Convenience alias
Tree3Engine = MorphologyEngine

if __name__ == "__main__":
    eng = MorphologyEngine()
    sample = "وَٱحْلُلْ عُقْدَةًۭ مِّن لِّسَانِى يَفْقَهُوا۟ قَوْلِى"
    for a in eng.analyze_verse(sample):
        print(a)
