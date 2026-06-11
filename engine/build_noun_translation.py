#!/usr/bin/env python3
"""
Build a noun-preserving English translation from a clean English base.
Uses The Clear Quran (Mustafa Khattab) as base + CONSERVATIVE noun replacement.

Strategy: ONLY replace:
  1. Proper nouns (names of Allah, prophets, angels, places, tribes, people)
  2. Specific untranslatable Islamic concepts that are typically loanwords
     (Qur'an, Jannah, Jahannam, Salah, Zakat, Hajj, etc.)
  3. Unique Quranic terms with no adequate English equivalent

NEVER replace common English words (heart, soul, prayer, patience, mercy,
strong, wise, one, first, last, etc.) because we cannot distinguish noun
from verb/adjective usage without Arabic alignment.

Output format: chapter:verse <arabic> - <english_with_nouns_transliterated>
"""

import json
import re
from typing import List, Tuple

CLEAR_QURAN_JSON = "/tmp/clear_quran_raw.json"
ARABIC_VERSES_FILE = "/home/td/6236 verses.txt"
OUTPUT_FILE = "/home/td/Quran with original NOUN.txt"

# ─── CONSERVATIVE REPLACEMENT RULES ───────────────────────────────────────
# Only proper nouns and specific Islamic loanwords. Ordered longest first.

REPLACEMENTS_RAW: List[Tuple[str, str, int]] = [
    # ════════════════════════════════════════════════════════════════════════
    # PHRASES (multi-word, exact match)
    # ════════════════════════════════════════════════════════════════════════
    ("In the Name of Allah—the Most Compassionate, Most Merciful",
     "Bismillāhi ar-Raḥmāni ar-Raḥīm", re.IGNORECASE),
    ("In the Name of Allah, the Most Compassionate, Most Merciful",
     "Bismillāhi ar-Raḥmāni ar-Raḥīm", re.IGNORECASE),
    ("In the Name of Allah—the Most Compassionate, the Most Merciful",
     "Bismillāhi ar-Raḥmāni ar-Raḥīm", re.IGNORECASE),
    ("the Most Compassionate, Most Merciful", "ar-Raḥmān ar-Raḥīm", re.IGNORECASE),
    ("the Compassionate, the Merciful", "ar-Raḥmān ar-Raḥīm", re.IGNORECASE),
    ("the Most Compassionate, the Most Merciful", "ar-Raḥmān ar-Raḥīm", re.IGNORECASE),
    ("Lord of all worlds", "Rabb al-ʿālamīn", re.IGNORECASE),
    ("the Day of Judgment", "Yawm al-Dīn", re.IGNORECASE),
    ("Day of Judgment", "Yawm al-Dīn", re.IGNORECASE),
    ("the Day of Recompense", "Yawm al-Dīn", re.IGNORECASE),
    ("the Last Day", "al-Yawm al-Ākhir", re.IGNORECASE),
    ("the Fire", "an-Nār", re.IGNORECASE),
    ("the Hellfire", "an-Nār", re.IGNORECASE),
    ("the Hereafter", "al-Ākhirah", re.IGNORECASE),
    ("the life of this world", "al-Ḥayāh al-Dunyā", re.IGNORECASE),
    ("this worldly life", "al-Ḥayāh al-Dunyā", re.IGNORECASE),
    ("the Straight Path", "al-Ṣirāṭ al-Mustaqīm", re.IGNORECASE),
    ("the straight path", "al-Ṣirāṭ al-Mustaqīm", re.IGNORECASE),
    ("the People of the Book", "Ahl al-Kitāb", re.IGNORECASE),
    ("people of the Book", "Ahl al-Kitāb", re.IGNORECASE),
    ("the forbidden months", "al-Ashhur al-Ḥurum", re.IGNORECASE),
    ("the sacred months", "al-Ashhur al-Ḥurum", re.IGNORECASE),
    ("the sacred mosque", "al-Masjid al-Ḥarām", re.IGNORECASE),
    ("the Sacred Mosque", "al-Masjid al-Ḥarām", re.IGNORECASE),
    ("the Furthest Mosque", "al-Masjid al-Aqṣā", re.IGNORECASE),
    ("the Inviolable House of Worship", "al-Masjid al-Ḥarām", re.IGNORECASE),
    ("the Inviolable House", "al-Masjid al-Ḥarām", re.IGNORECASE),
    ("the Ka'bah", "al-Kaʿbah", re.IGNORECASE),
    ("the Sacred House", "al-Bayt al-Ḥarām", re.IGNORECASE),
    ("the Ancient House", "al-Bayt al-ʿAtīq", re.IGNORECASE),
    ("the Decree", "al-Qadar", re.IGNORECASE),
    ("the Criterion", "al-Furqān", re.IGNORECASE),
    ("the Night of Decree", "Laylat al-Qadr", re.IGNORECASE),
    ("the Night of Power", "Laylat al-Qadr", re.IGNORECASE),
    ("the Preserved Tablet", "al-Lawḥ al-Maḥfūẓ", re.IGNORECASE),
    ("the Highest Assembly", "al-Malaʾ al-Aʿlā", re.IGNORECASE),
    ("the Assembly of the Highest", "al-Malaʾ al-Aʿlā", re.IGNORECASE),
    ("the Trust", "al-Amānah", re.IGNORECASE),
    ("the Spirit", "ar-Rūḥ", re.IGNORECASE),
    ("the Throne", "al-ʿArsh", re.IGNORECASE),
    ("the Chair", "al-Kursī", re.IGNORECASE),
    ("the Scripture", "al-Kitāb", re.IGNORECASE),
    ("the Remembrance", "adh-Dhikr", re.IGNORECASE),
    ("the Reminder", "adh-Dhikr", re.IGNORECASE),
    ("the Quran", "al-Qurʾān", re.IGNORECASE),
    ("the Qur'an", "al-Qurʾān", re.IGNORECASE),
    ("Children of Israel", "Banū Isrāʾīl", re.IGNORECASE),
    ("Banu Israel", "Banū Isrāʾīl", re.IGNORECASE),
    ("Banu Israil", "Banū Isrāʾīl", re.IGNORECASE),
    ("holy spirit", "Rūḥ al-Qudus", re.IGNORECASE),
    ("Holy Spirit", "Rūḥ al-Qudus", re.IGNORECASE),
    ("the holy spirit", "Rūḥ al-Qudus", re.IGNORECASE),

    # ════════════════════════════════════════════════════════════════════════
    # NAMES OF ALLAH
    # ════════════════════════════════════════════════════════════════════════
    (r"\bAllah\b", "Allāh", re.IGNORECASE),
    (r"\bGod\b", "Allāh", re.IGNORECASE),
    (r"\bthe Lord\b", "ar-Rabb", re.IGNORECASE),

    # ════════════════════════════════════════════════════════════════════════
    # PROPHETS & MESSENGERS
    # ════════════════════════════════════════════════════════════════════════
    (r"\bMuhammad\b", "Muḥammad", re.IGNORECASE),
    (r"\bAhmad\b", "Aḥmad", re.IGNORECASE),
    (r"\bAbraham\b", "Ibrāhīm", re.IGNORECASE),
    (r"\bIbrahim\b", "Ibrāhīm", re.IGNORECASE),
    (r"\bMoses\b", "Mūsā", re.IGNORECASE),
    (r"\bMusa\b", "Mūsā", re.IGNORECASE),
    (r"\bJesus\b", "ʿĪsā", re.IGNORECASE),
    (r"\bIsa\b", "ʿĪsā", re.IGNORECASE),
    (r"\bNoah\b", "Nūḥ", re.IGNORECASE),
    (r"\bAdam\b", "Ādam", re.IGNORECASE),
    (r"\bDavid\b", "Dāwūd", re.IGNORECASE),
    (r"\bSolomon\b", "Sulaymān", re.IGNORECASE),
    (r"\bJoseph\b", "Yūsuf", re.IGNORECASE),
    (r"\bYusuf\b", "Yūsuf", re.IGNORECASE),
    (r"\bJacob\b", "Yaʿqūb", re.IGNORECASE),
    (r"\bYaqub\b", "Yaʿqūb", re.IGNORECASE),
    (r"\bIshmael\b", "Ismāʿīl", re.IGNORECASE),
    (r"\bIsmail\b", "Ismāʿīl", re.IGNORECASE),
    (r"\bIsaac\b", "Isḥāq", re.IGNORECASE),
    (r"\bIshaq\b", "Isḥāq", re.IGNORECASE),
    (r"\bLot\b", "Lūṭ", re.IGNORECASE),
    (r"\bJonah\b", "Yūnus", re.IGNORECASE),
    (r"\bYunus\b", "Yūnus", re.IGNORECASE),
    (r"\bJob\b", "Ayyūb", re.IGNORECASE),
    (r"\bElisha\b", "al-Yasaʿ", re.IGNORECASE),
    (r"\bElias\b", "Ilyās", re.IGNORECASE),
    (r"\bElijah\b", "Ilyās", re.IGNORECASE),
    (r"\bZechariah\b", "Zakariyyā", re.IGNORECASE),
    (r"\bZakariya\b", "Zakariyyā", re.IGNORECASE),
    (r"\bYahya\b", "Yaḥyā", re.IGNORECASE),
    (r"\bJohn\b", "Yaḥyā", re.IGNORECASE),
    (r"\bAaron\b", "Hārūn", re.IGNORECASE),
    (r"\bHarun\b", "Hārūn", re.IGNORECASE),
    (r"\bSaul\b", "Ṭālūt", re.IGNORECASE),
    (r"\bTalut\b", "Ṭālūt", re.IGNORECASE),
    (r"\bGoliath\b", "Jālūt", re.IGNORECASE),
    (r"\bJalut\b", "Jālūt", re.IGNORECASE),
    (r"\bLuqman\b", "Luqmān", re.IGNORECASE),
    (r"\bDhul-Kifl\b", "Dhū al-Kifl", re.IGNORECASE),
    (r"\bDhul-Qarnayn\b", "Dhū al-Qarnayn", re.IGNORECASE),
    (r"\bZul-Qarnain\b", "Dhū al-Qarnayn", re.IGNORECASE),
    (r"\bKhadijah\b", "Khadījah", re.IGNORECASE),
    (r"\bAisha\b", "ʿĀʾishah", re.IGNORECASE),
    (r"\bFatimah\b", "Fāṭimah", re.IGNORECASE),
    (r"\bAli\b", "ʿAlī", re.IGNORECASE),
    (r"\bMary\b", "Maryam", re.IGNORECASE),
    (r"\bMaryam\b", "Maryam", re.IGNORECASE),

    # ════════════════════════════════════════════════════════════════════════
    # ANGELS
    # ════════════════════════════════════════════════════════════════════════
    (r"\bGabriel\b", "Jibrīl", re.IGNORECASE),
    (r"\bJibreel\b", "Jibrīl", re.IGNORECASE),
    (r"\bJibril\b", "Jibrīl", re.IGNORECASE),
    (r"\bMichael\b", "Mīkāʾīl", re.IGNORECASE),
    (r"\bMikael\b", "Mīkāʾīl", re.IGNORECASE),
    (r"\bIsrafil\b", "Isrāfīl", re.IGNORECASE),
    (r"\bMunkar\b", "Munkar", re.IGNORECASE),
    (r"\bNakir\b", "Nakīr", re.IGNORECASE),
    (r"\bRidwan\b", "Riḍwān", re.IGNORECASE),
    (r"\bMalik\b", "Mālik", re.IGNORECASE),
    (r"\bHarut\b", "Hārūt", re.IGNORECASE),
    (r"\bMarut\b", "Mārūt", re.IGNORECASE),

    # ════════════════════════════════════════════════════════════════════════
    # SUPERNATURAL BEINGS
    # ════════════════════════════════════════════════════════════════════════
    (r"\bShaytan\b", "Shayṭān", re.IGNORECASE),
    (r"\bSatan\b", "Shayṭān", re.IGNORECASE),
    (r"\bIblis\b", "Iblīs", re.IGNORECASE),
    (r"\bJinn\b", "Jinn", re.IGNORECASE),

    # ════════════════════════════════════════════════════════════════════════
    # PLACES
    # ════════════════════════════════════════════════════════════════════════
    (r"\bMakkah\b", "Makkah", re.IGNORECASE),
    (r"\bMecca\b", "Makkah", re.IGNORECASE),
    (r"\bMadinah\b", "Madinah", re.IGNORECASE),
    (r"\bMedina\b", "Madinah", re.IGNORECASE),
    (r"\bBakkah\b", "Bakkah", re.IGNORECASE),
    (r"\bEgypt\b", "Miṣr", re.IGNORECASE),
    (r"\bMisr\b", "Miṣr", re.IGNORECASE),
    (r"\bBadr\b", "Badr", re.IGNORECASE),
    (r"\bUhud\b", "Uḥud", re.IGNORECASE),
    (r"\bHunayn\b", "Ḥunayn", re.IGNORECASE),
    (r"\bArafah\b", "ʿArafah", re.IGNORECASE),
    (r"\bArafat\b", "ʿArafāt", re.IGNORECASE),
    (r"\bMina\b", "Minā", re.IGNORECASE),
    (r"\bMuzdalifah\b", "Muzdalifah", re.IGNORECASE),
    (r"\bYathrib\b", "Yathrib", re.IGNORECASE),
    (r"\bSinai\b", "Sīnāʾ", re.IGNORECASE),
    (r"\bPalestine\b", "Filasṭīn", re.IGNORECASE),
    (r"\bSyria\b", "Shām", re.IGNORECASE),
    (r"\bIraq\b", "ʿIrāq", re.IGNORECASE),
    (r"\bBabylon\b", "Bābil", re.IGNORECASE),
    (r"\bJerusalem\b", "Bayt al-Maqdis", re.IGNORECASE),
    (r"\bThamud\b", "Thamūd", re.IGNORECASE),
    (r"\bʿAd\b", "ʿĀd", re.IGNORECASE),
    (r"\bMidian\b", "Madyan", re.IGNORECASE),
    (r"\bMadyan\b", "Madyan", re.IGNORECASE),
    (r"\bSaba\b", "Sabaʾ", re.IGNORECASE),
    (r"\bSheba\b", "Sabaʾ", re.IGNORECASE),
    (r"\bPharaoh\b", "Firʿawn", re.IGNORECASE),
    (r"\bFiraun\b", "Firʿawn", re.IGNORECASE),
    (r"\bHamman\b", "Hāmān", re.IGNORECASE),
    (r"\bQarun\b", "Qārūn", re.IGNORECASE),
    (r"\bKorah\b", "Qārūn", re.IGNORECASE),
    (r"\bGog\b", "Yāʾjūj", re.IGNORECASE),
    (r"\bMagog\b", "Māʾjūj", re.IGNORECASE),
    (r"\bYa'juj\b", "Yāʾjūj", re.IGNORECASE),
    (r"\bMa'juj\b", "Māʾjūj", re.IGNORECASE),
    (r"\bIram\b", "Iram", re.IGNORECASE),
    (r"\bTubba\b", "Tubbaʿ", re.IGNORECASE),
    (r"\bNimrod\b", "Nimrūd", re.IGNORECASE),

    # ════════════════════════════════════════════════════════════════════════
    # PEOPLES & TRIBES
    # ════════════════════════════════════════════════════════════════════════
    (r"\bJews\b", "Yahūd", re.IGNORECASE),
    (r"\bJew\b", "Yahūdī", re.IGNORECASE),
    (r"\bChristians\b", "Naṣārā", re.IGNORECASE),
    (r"\bChristian\b", "Naṣrānī", re.IGNORECASE),
    (r"\bQuraysh\b", "Quraysh", re.IGNORECASE),
    (r"\bAws\b", "Aws", re.IGNORECASE),
    (r"\bKhazraj\b", "Khazraj", re.IGNORECASE),

    # ════════════════════════════════════════════════════════════════════════
    # MONTHS, DAYS, FESTIVALS
    # ════════════════════════════════════════════════════════════════════════
    (r"\bJumu'ah\b", "Jumuʿah", re.IGNORECASE),
    (r"\bJumuah\b", "Jumuʿah", re.IGNORECASE),
    (r"\bFriday\b", "Jumuʿah", re.IGNORECASE),
    (r"\bRamadan\b", "Ramaḍān", re.IGNORECASE),
    (r"\bRamadhan\b", "Ramaḍān", re.IGNORECASE),
    (r"\bMuharram\b", "Muharram", re.IGNORECASE),
    (r"\bSafar\b", "Ṣafar", re.IGNORECASE),
    (r"\bRajab\b", "Rajab", re.IGNORECASE),
    (r"\bSha'ban\b", "Shaʿbān", re.IGNORECASE),
    (r"\bShawwal\b", "Shawwāl", re.IGNORECASE),
    (r"\bDhu al-Hijjah\b", "Dhū al-Ḥijjah", re.IGNORECASE),
    (r"\bDhul-Hijjah\b", "Dhū al-Ḥijjah", re.IGNORECASE),
    (r"\bDhu al-Qi'dah\b", "Dhū al-Qaʿdah", re.IGNORECASE),
    (r"\bDhul-Qa'dah\b", "Dhū al-Qaʿdah", re.IGNORECASE),
    (r"\bAshura\b", "ʿĀshūrāʾ", re.IGNORECASE),
    (r"\bLaylat al-Qadr\b", "Laylat al-Qadr", re.IGNORECASE),

    # ════════════════════════════════════════════════════════════════════════
    # SPECIFIC ISLAMIC CONCEPTS (loanwords — these are typically NOT
    # translated even in English Islamic discourse)
    # ════════════════════════════════════════════════════════════════════════
    (r"\bJannah\b", "Jannah", re.IGNORECASE),
    (r"\bParadise\b", "Jannah", re.IGNORECASE),
    (r"\bGardens\b", "Jannāt", re.IGNORECASE),
    (r"\bJahannam\b", "Jahannam", re.IGNORECASE),
    (r"\bHell\b", "Jahannam", re.IGNORECASE),
    (r"\bHajj\b", "Ḥajj", re.IGNORECASE),
    (r"\bUmrah\b", "ʿUmrah", re.IGNORECASE),
    (r"\bTawaf\b", "Ṭawāf", re.IGNORECASE),
    (r"\bSafa\b", "Ṣafā", re.IGNORECASE),
    (r"\bMarwah\b", "Marwah", re.IGNORECASE),
    (r"\bIhram\b", "Iḥrām", re.IGNORECASE),
    (r"\bTawhid\b", "Tawḥīd", re.IGNORECASE),
    (r"\bTawheed\b", "Tawḥīd", re.IGNORECASE),
    (r"\bShirk\b", "Shirk", re.IGNORECASE),
    (r"\bIman\b", "Īmān", re.IGNORECASE),
    (r"\bIslam\b", "Islām", re.IGNORECASE),
    (r"\bMuslim\b", "Muslim", re.IGNORECASE),
    (r"\bMuslims\b", "Muslimūn", re.IGNORECASE),
    (r"\bMumin\b", "Muʾmin", re.IGNORECASE),
    (r"\bMumins\b", "Muʾminūn", re.IGNORECASE),
    (r"\bMunafiq\b", "Munāfiq", re.IGNORECASE),
    (r"\bMunafiqun\b", "Munāfiqūn", re.IGNORECASE),
    (r"\bhypocrite\b", "Munāfiq", re.IGNORECASE),
    (r"\bhypocrites\b", "Munāfiqūn", re.IGNORECASE),
    (r"\bKafir\b", "Kāfir", re.IGNORECASE),
    (r"\bKafirs\b", "Kuffār", re.IGNORECASE),
    (r"\bdisbeliever\b", "Kāfir", re.IGNORECASE),
    (r"\bdisbelievers\b", "Kuffār", re.IGNORECASE),
    (r"\bShahid\b", "Shahīd", re.IGNORECASE),
    (r"\bShuhada\b", "Shuhadāʾ", re.IGNORECASE),
    (r"\bmartyr\b", "Shahīd", re.IGNORECASE),
    (r"\bmartyrs\b", "Shuhadāʾ", re.IGNORECASE),
    (r"\bJihad\b", "Jihād", re.IGNORECASE),
    (r"\bQital\b", "Qitāl", re.IGNORECASE),
    (r"\bSabr\b", "Ṣabr", re.IGNORECASE),
    (r"\bTaqwa\b", "Taqwā", re.IGNORECASE),
    (r"\bHikmah\b", "Ḥikmah", re.IGNORECASE),
    (r"\bHidayah\b", "Hudā", re.IGNORECASE),
    (r"\bBarakah\b", "Barakah", re.IGNORECASE),
    (r"\bRahmah\b", "Raḥmah", re.IGNORECASE),
    (r"\bMaghfirah\b", "Maghfirah", re.IGNORECASE),
    (r"\bRizq\b", "Rizq", re.IGNORECASE),
    (r"\bSujud\b", "Sujūd", re.IGNORECASE),
    (r"\bRuku\b", "Rukūʿ", re.IGNORECASE),
    (r"\bDua\b", "Duʿāʾ", re.IGNORECASE),
    (r"\bDhikr\b", "Dhikr", re.IGNORECASE),
    (r"\bTilawah\b", "Tilāwah", re.IGNORECASE),
    (r"\bTafsir\b", "Tafsīr", re.IGNORECASE),
    (r"\bTajweed\b", "Tajwīd", re.IGNORECASE),
    (r"\bIhsan\b", "Iḥsān", re.IGNORECASE),
    (r"\bIkhlas\b", "Ikhlāṣ", re.IGNORECASE),
    (r"\bSiddiq\b", "Ṣiddīq", re.IGNORECASE),
    (r"\bWalayah\b", "Walāyah", re.IGNORECASE),
    (r"\bWali\b", "Walī", re.IGNORECASE),
    (r"\bWaliullah\b", "Walī Allāh", re.IGNORECASE),
    (r"\bRuh\b", "Rūḥ", re.IGNORECASE),
    (r"\bNafs\b", "Nafs", re.IGNORECASE),
    (r"\bAql\b", "ʿAql", re.IGNORECASE),
    (r"\bQalb\b", "Qalb", re.IGNORECASE),
    (r"\bFitr\b", "Fiṭrah", re.IGNORECASE),
    (r"\bFitrah\b", "Fiṭrah", re.IGNORECASE),
    (r"\bDin\b", "Dīn", re.IGNORECASE),
    (r"\bShariah\b", "Sharīʿah", re.IGNORECASE),
    (r"\bSharia\b", "Sharīʿah", re.IGNORECASE),
    (r"\bFiqh\b", "Fiqh", re.IGNORECASE),
    (r"\bUsul\b", "Uṣūl", re.IGNORECASE),
    (r"\bAqidah\b", "ʿAqīdah", re.IGNORECASE),
    (r"\bAqeedah\b", "ʿAqīdah", re.IGNORECASE),
    (r"\bKalimah\b", "Kalimah", re.IGNORECASE),
    (r"\bKalima\b", "Kalimah", re.IGNORECASE),
    (r"\bShahadatain\b", "Shahādatayn", re.IGNORECASE),
    (r"\bAdhan\b", "Adhān", re.IGNORECASE),
    (r"\bAzaan\b", "Adhān", re.IGNORECASE),
    (r"\bIqamah\b", "Iqāmah", re.IGNORECASE),
    (r"\bWudu\b", "Wuḍūʾ", re.IGNORECASE),
    (r"\bGhusl\b", "Ghusl", re.IGNORECASE),
    (r"\bTayammum\b", "Tayammum", re.IGNORECASE),
    (r"\bJanabah\b", "Janābah", re.IGNORECASE),
    (r"\bHayd\b", "Ḥayḍ", re.IGNORECASE),
    (r"\bNifas\b", "Nifās", re.IGNORECASE),
    (r"\bMahram\b", "Maḥram", re.IGNORECASE),
    (r"\bMahr\b", "Mahr", re.IGNORECASE),
    (r"\bWalimah\b", "Walīmah", re.IGNORECASE),
    (r"\bTalaq\b", "Ṭalāq", re.IGNORECASE),
    (r"\bKhul'\b", "Khulʿ", re.IGNORECASE),
    (r"\bIddah\b", "ʿIddah", re.IGNORECASE),
    (r"\bNushuz\b", "Nushūz", re.IGNORECASE),
    (r"\bQawwam\b", "Qawwām", re.IGNORECASE),
    (r"\bQawamun\b", "Qawwāmūn", re.IGNORECASE),
    (r"\bLian\b", "Liʿān", re.IGNORECASE),
    (r"\bRada'\b", "Raḍāʿ", re.IGNORECASE),
    (r"\bRida'\b", "Raḍāʿ", re.IGNORECASE),
    (r"\bHadd\b", "Ḥadd", re.IGNORECASE),
    (r"\bHudud\b", "Ḥudūd", re.IGNORECASE),
    (r"\bQisas\b", "Qiṣāṣ", re.IGNORECASE),
    (r"\bDiya\b", "Diyah", re.IGNORECASE),
    (r"\bDiyah\b", "Diyah", re.IGNORECASE),
    (r"\bKaffarah\b", "Kaffārah", re.IGNORECASE),
    (r"\bFidyah\b", "Fidyah", re.IGNORECASE),
    (r"\bSadaqah\b", "Ṣadaqah", re.IGNORECASE),
    (r"\bSadaqat\b", "Ṣadaqāt", re.IGNORECASE),
    (r"\bWaqf\b", "Waqf", re.IGNORECASE),
    (r"\bHiba\b", "Hibah", re.IGNORECASE),
    (r"\bWasiyyah\b", "Waṣiyyah", re.IGNORECASE),
    (r"\bMirath\b", "Mīrāth", re.IGNORECASE),
    (r"\bRiba\b", "Ribā", re.IGNORECASE),
    (r"\bMaysir\b", "Maysir", re.IGNORECASE),
    (r"\bZina\b", "Zinā", re.IGNORECASE),
    (r"\bQazf\b", "Qadhf", re.IGNORECASE),
    (r"\bSariqah\b", "Sariqah", re.IGNORECASE),
    (r"\bHirabah\b", "Ḥirābah", re.IGNORECASE),
    (r"\bRiddah\b", "Riddah", re.IGNORECASE),
    (r"\bApostasy\b", "Riddah", re.IGNORECASE),
    (r"\bFasad\b", "Fasād", re.IGNORECASE),
    (r"\bMakr\b", "Makr", re.IGNORECASE),
    (r"\bZulm\b", "Ẓulm", re.IGNORECASE),
    (r"\bJahl\b", "Jahl", re.IGNORECASE),
    (r"\bHawa\b", "Hawā", re.IGNORECASE),
    (r"\bNifaq\b", "Nifāq", re.IGNORECASE),
    (r"\bRiya\b", "Riyāʾ", re.IGNORECASE),
    (r"\bSum'ah\b", "Sumʿah", re.IGNORECASE),
    (r"\bHasad\b", "Ḥasad", re.IGNORECASE),
    (r"\bGhibah\b", "Ghibah", re.IGNORECASE),
    (r"\bNamimah\b", "Namīmah", re.IGNORECASE),
    (r"\bKibr\b", "Kibr", re.IGNORECASE),
    (r"\bUjb\b", "ʿUjb", re.IGNORECASE),
    (r"\bTakabbur\b", "Takabbur", re.IGNORECASE),
    (r"\bIsraf\b", "Isrāf", re.IGNORECASE),
    (r"\bTabdhir\b", "Tabdhīr", re.IGNORECASE),
    (r"\bSulh\b", "Ṣulḥ", re.IGNORECASE),
    (r"\bAmanah\b", "Amānah", re.IGNORECASE),
    (r"\bAdl\b", "ʿAdl", re.IGNORECASE),
    (r"\bQist\b", "Qisṭ", re.IGNORECASE),
    (r"\bHaqq\b", "Ḥaqq", re.IGNORECASE),
    (r"\bBirr\b", "Birr", re.IGNORECASE),
    (r"\bSidq\b", "Ṣidq", re.IGNORECASE),
    (r"\bWafa\b", "Wafāʾ", re.IGNORECASE),
    (r"\bAfw\b", "ʿAfw", re.IGNORECASE),
    (r"\bKaram\b", "Karam", re.IGNORECASE),
    (r"\bJawd\b", "Jūd", re.IGNORECASE),
    (r"\bsakha\b", "Sakhāʾ", re.IGNORECASE),
    (r"\bHilm\b", "Ḥilm", re.IGNORECASE),
    (r"\bHaya\b", "Ḥayāʾ", re.IGNORECASE),
    (r"\bShukr\b", "Shukr", re.IGNORECASE),
    (r"\bTawadu\b", "Tawāḍuʿ", re.IGNORECASE),
    (r"\bKhuluq\b", "Khalq", re.IGNORECASE),
    (r"\bMahabbah\b", "Maḥabbah", re.IGNORECASE),
    (r"\bRafah\b", "Rafah", re.IGNORECASE),
    (r"\bRahma\b", "Raḥmah", re.IGNORECASE),
    (r"\bRahim\b", "Raḥīm", re.IGNORECASE),
    (r"\bRahman\b", "Raḥmān", re.IGNORECASE),
    (r"\bGhafur\b", "Ghafūr", re.IGNORECASE),
    (r"\bGhaffar\b", "Ghaffār", re.IGNORECASE),
    (r"\bTawwab\b", "Tawwāb", re.IGNORECASE),
    (r"\bAfaw\b", "ʿAfw", re.IGNORECASE),
    (r"\bHalim\b", "Ḥalīm", re.IGNORECASE),
    (r"\bKarim\b", "Karīm", re.IGNORECASE),
    (r"\bJawad\b", "Jawād", re.IGNORECASE),
    (r"\bWadud\b", "Wadūd", re.IGNORECASE),
    (r"\bWasi'\b", "Wāsiʿ", re.IGNORECASE),
    (r"\bHakim\b", "Ḥakīm", re.IGNORECASE),
    (r"\bAlim\b", "ʿAlīm", re.IGNORECASE),
    (r"\bKhabir\b", "Khabīr", re.IGNORECASE),
    (r"\bKabir\b", "Kabīr", re.IGNORECASE),
    (r"\bAzim\b", "ʿAẓīm", re.IGNORECASE),
    (r"\bMatin\b", "Matīn", re.IGNORECASE),
    (r"\bQawiyy\b", "Qawiyy", re.IGNORECASE),
    (r"\bQadir\b", "Qādir", re.IGNORECASE),
    (r"\bMuqtadir\b", "Muqtadir", re.IGNORECASE),
    (r"\bSamad\b", "Ṣamad", re.IGNORECASE),
    (r"\bKhaliq\b", "Khāliq", re.IGNORECASE),
    (r"\bBari\b", "Bārīʾ", re.IGNORECASE),
    (r"\bMusawwir\b", "Muṣawwir", re.IGNORECASE),
    (r"\bMalik al-Mulk\b", "Mālik al-Mulk", re.IGNORECASE),
    (r"\bQuddus\b", "Quddūs", re.IGNORECASE),
    (r"\bSalam\b", "Salām", re.IGNORECASE),
    (r"\bMumin\b", "Muʾmin", re.IGNORECASE),
    (r"\bMuhaymin\b", "Muhaymin", re.IGNORECASE),
    (r"\bAziz\b", "ʿAzīz", re.IGNORECASE),
    (r"\bJabbar\b", "Jabbār", re.IGNORECASE),
    (r"\bMutakabbir\b", "Mutakabbir", re.IGNORECASE),
    (r"\bQahhar\b", "Qahhār", re.IGNORECASE),
    (r"\bWahhab\b", "Wahhāb", re.IGNORECASE),
    (r"\bRazzaq\b", "Razzāq", re.IGNORECASE),
    (r"\bFattah\b", "Fattāḥ", re.IGNORECASE),
    (r"\bQabid\b", "Qābiḍ", re.IGNORECASE),
    (r"\bBasit\b", "Bāsiṭ", re.IGNORECASE),
    (r"\bKhafid\b", "Khāfiḍ", re.IGNORECASE),
    (r"\bRafi'\b", "Rāfiʿ", re.IGNORECASE),
    (r"\bMu'izz\b", "Muʿizz", re.IGNORECASE),
    (r"\bMudhill\b", "Mudhill", re.IGNORECASE),
    (r"\bSami'\b", "Samīʿ", re.IGNORECASE),
    (r"\bBasir\b", "Baṣīr", re.IGNORECASE),
    (r"\bHakam\b", "Ḥakam", re.IGNORECASE),
    (r"\bLatif\b", "Laṭīf", re.IGNORECASE),
    (r"\bMajid\b", "Majīd", re.IGNORECASE),
    (r"\bBa'ith\b", "Bāʿith", re.IGNORECASE),
    (r"\bShaheed\b", "Shahīd", re.IGNORECASE),
    (r"\bWakil\b", "Wakīl", re.IGNORECASE),
    (r"\bWaliyy\b", "Waliyy", re.IGNORECASE),
    (r"\bHamid\b", "Ḥamīd", re.IGNORECASE),
    (r"\bMuhsi\b", "Muḥṣī", re.IGNORECASE),
    (r"\bMubdi'\b", "Mubdiʾ", re.IGNORECASE),
    (r"\bMu'id\b", "Muʿīd", re.IGNORECASE),
    (r"\bMuhyi\b", "Muḥyī", re.IGNORECASE),
    (r"\bMumit\b", "Mumīt", re.IGNORECASE),
    (r"\bHayy\b", "Ḥayy", re.IGNORECASE),
    (r"\bQayyum\b", "Qayyūm", re.IGNORECASE),
    (r"\bWajid\b", "Wājid", re.IGNORECASE),
    (r"\bWahid\b", "Wāḥid", re.IGNORECASE),
    (r"\bAhad\b", "Aḥad", re.IGNORECASE),
    (r"\bAwwal\b", "Awwal", re.IGNORECASE),
    (r"\bAkhir\b", "Ākhir", re.IGNORECASE),
    (r"\bZahir\b", "Ẓāhir", re.IGNORECASE),
    (r"\bBatin\b", "Bāṭin", re.IGNORECASE),
    (r"\bMut'ali\b", "Mutʿālī", re.IGNORECASE),
    (r"\bBarr\b", "Barr", re.IGNORECASE),
    (r"\bMuntaqim\b", "Muntaqim", re.IGNORECASE),
    (r"\bAfuw\b", "ʿAfuww", re.IGNORECASE),
    (r"\bRauf\b", "Raʾūf", re.IGNORECASE),
    (r"\bDhul-Jalali wal-Ikram\b", "Dhū al-Jalāl wa al-Ikrām", re.IGNORECASE),
    (r"\bMuqsit\b", "Muqsiṭ", re.IGNORECASE),
    (r"\bJami'\b", "Jāmiʿ", re.IGNORECASE),
    (r"\bGhani\b", "Ghaniyy", re.IGNORECASE),
    (r"\bMughni\b", "Mughnī", re.IGNORECASE),
    (r"\bMani'\b", "Māniʿ", re.IGNORECASE),
    (r"\bDarr\b", "Ḍārr", re.IGNORECASE),
    (r"\bNafi'\b", "Nāfiʿ", re.IGNORECASE),
    (r"\bNoor\b", "Nūr", re.IGNORECASE),
    (r"\bHadi\b", "Hādī", re.IGNORECASE),
    (r"\bBadi'\b", "Badīʿ", re.IGNORECASE),
    (r"\bBaaqi\b", "Bāqī", re.IGNORECASE),
    (r"\bWarith\b", "Wārith", re.IGNORECASE),
    (r"\bRashid\b", "Rashīd", re.IGNORECASE),
    (r"\bSabur\b", "Ṣabūr", re.IGNORECASE),

    # Divine Books
    (r"\bTawrah\b", "Tawrāh", re.IGNORECASE),
    (r"\bTorah\b", "Tawrāh", re.IGNORECASE),
    (r"\bZabur\b", "Zabūr", re.IGNORECASE),
    (r"\bPsalms\b", "Zabūr", re.IGNORECASE),
    (r"\bInjil\b", "Injīl", re.IGNORECASE),
    (r"\bInjeel\b", "Injīl", re.IGNORECASE),
    (r"\bGospel\b", "Injīl", re.IGNORECASE),
    (r"\bFurqan\b", "Furqān", re.IGNORECASE),
    (r"\bWahi\b", "Waḥy", re.IGNORECASE),
    (r"\bUmmah\b", "Ummah", re.IGNORECASE),
    (r"\bUmmi\b", "Ummī", re.IGNORECASE),
    (r"\bQiblah\b", "Qiblah", re.IGNORECASE),
    (r"\bQibla\b", "Qiblah", re.IGNORECASE),

    # Other Quranic terms
    (r"\bHouri\b", "Ḥūr", re.IGNORECASE),
    (r"\bTasnim\b", "Tasnīm", re.IGNORECASE),
    (r"\bSalsabil\b", "Salsabīl", re.IGNORECASE),
    (r"\bSidrat al-Muntaha\b", "Sidrat al-Muntahā", re.IGNORECASE),
    (r"\bBuruj\b", "Burūj", re.IGNORECASE),
    (r"\bTariq\b", "Ṭāriq", re.IGNORECASE),
    (r"\bHawd\b", "Ḥawḍ", re.IGNORECASE),
    (r"\bSirat\b", "Ṣirāṭ", re.IGNORECASE),
    (r"\bMizan\b", "Mīzān", re.IGNORECASE),
    (r"\bSijjin\b", "Sijjīn", re.IGNORECASE),
    (r"\bIlliyyin\b", "ʿIlliyyīn", re.IGNORECASE),
]

# Pre-compile patterns for speed
COMPILED_REPLACEMENTS = [(re.compile(p, f), r) for p, r, f in REPLACEMENTS_RAW]


def load_clear_quran() -> dict:
    with open(CLEAR_QURAN_JSON, "r", encoding="utf-8") as f:
        data = json.load(f)
    result = {}
    for entry in data["quran"]:
        key = (entry["chapter"], entry["verse"])
        result[key] = entry["text"]
    return result


def load_arabic_verses() -> dict:
    result = {}
    with open(ARABIC_VERSES_FILE, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            if "\t" in line:
                ref, text = line.split("\t", 1)
            elif " " in line:
                ref, text = line.split(" ", 1)
            else:
                continue
            if ":" not in ref:
                continue
            ch_str, v_str = ref.split(":", 1)
            try:
                ch = int(ch_str)
                v = int(v_str)
            except ValueError:
                continue
            result[(ch, v)] = text.strip()
    return result


def apply_replacements(text: str) -> str:
    for pattern, replacement in COMPILED_REPLACEMENTS:
        text = pattern.sub(replacement, text)
    return text


def main():
    print("Loading Clear Quran...")
    clear_quran = load_clear_quran()
    print(f"  Loaded {len(clear_quran)} verses")

    print("Loading Arabic verses...")
    arabic_verses = load_arabic_verses()
    print(f"  Loaded {len(arabic_verses)} Arabic verses")

    keys = sorted(clear_quran.keys())
    print(f"Processing {len(keys)} verses...")

    lines = []
    for ch, v in keys:
        arabic = arabic_verses.get((ch, v), "")
        english = clear_quran[(ch, v)]
        processed = apply_replacements(english)
        lines.append(f"{ch}:{v} {arabic} - {processed}")

    print(f"Writing to {OUTPUT_FILE}...")
    with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
        for line in lines:
            f.write(line + "\n")

    print(f"Done! Wrote {len(lines)} verses.")
    print("\nSample verses:")
    for k in [(1, 1), (1, 2), (2, 255), (20, 27), (44, 58), (112, 1), (112, 2)]:
        arabic = arabic_verses.get(k, "")
        english = clear_quran[k]
        processed = apply_replacements(english)
        print(f"  {k[0]}:{k[1]} {arabic} - {processed}")


if __name__ == "__main__":
    main()
