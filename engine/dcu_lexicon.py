"""
DCU Quran Translator — D10 Function Lexicon
Maps Arabic ROOTS to FUNCTIONAL ROLES (what the root DOES in the Book),
NOT English glosses.
"""

import sqlite3
import json

# ---------------------------------------------------------------------------
# Starter lexicon: 50+ most frequent roots with DCU functional roles.
# Each entry: root -> (functional_role, topology_tag, notes)
# ---------------------------------------------------------------------------

STARTER_LEXICON = {
    # The Divine / Source roots
    "ʾ-l-h": ("source-of-all-return", "I9", "Allah: the only trajectory endpoint"),
    "r-b-b": ("sustaining-authority", "I9", "Lord: one who progressively nourishes toward completion"),
    "r-ḥ-m": ("womb-like-mercy", "I9", "Rahman/Rahim: enveloping, non-transactional compassion"),
    "m-l-k": ("absolute-ownership", "D10", "Malik: not merely 'king' but the one whose decree is reality"),
    "ʿ-l-m": ("knowing-by-encompassing", "I9", "Alim: knowledge as containment, not accumulation"),
    "ḥ-y-y": ("life-as-self-sustaining", "I9", "Hayy: life that requires no condition"),
    "q-w-m": ("standing-establishment", "Tree", "Qiyam: upright alignment of a thing in its proper place"),
    "w-ḥ-d": ("absolute-singularity", "Seed", "Ahad: indivisible oneness, not numerical one"),

    # Submission / Religion
    "ʾ-s-l-m": ("submission-to-truth", "Tree", "Islam: yielding of the entire form to the command-line"),
    "ʾ-m-n": ("trust-entrenchment", "Tree", "Iman: settling into the structure with no exit intent"),
    "ṣ-l-y": ("connection-ritual", "D10", "Salat: vertical re-establishment of the circuit"),
    "z-k-w": ("purification-increase", "D10", "Zakat: growth through filtration of excess"),
    "ṣ-w-m": ("restraint-for-presence", "D10", "Sawm: withholding from D10 flow to let I9 recharge"),
    "ḥ-j-j": ("argument-to-witness", "D10", "Hajj: convergence of all vectors on a single coordinate"),

    # Revelation / Book
    "k-t-b": ("inscription-as-witness", "D10", "Kitab: written trace that outlives the writer"),
    "q-r-ʾ": ("recitation-reproduction", "D10", "Quran: calling forth what was already inscribed"),
    "w-ḥ-y": ("influx-from-beyond", "I9", "Wahy: transmission across the topology boundary"),
    "n-z-l": ("descent-to-manifest", "D10", "Nuzul: moving from I9 potential to D10 actuality"),
    "ʾ-y-y": ("pointing-sign", "D10", "Ayah: marker that directs attention to the invisible wiring"),
    "b-y-n": ("clarification-through-separation", "Tree", "Bayan: making distinct what was mixed"),
    "dh-k-r": ("re-minding", "Tree", "Dhikr: pulling a pattern from storage back into active RAM"),
    "f-q-h": ("penetrating-understanding", "Tree", "Fiqh: depth-perception of the command-structure"),
    "ʿ-q-l": ("tethering-intellect", "Tree", "Aql: the yoke that restrains from contradiction"),

    # Creation / Cosmology
    "kh-l-q": ("measuring-into-existence", "D10", "Khalq: fitting a measured form into the manifest field"),
    "j-ʿ-l": ("placement-with-purpose", "D10", "Ja'ala: appointing a thing to a functional station"),
    "s-m-w": ("elevation-as-structure", "D10", "Sama': the raised canopy, not merely 'sky'"),
    "ʾ-r-ḍ": ("spread-floor", "D10", "Ard: the plane where compression and growth meet"),
    "n-w-r": ("manifest-illumination", "D10", "Nur: light as self-disclosure of the hidden source"),
    "ẓ-l-m": ("wrong-placement", "D10", "Zulm: putting a thing in a position that violates its measure"),
    "ʿ-d-l": ("justice-as-equilibrium", "Tree", "Adl: restoring the displaced to its measured place"),
    "ḥ-q-q": ("reality-as-right", "I9", "Haqq: what stands when all coverings are removed"),
    "b-ṭ-l": ("voiding-of-substance", "D10", "Batil: a form that collapses under its own emptiness"),

    # Human / Social
    "n-s-y": ("forgetful-agent", "D10", "Insan: the one who was taught names then forgot them"),
    "r-s-l": ("sent-messenger", "Tree", "Rasul: a vector carrying a command from outside the local field"),
    "n-b-y": ("prophetic-announcement", "Tree", "Nabi: one who brings news from the unseen topology"),
    "q-w-l": ("utterance-as-event", "D10", "Qawl: speech that alters the state of the listener"),
    "s-m-ʿ": ("hearing-with-response", "Tree", "Sami': reception that obligates action"),
    "b-ṣ-r": ("sight-with-witnessing", "Tree", "Basar: vision that records and testifies"),
    "f-ʿ-l": ("action-as-manifestation", "D10", "Fi'l: the trace of will in the measurable field"),
    "ʿ-m-l": ("operative-deed", "D10", "Amal: work that enters the lasting record"),
    "y-s-r": ("facilitation-opening", "Tree", "Yassara: making the path wide enough to pass"),
    "n-f-q": ("spending-as-circuit-flow", "D10", "Nafaq: releasing held resource into the circulating field"),
    "ṣ-b-r": ("pressing-against-resistance", "Tree", "Sabr: holding position under compressive force"),
    "sh-k-r": ("gratitude-as-amplification", "Tree", "Shukr: recognizing the source so the gift multiplies"),
    "kh-w-f": ("reverent-awe", "Tree", "Khawf: the tremor that precedes correct alignment"),
    "r-j-ʾ": ("turning-back", "Tree", "Ruju': vector reversal toward the origin"),
    "gh-f-r": ("covering-forgetfulness", "I9", "Ghafar: erasing the trace so the circuit can restart"),
    "ṣ-d-q": ("truth-alignment", "Tree", "Sidq: correspondence between inner state and outer statement"),
    "k-dh-b": ("disconnection-from-reality", "D10", "Kadhib: severing the word from the measure"),

    # Cosmic outcomes
    "j-n-n": ("concealed-garden", "7", "Janna: enclosure where every measure is satisfied"),
    "n-ʿ-m": ("ease-as-blessing", "7", "Na'im: the unlabored pleasure that follows correct traversal"),
    "ʿ-dh-b": ("pain-of-correction", "D10", "Adhab: the pressure that pushes the misplaced back toward measure"),
    "n-ʿ-m": ("bliss-of-harmony", "7", "Na'im: pleasure that arises from perfect fit"),
    "kh-w-f": ("fear-as-warning-signal", "D10", "Khawf: the alarm that prevents collision with limit"),

    # Additional frequent roots
    "ʿ-b-d": ("servitude-as-designation", "Tree", "Ibadah: occupying the position assigned by the source"),
    "d-ʿ-w": ("summoning-invocation", "D10", "Du'a: calling upon the hidden source to alter the local field"),
    "h-d-y": ("guidance-as-pointing", "Tree", "Huda: directing the lost toward the hidden path"),
    "ḍ-l-l": ("wandering-off-path", "D10", "Dalal: movement that increases distance from origin"),
    "sh-y-ṭ-n": ("divisive-whisper", "D10", "Shaytan: the force that splits the unified vector into conflict"),
    "m-w-t": ("cessation-of-motion", "D10", "Mawt: the state where functional response stops"),
    "ḥ-y-y": ("living-response", "Tree", "Hayat: capacity to receive command and return signal"),
    "y-q-n": ("certainty-as-arrival", "7", "Yaqin: the point where doubt collapses to zero"),
    "r-z-q": ("provision-as-distribution", "D10", "Rizq: measured flow that sustains the assigned function"),
    "w-l-y": ("protective-proximity", "Tree", "Wilaya: guardianship based on alignment, not force"),
    "ʿ-d-w": ("transgression-of-boundary", "D10", "Adaw: crossing the line that preserves the whole"),
    "ṣ-l-ḥ": ("soundness-of-form", "Tree", "Salih: a structure that performs its intended function"),
    "f-s-d": ("corruption-of-measure", "D10", "Fasad: breaking the proportion that holds a thing together"),
    "ḥ-s-b": ("reckoning-as-measurement", "D10", "Hisab: placing each deed on the scale of its true weight"),
    "y-w-m": ("manifest-moment", "D10", "Yawm: a bounded container of events, a day"),
    "s-ʿ-y": ("striving-effort", "Tree", "Sa'y: directed exertion toward a known target"),
    "t-w-b": ("return-to-source", "Tree", "Tawbah: redirecting the vector back toward origin"),
    "s-l-m": ("wholeness-through-surrender", "Tree", "Salam: the state when all conflict ceases because all is in place"),
    "l-s-n": ("articulation-bridge", "Tree", "Lisan: the organ that transfers inner pattern to outer form"),
    "f-t-ḥ": ("opening-release", "D10", "Fath: removing the barrier so the hidden can flow"),
    "ʿ-q-d": ("knot-binding", "D10", "Aqd: the tied point that holds structure under tension"),
    "n-f-s": ("self-as-breath-entity", "Seed", "Nafs: the reflexive principle, the soul as breath-container"),
    "q-l-b": ("heart-as-turning-center", "Tree", "Qalb: the organ that flips between orientations"),
    "ʿ-i-l-m": ("knowledge-as-distinction", "Tree", "Ilm: knowing by separating this from that"),
    "q-d-r": ("measure-as-destiny", "D10", "Qadar: the fixed proportion of a thing before it manifests"),
    "s-m-w": ("raised-canopy", "D10", "Sama': the upper limit against which aspiration presses"),
    "kh-l-d": ("remaining-forever", "7", "Khalud: persistence without decay, the eternal state"),
    "f-l-ḥ": ("success-as-thriving", "7", "Falah: breaking through the soil into fruitfulness"),
    "ḥ-r-m": ("sacred-boundary", "D10", "Haram: the zone where ordinary use is forbidden to preserve function"),
    "b-r-k": ("blessing-as-growth", "Tree", "Baraka: increase that outlasts the apparent resource"),
    "j-h-d": ("struggle-by-exertion", "Tree", "Jihad: spending the self to clear the path"),
    "sh-h-d": ("witnessing-by-presence", "Tree", "Shahada: bearing testimony because one was actually there"),
    "k-f-r": ("covering-rejection", "D10", "Kufr: placing a cover over the signal so it cannot be read"),
    "n-ẓ-r": ("looking-with-intent", "Tree", "Nazar: gaze that seeks meaning, not merely image"),
    "s-ʾ-l": ("questioning-to-draw-out", "D10", "Su'al: extracting what is hidden by inquiry"),
    "j-w-b": ("answering-as-correspondence", "Tree", "Jawab: reply that matches the question in measure"),
    "ʿ-m-l": ("work-as-embodied-intent", "D10", "Amal: translating will into measurable change"),
    "r-ḥ-m": ("womb-compassion", "I9", "Rahma: the matrix that holds the vulnerable until strength"),
    "ṭ-ʿ-m": ("feeding-as-sustaining", "D10", "Ta'am: providing the matter that allows function to continue"),
    "sh-r-b": ("drinking-as-receiving", "D10", "Sharab: taking in what dissolves and distributes"),
    "n-w-m": ("sleep-as-suspension", "D10", "Nawm: pausing the sensor so the hidden can reorganize"),
    "q-t-l": ("killing-as-severing", "D10", "Qatl: cutting the thread that connects breath to body"),
    "h-j-r": ("migration-for-alignment", "Tree", "Hijra: moving the self to a coordinate where growth is possible"),
    "ṣ-f-ḥ": ("pardon-as-erasure", "I9", "Safh: wiping the slate so the relationship can restart"),
    "ʿ-f-w": ("pardoning-by-removal", "I9", "Afw: lifting the burden as if it never existed"),
    "ṣ-b-ḥ": ("morning-as-disclosure", "D10", "Sabah: the hour when hidden things become visible"),
    "l-y-l": ("night-as-concealment", "D10", "Layl: the cover that allows latent processes to work"),
    "f-j-r": ("dawn-as-breaking", "D10", "Fajr: the crack in the darkness through which light enters"),
    "m-s-ʾ": ("evening-as-return", "D10", "Mas'a: the folding of activity back into rest"),
}


def init_lexicon(db_path):
    """Populate the dcu_lexicon table with starter entries."""
    conn = sqlite3.connect(db_path)
    cur = conn.cursor()
    for root, (role, tag, note) in STARTER_LEXICON.items():
        cur.execute("""
            INSERT OR REPLACE INTO dcu_lexicon (root, functional_role, topology_tag, notes)
            VALUES (?, ?, ?, ?)
        """, (root, role, tag, note))
    conn.commit()
    conn.close()


def get_role(db_path, root, prefer_user_override=True):
    """Retrieve functional role for a root. Optionally prefers user overrides."""
    conn = sqlite3.connect(db_path)
    cur = conn.cursor()
    if prefer_user_override:
        cur.execute("SELECT functional_role FROM user_overrides WHERE root = ?", (root,))
        row = cur.fetchone()
        if row:
            conn.close()
            return row[0]
    cur.execute("SELECT functional_role, topology_tag FROM dcu_lexicon WHERE root = ?", (root,))
    row = cur.fetchone()
    conn.close()
    if row:
        return row[0]
    return None


def get_full_entry(db_path, root):
    """Return full lexicon entry dict for a root."""
    conn = sqlite3.connect(db_path)
    cur = conn.cursor()
    cur.execute("SELECT root, functional_role, topology_tag, notes FROM dcu_lexicon WHERE root = ?", (root,))
    row = cur.fetchone()
    conn.close()
    if row:
        return {
            "root": row[0],
            "functional_role": row[1],
            "topology_tag": row[2],
            "notes": row[3],
        }
    return None


def add_override(db_path, root, functional_role, reason=""):
    """User override for any functional role."""
    conn = sqlite3.connect(db_path)
    cur = conn.cursor()
    cur.execute("""
        INSERT OR REPLACE INTO user_overrides (root, functional_role, reason)
        VALUES (?, ?, ?)
    """, (root, functional_role, reason))
    conn.commit()
    conn.close()


def list_lexicon(db_path, topology_tag=None, limit=100):
    """List lexicon entries, optionally filtered by topology tag."""
    conn = sqlite3.connect(db_path)
    cur = conn.cursor()
    if topology_tag:
        cur.execute("""
            SELECT root, functional_role, topology_tag FROM dcu_lexicon
            WHERE topology_tag = ? ORDER BY root LIMIT ?
        """, (topology_tag, limit))
    else:
        cur.execute("""
            SELECT root, functional_role, topology_tag FROM dcu_lexicon
            ORDER BY root LIMIT ?
        """, (limit,))
    rows = cur.fetchall()
    conn.close()
    return rows


if __name__ == "__main__":
    print(f"Starter lexicon contains {len(STARTER_LEXICON)} roots.")
