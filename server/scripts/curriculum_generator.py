from typing import Dict, List


def _slug(section_prefix: str, idx: int, title: str) -> str:
    clean = "".join(c if c.isalnum() else "-" for c in title.lower()).strip("-")
    while "--" in clean:
        clean = clean.replace("--", "-")
    return f"{section_prefix}-{idx:02d}-{clean}"


def _build_module(
    section: str,
    prefix: str,
    order: int,
    title: str,
    difficulty: str,
    summary: str,
    objectives: List[str],
    concepts: List[Dict],
    formulas: List[Dict],
    examples: List[Dict],
    practice: List[Dict],
) -> Dict:
    return {
        "title": title,
        "slug": _slug(prefix, order, title),
        "section": section,
        "difficulty": difficulty,
        "description": summary,
        "estimated_minutes": 45,
        "order": order,
        "learning_objectives": objectives,
        "introduction": (
            f"{title} is a high-frequency topic in {section} for campus placement and competitive exams. "
            f"{summary}\n\n"
            "This module starts from beginner definitions, breaks down core rules into structured topics, "
            "provides step-by-step solved examples (Easy to Advanced), 10 interactive practice MCQs, and homework."
        ),
        "concepts": concepts,
        "formulas_and_shortcuts": formulas,
        "solved_examples": examples,
        "practice_questions": practice,
    }


def _default_qa_content(idx: int, title: str, rule_a: str, formula_a: str, formula_b: str) -> tuple:
    p = f"qa{idx:02d}"
    concepts = [
        {
            "id": f"{p}-c1",
            "title": f"1. Core Fundamentals of {title}",
            "summary": f"Beginner definitions and key terminology for {title}.",
            "explanation": f"{rule_a}\n\nAlways identify the given quantities, target unknown, and unit consistency before applying shortcuts.",
            "example": f"Write down the base ratio or equation for {title} first, then substitute values cleanly.",
            "table_headers": ["Step", "Action", "Purpose"],
            "table_rows": [
                ["1", "Identify knowns & unknowns", "Prevent misreading"],
                ["2", "Apply core formula / ratio", "Fast setup"],
                ["3", "Verify units & reasonableness", "Avoid trap options"],
            ],
        },
        {
            "id": f"{p}-c2",
            "title": f"2. Standard Methods & Problem Patterns",
            "summary": "Recognizing common exam variations and avoiding calculation traps.",
            "explanation": f"Most {title} questions in placement tests test 2–3 standard relationships. Converting percentages or ratios into simple fractions speeds up mental arithmetic.",
            "example": "Check whether values scale directly or inversely before cross-multiplying.",
            "table_headers": [],
            "table_rows": [],
        },
        {
            "id": f"{p}-c3",
            "title": f"3. Exam Shortcuts & Verification",
            "summary": "Time-saving elimination and approximation checks.",
            "explanation": "Use unit-digit checks, divisibility checks, or back-substitution from options when algebraic setup looks lengthy.",
            "example": "Test option B or C first when options are sorted numerically.",
            "table_headers": [],
            "table_rows": [],
        },
    ]
    formulas = [
        {"id": f"{p}-f1", "title": "Primary Formula", "formula": formula_a, "note": f"Core relation used in {title}."},
        {"id": f"{p}-f2", "title": "Quick Shortcut", "formula": formula_b, "note": "Useful for timed placement tests."},
        {"id": f"{p}-f3", "title": "Fraction & Percentage Bridge", "formula": "1/2 = 50%, 1/3 = 33.33%, 1/4 = 25%, 1/5 = 20%, 1/6 = 16.67%, 1/8 = 12.5%", "note": "Converts ratio/percentage steps into fast mental arithmetic."},
        {"id": f"{p}-f4", "title": "Verification & Elimination", "formula": "Check unit digit, divisibility, and option range bounds before full expansion.", "note": f"Saves 20–30 seconds per {title} problem."},
    ]
    examples = [
        {"id": f"{p}-e1", "difficulty": "Easy", "question": f"[Easy] Basic application in {title}: Find the result when base = 100 and rate = 20%.", "steps": ["Identify base = 100 and rate = 20%.", "Compute 20% of 100 = 20.", "Add to base: 100 + 20 = 120."], "answer": "120", "explanation": "Direct percentage scaling gives 120."},
        {"id": f"{p}-e2", "difficulty": "Easy", "question": f"[Easy] Direct ratio check for {title}: Divide 150 in the ratio 2 : 3.", "steps": ["Total parts = 2 + 3 = 5.", "One part = 150 / 5 = 30.", "Shares = 2×30 = 60 and 3×30 = 90."], "answer": "60 and 90", "explanation": "Splitting by total ratio parts keeps arithmetic exact."},
        {"id": f"{p}-e3", "difficulty": "Intermediate", "question": f"[Intermediate] Two-step problem in {title}: A value increases by 25% and then decreases by 20%. Find net change.", "steps": ["Start with 100.", "After +25%: 125.", "After -20%: 125 × 0.8 = 100."], "answer": "0% (No net change)", "explanation": "Successive +25% and -20% cancel out exactly."},
        {"id": f"{p}-e4", "difficulty": "Intermediate", "question": f"[Intermediate] Average/rate problem in {title}: If 4 items cost Rs. 240, what is the cost of 7 items?", "steps": ["Unit cost = 240 / 4 = Rs. 60.", "Cost of 7 items = 7 × 60 = Rs. 420."], "answer": "Rs. 420", "explanation": "Unitary method solves proportional problems reliably."},
        {"id": f"{p}-e5", "difficulty": "Advanced", "question": f"[Advanced] Multi-condition problem in {title}: Two quantities are in ratio 3:5 and their sum is 160. Find their difference.", "steps": ["Total parts = 3 + 5 = 8 -> 1 part = 160/8 = 20.", "Difference = (5 - 3) parts = 2 × 20 = 40."], "answer": "40", "explanation": "Working in ratio parts avoids solving for both values separately."},
    ]
    practice = [
        {"id": f"{p}-p1", "difficulty": "Easy", "question": f"({title}) What is 15% of 200?", "options": ["25", "30", "35", "40"], "correct_index": 1, "explanation": "15% of 200 = (15/100) × 200 = 30."},
        {"id": f"{p}-p2", "difficulty": "Easy", "question": f"({title}) Simplify the ratio 36 : 48.", "options": ["2:3", "3:4", "4:5", "5:6"], "correct_index": 1, "explanation": "Divide both terms by their HCF (12): 36/12 : 48/12 = 3:4."},
        {"id": f"{p}-p3", "difficulty": "Easy", "question": f"({title}) If 5 notebooks cost Rs. 125, find the cost of 8 notebooks.", "options": ["Rs. 180", "Rs. 200", "Rs. 210", "Rs. 225"], "correct_index": 1, "explanation": "Unit cost = 25; 8 × 25 = Rs. 200."},
        {"id": f"{p}-p4", "difficulty": "Easy", "question": f"({title}) Find the average of 12, 18, 24, and 30.", "options": ["20", "21", "22", "24"], "correct_index": 1, "explanation": "Sum = 84; 84 / 4 = 21."},
        {"id": f"{p}-p5", "difficulty": "Intermediate", "question": f"({title}) A number increased by 20% becomes 180. Find the original number.", "options": ["140", "144", "150", "160"], "correct_index": 2, "explanation": "1.20 × x = 180 => x = 180 / 1.2 = 150."},
        {"id": f"{p}-p6", "difficulty": "Intermediate", "question": f"({title}) Find the HCF of 24 and 36.", "options": ["6", "8", "12", "18"], "correct_index": 2, "explanation": "12 is the greatest number dividing both 24 and 36."},
        {"id": f"{p}-p7", "difficulty": "Intermediate", "question": f"({title}) A train covers 180 km in 3 hours. Find its speed in m/s.", "options": ["15 m/s", "16.67 m/s", "18 m/s", "20 m/s"], "correct_index": 1, "explanation": "Speed = 60 km/h = 60 × 5/18 = 50/3 ≈ 16.67 m/s."},
        {"id": f"{p}-p8", "difficulty": "Intermediate", "question": f"({title}) Find simple interest on Rs. 2000 at 5% p.a. for 3 years.", "options": ["Rs. 250", "Rs. 300", "Rs. 350", "Rs. 400"], "correct_index": 1, "explanation": "SI = (2000 × 5 × 3)/100 = Rs. 300."},
        {"id": f"{p}-p9", "difficulty": "Advanced", "question": f"({title}) Two successive increases of 10% and 10% equal a single increase of:", "options": ["20%", "21%", "22%", "19%"], "correct_index": 1, "explanation": "10 + 10 + (10×10)/100 = 21%."},
        {"id": f"{p}-p10", "difficulty": "Advanced", "question": f"({title}) If A:B = 2:3 and B:C = 4:5, find A:B:C.", "options": ["8:12:15", "6:12:15", "8:10:15", "4:6:10"], "correct_index": 0, "explanation": "Make B common (12): A:B = 8:12, B:C = 12:15 => 8:12:15."},
    ]
    return concepts, formulas, examples, practice


QA_TOPICS = [
    ("Number System", "Beginner", "Number classification, divisibility rules (2–11), unit-digit cyclicity, and remainders.", "Dividend = Divisor × Quotient + Remainder", "HCF(a,b) × LCM(a,b) = a × b"),
    ("HCF and LCM", "Beginner", "Prime factorization, Euclidean division, and LCM/HCF of fractions.", "HCF of Fractions = HCF(Num) / LCM(Den)", "LCM of Fractions = LCM(Num) / HCF(Den)"),
    ("Decimal Fractions", "Beginner", "Converting recurring decimals, place value operations, and fraction comparisons.", "0.abab... = ab / 99", "Compare a/b vs c/d via cross-products a×d vs b×c"),
    ("Simplification", "Beginner", "BODMAS order of operations, surds, indices, and algebraic identities.", "(a + b)² = a² + 2ab + b²", "a² - b² = (a - b)(a + b)"),
    ("Percentages", "Beginner", "Fraction-to-percentage equivalents, percentage change, and successive percent shifts.", "Percent Change = ((New - Old) / Old) × 100", "Net % = x + y + (xy / 100)"),
    ("Profit, Loss and Discounts", "Intermediate", "Cost price, selling price, marked price, margin %, and successive discounts.", "Profit % = ((SP - CP) / CP) × 100", "SP = MP × (1 - Discount%/100)"),
    ("Simple and Compound Interest", "Intermediate", "Linear SI growth vs. compounding annual/half-yearly interest and CI–SI difference.", "SI = (P × R × T) / 100", "CI_2yr - SI_2yr = P × (R / 100)²"),
    ("Ratios, Proportions and Variations", "Beginner", "Combining ratios, direct/inverse variation, and proportional distribution.", "a:b = c:d => a×d = b×c", "Mean proportional of a, b = √(ab)"),
    ("Partnership", "Intermediate", "Simple and compound partnerships based on capital × time product.", "Profit Ratio = (C1 × T1) : (C2 × T2)", "Active partner salary is deducted before profit split"),
    ("Ages", "Beginner", "Linear age equations, constant age difference, and past/future ratio shifts.", "Age difference (A - B) stays constant over time", "Set present age as x and shift ±t years"),
    ("Averages", "Beginner", "Arithmetic mean, weighted average, and replacement/inclusion shortcuts.", "Average = Sum of Observations / Count", "New Avg change = Difference / New Count"),
    ("Alligations and Mixtures", "Intermediate", "Rule of alligation for mixing two prices/concentrations and repeated dilution.", "Cheap : Dear = (D - Mean) : (Mean - C)", "Final Conc = Initial × (1 - Replaced/Total)^n"),
    ("Time and Work", "Intermediate", "Work-rate reciprocals, LCM unit-work method, pipes & cisterns, and efficiency ratios.", "Work = Rate × Time", "A & B together = (ab) / (a + b) days"),
    ("Time, Speed and Distance", "Intermediate", "Average speed, relative speed, and unit conversions (km/h ↔ m/s).", "Distance = Speed × Time", "1 km/h = 5/18 m/s; Avg Speed = 2ab/(a+b)"),
    ("Trains, Boats and Streams, Races", "Advanced", "Train crossing length sums, upstream/downstream speeds, and head-start races.", "Downstream = u + v; Upstream = u - v", "Boat speed u = (D + U)/2; Stream v = (D - U)/2"),
    ("Permutation and Combination", "Advanced", "Fundamental counting principle, nPr arrangements, nCr selections, and circular permutations.", "nPr = n! / (n - r)!", "nCr = n! / (r! × (n - r)!)"),
    ("Probability", "Advanced", "Sample spaces, independent/mutually exclusive events, dice, cards, and conditional odds.", "P(E) = Favourable / Total Outcomes", "P(A or B) = P(A) + P(B) - P(A and B)"),
    ("Data Interpretation", "Intermediate", "Reading bar charts, pie charts, line graphs, and percentage growth tables rapidly.", "% Growth = ((Current - Base) / Base) × 100", "1% of Pie = 3.6°"),
    ("Mensuration", "Intermediate", "Area, perimeter, surface area, and volume of 2D polygons, circles, cylinders, cones, and spheres.", "Circle Area = πr²; Circumference = 2πr", "Cylinder Vol = πr²h; Sphere Vol = (4/3)πr³"),
]

LR_TOPICS = [
    ("Blood Relations", "Beginner", "Family tree diagrams, generational levels, and coded relationship expressions.", "Gen +1: Parents/Uncle/Aunt; Gen 0: Siblings/Cousins; Gen -1: Children", "Break 'A's father's only son' from the end backward"),
    ("Direction Sense Test", "Beginner", "Cardinal & intercardinal turns, shadow positions at sunrise/sunset, and Pythagoras shortest path.", "Shortest Distance = √(ΔX² + ΔY²)", "Morning shadows fall West; evening shadows fall East"),
    ("Series", "Beginner", "Arithmetic, geometric, alternating, prime, and square/cube difference number/letter series.", "Check 1st differences, then 2nd differences", "Alternating series split odd and even positions"),
    ("Coding and Decoding", "Beginner", "Letter shifts (+k/-k), reverse alphabet pairs (A↔Z), and symbol/number substitution.", "EJOTY = 5, 10, 15, 20, 25", "Opposite letter index sum = 27 (e.g., A=1, Z=26)"),
    ("Analogy", "Beginner", "Word, number, and letter-cluster relationships (cause-effect, tool-worker, degree).", "Identify exact relation A : B before testing C : ?", "Check squares/cubes ± k in number analogies"),
    ("Seating Arrangement", "Intermediate", "Linear, double-row, and circular (inward/outward) seating constraint diagrams.", "Inward circle: Left = Clockwise, Right = Counter-clockwise", "Place definite clues first, then link relative neighbors"),
    ("Data Arrangement", "Intermediate", "Multi-attribute scheduling, floor puzzles, and tabular constraint elimination.", "Build a grid with fixed anchor column (floors/days)", "Mark negative clues (×) to narrow remaining slots"),
    ("Clocks", "Intermediate", "Hour-minute hand angle formula, mirror time, and coincidence/right-angle counts.", "Angle θ = |30H - 5.5M|", "Hands coincide 11 times in 12 hours (22 times in 24h)"),
    ("Calendars", "Intermediate", "Odd days concept, leap-year rules (4 & 400), and weekday shift calculations.", "Normal year = 1 odd day; Leap year = 2 odd days", "Century odd days: 100->5, 200->3, 300->1, 400->0"),
    ("Syllogisms", "Intermediate", "Venn diagrams for All/Some/No/Some-Not statements and Either-Or complementary pairs.", "All A are B + All B are C => All A are C", "Some + Some yields no definite bridge"),
    ("Data Sufficiency", "Advanced", "Evaluating whether Statement I alone, II alone, or both together suffice to answer uniquely.", "Check Statement I independently BEFORE reading II", "A unique 'Yes/No' or single value counts as sufficient"),
    ("Cubes", "Intermediate", "Painted cube cuts: 3-face (corners), 2-face (edges), 1-face (faces), and 0-face (interior) counts.", "3-face = 8; 2-face = 12(n-2)", "1-face = 6(n-2)²; 0-face = (n-2)³"),
    ("Visual Reasoning", "Intermediate", "Mirror/water images, paper folding, figure matrix rotations, and embedded shapes.", "Track one reference corner's 90°/45° rotation step-by-step", "Mirror flips Left↔Right; Water flips Top↔Bottom"),
    ("Cryptarithmetic", "Advanced", "Assigning unique digits (0–9) to letters in addition/multiplication puzzles with carry logic.", "Leading letters cannot be 0", "Analyze rightmost units column & maximum carry first"),
]

VA_TOPICS = [
    ("Articles", "Beginner", "Definite ('the') vs. indefinite ('a', 'an') article usage based on vowel sound and specificity.", "Use 'an' before vowel SOUNDS (an hour, an MBA)", "Use 'the' for unique, superlative, and previously mentioned nouns"),
    ("Prepositions", "Beginner", "Prepositions of time (at/on/in), place, direction, and fixed verb-preposition collocations.", "AT = exact time/point; ON = days/surfaces; IN = months/enclosed spaces", "Fixed pairs: senior TO, abstain FROM, insist ON"),
    ("Tenses", "Beginner", "12 tense forms, sequence of tenses, since/for usage, and conditional clauses.", "Since = point in time; For = duration", "3rd Conditional: If + Past Perfect, would have + V3"),
    ("Subject-Verb Agreement", "Intermediate", "Matching singular/plural verbs with collective nouns, 'each/every', 'neither...nor', and phrases.", "'Each/Every/One of' always take a singular verb", "With 'neither...nor', verb agrees with the nearer subject"),
    ("Vocabulary & Idioms", "Intermediate", "High-frequency synonyms, antonyms, contextual word choice, one-word substitutions, and idioms.", "Check root words & prefixes (bene=good, mal=bad)", "Eliminate options with opposite tone first"),
    ("Error Detection", "Intermediate", "Spotting grammatical, modifier, parallelism, and redundancy errors across segmented sentences.", "Check Subject-Verb -> Tense -> Preposition -> Parallelism", "Avoid double negatives ('hardly...not') and 'despite of'"),
    ("Sentence Correction", "Intermediate", "Improving awkward phrasing, dangling modifiers, pronoun ambiguity, and conciseness.", "Modifiers must sit right next to the noun they describe", "Prefer active, parallel, concise phrasing"),
    ("Sentence Completion", "Intermediate", "Single/double-blank contextual logic using contrast and cause-effect clue words.", "Predict your own word before reading options", "Contrast clues ('although', 'yet') flip the blank's tone"),
    ("Reading Comprehension", "Advanced", "Main idea extraction, author tone, inference boundaries, and eliminating extreme answer traps.", "PRE: Preview Question -> Read Actively -> Eliminate Extremes", "Never choose 'always/never' unless explicitly stated in text"),
]


def _default_lr_content(idx: int, title: str, rule_a: str, f1: str, f2: str) -> tuple:
    p = f"lr{idx:02d}"
    concepts = [
        {
            "id": f"{p}-c1",
            "title": f"1. Core Rules of {title}",
            "summary": f"Foundational definitions and diagram conventions for {title}.",
            "explanation": f"{rule_a}\n\nDraw a clean visual sketch, table, or notation before jumping to conclusions.",
            "example": f"Always list definite clues first when solving {title} problems.",
            "table_headers": ["Rule", "Key Guideline"],
            "table_rows": [["Step 1", "Extract definite constraints"], ["Step 2", "Link relative clues"], ["Step 3", "Verify all conditions"]],
        },
        {
            "id": f"{p}-c2",
            "title": f"2. Pattern Recognition & Edge Cases",
            "summary": "Handling tricky inversions, hidden assumptions, and multi-step chains.",
            "explanation": "Carefully distinguish between 'must be true' and 'could be true'. Never assume unstated gender or direction.",
            "example": "Check clockwise vs. counter-clockwise orientation explicitly.",
            "table_headers": [],
            "table_rows": [],
        },
    ]
    formulas = [
        {"id": f"{p}-f1", "title": "Core Logic Rule", "formula": f1, "note": f"Primary method for {title}."},
        {"id": f"{p}-f2", "title": "Shortcut / Trap Guard", "formula": f2, "note": "Prevents common exam errors."},
        {"id": f"{p}-f3", "title": "Visual / Diagram Strategy", "formula": "Anchor definite clues first -> map relative links -> eliminate impossible branches.", "note": f"Essential for solving {title} accurately under time pressure."},
        {"id": f"{p}-f4", "title": "Alphabet & Direction Reference", "formula": "EJOTY = 5, 10, 15, 20, 25 • Reverse pair sum = 27 • Clockwise Left (inward)", "note": "Quick lookup for coding, series, and arrangement checks."},
    ]
    examples = [
        {"id": f"{p}-e1", "difficulty": "Easy", "question": f"[Easy] ({title}) Find the next term: 4, 9, 14, 19, ?", "steps": ["Difference between consecutive terms is +5.", "19 + 5 = 24."], "answer": "24", "explanation": "Constant arithmetic step of +5."},
        {"id": f"{p}-e2", "difficulty": "Easy", "question": f"[Easy] ({title}) Walk 6 km North, then 8 km East. Find shortest distance from start.", "steps": ["North and East form a right angle.", "√(6² + 8²) = √100 = 10 km."], "answer": "10 km", "explanation": "Pythagorean triple 6-8-10."},
        {"id": f"{p}-e3", "difficulty": "Intermediate", "question": f"[Intermediate] ({title}) If CAT is coded as DBU, how is DOG coded?", "steps": ["Each letter shifts +1: C->D, A->B, T->U.", "Apply +1 to DOG: D->E, O->P, G->H."], "answer": "EPH", "explanation": "Uniform +1 forward alphabet shift."},
        {"id": f"{p}-e4", "difficulty": "Intermediate", "question": f"[Intermediate] ({title}) In a row of 30 students, Ravi is 12th from the left. Find his rank from right.", "steps": ["Rank from right = Total - Left + 1.", "30 - 12 + 1 = 19th."], "answer": "19th", "explanation": "Add 1 so Ravi isn't subtracted twice."},
        {"id": f"{p}-e5", "difficulty": "Advanced", "question": f"[Advanced] ({title}) All A are B. No B is C. Does 'No A is C' follow?", "steps": ["A lies completely inside B.", "B has zero overlap with C."], "answer": "Yes, definitely follows", "explanation": "All + No guarantees No A is C."},
    ]
    practice = [
        {"id": f"{p}-p1", "difficulty": "Easy", "question": f"({title}) Find the next number: 3, 7, 11, 15, ?", "options": ["18", "19", "20", "21"], "correct_index": 1, "explanation": "Each term increases by +4: 15 + 4 = 19."},
        {"id": f"{p}-p2", "difficulty": "Easy", "question": f"({title}) Walk 3 km North and 4 km East. Shortest distance?", "options": ["5 km", "6 km", "7 km", "8 km"], "correct_index": 0, "explanation": "√(3² + 4²) = 5 km."},
        {"id": f"{p}-p3", "difficulty": "Easy", "question": f"({title}) In a row of 20, Aman is 7th from left. Position from right?", "options": ["13th", "14th", "15th", "12th"], "correct_index": 1, "explanation": "20 - 7 + 1 = 14th."},
        {"id": f"{p}-p4", "difficulty": "Easy", "question": f"({title}) If PEN is coded as QFO (+1 shift), how is BOX coded?", "options": ["CPY", "CQY", "BPY", "DPZ"], "correct_index": 0, "explanation": "B+1=C, O+1=P, X+1=Y -> CPY."},
        {"id": f"{p}-p5", "difficulty": "Intermediate", "question": f"({title}) What is the angle between clock hands at 3:00?", "options": ["60°", "90°", "120°", "150°"], "correct_index": 1, "explanation": "3 × 30° = 90°."},
        {"id": f"{p}-p6", "difficulty": "Intermediate", "question": f"({title}) All pens are books. All books are papers. Conclusion?", "options": ["All papers are pens", "All pens are papers", "No pen is paper", "None"], "correct_index": 1, "explanation": "All + All gives All pens are papers."},
        {"id": f"{p}-p7", "difficulty": "Intermediate", "question": f"({title}) A is B's father. B is C's mother. How is A related to C?", "options": ["Uncle", "Grandfather", "Brother", "Father"], "correct_index": 1, "explanation": "A is C's mother's father (maternal grandfather)."},
        {"id": f"{p}-p8", "difficulty": "Intermediate", "question": f"({title}) Odd one out: Square, Triangle, Circle, Cube.", "options": ["Square", "Triangle", "Circle", "Cube"], "correct_index": 3, "explanation": "Cube is a 3D solid; the others are 2D shapes."},
        {"id": f"{p}-p9", "difficulty": "Advanced", "question": f"({title}) If 1st Jan of a non-leap year is Monday, what day is 1st Jan next year?", "options": ["Monday", "Tuesday", "Wednesday", "Sunday"], "correct_index": 1, "explanation": "A non-leap year has 1 odd day, so Monday + 1 = Tuesday."},
        {"id": f"{p}-p10", "difficulty": "Advanced", "question": f"({title}) A 3×3×3 painted cube is cut into 27 small cubes. How many have 3 faces painted?", "options": ["4", "6", "8", "12"], "correct_index": 2, "explanation": "Only the 8 corner cubes have 3 faces painted."},
    ]
    return concepts, formulas, examples, practice


def _default_va_content(idx: int, title: str, rule_a: str, f1: str, f2: str) -> tuple:
    p = f"va{idx:02d}"
    concepts = [
        {
            "id": f"{p}-c1",
            "title": f"1. Grammar & Usage Rules for {title}",
            "summary": f"Core definitions and standard usage patterns in {title}.",
            "explanation": f"{rule_a}\n\nAlways read the complete sentence to check subject, tense, and contextual tone before choosing an answer.",
            "example": "Incorrect: 'He is senior than me.' -> Correct: 'He is senior to me.'",
            "table_headers": ["Pattern", "Correct Usage", "Common Trap"],
            "table_rows": [
                ["Each / Every", "Takes singular verb (is/has)", "Using plural verb"],
                ["Neither...nor", "Agrees with nearer subject", "Always using singular"],
                ["Despite", "Never followed by 'of'", "Writing 'Despite of'"],
            ],
        },
        {
            "id": f"{p}-c2",
            "title": f"2. Error Spotting & Elimination Strategy",
            "summary": "How to eliminate distractors in placement verbal sections.",
            "explanation": "Check subject-verb agreement first, followed by tense consistency, preposition pairing, and parallelism.",
            "example": "Look for clue words like 'however', 'since', 'unless', and 'although'.",
            "table_headers": [],
            "table_rows": [],
        },
    ]
    formulas = [
        {"id": f"{p}-f1", "title": "Primary Rule", "formula": f1, "note": f"Key guideline for {title}."},
        {"id": f"{p}-f2", "title": "Exam Check", "formula": f2, "note": "Double-check before confirming."},
        {"id": f"{p}-f3", "title": "4-Step Grammar Audit", "formula": "Subject-Verb Agreement -> Tense Consistency -> Preposition Collocation -> Parallelism", "note": f"Systematic checklist for {title} questions."},
        {"id": f"{p}-f4", "title": "Context & Tone Rule", "formula": "Contrast words (although, yet, despite) reverse tone; cause words (since, therefore) preserve tone.", "note": "Helps eliminate distractors in sentence completion & RC."},
    ]
    examples = [
        {"id": f"{p}-e1", "difficulty": "Easy", "question": f"[Easy] ({title}) Fill in the blank: 'She is ___ honest leader.'", "steps": ["'Honest' starts with a silent 'h', giving a vowel sound.", "Use 'an' before vowel sounds."], "answer": "an", "explanation": "Article choice depends on sound, not spelling."},
        {"id": f"{p}-e2", "difficulty": "Easy", "question": f"[Easy] ({title}) Choose the correct verb: 'Each of the players ___ ready.'", "steps": ["Subject is 'Each' (singular).", "Singular subject takes 'is'."], "answer": "is", "explanation": "'Each of + plural noun' takes a singular verb."},
        {"id": f"{p}-e3", "difficulty": "Intermediate", "question": f"[Intermediate] ({title}) Correct: 'He has been studying here from 2022.'", "steps": ["2022 is a specific starting point in time.", "Replace 'from' with 'since'."], "answer": "He has been studying here since 2022.", "explanation": "Present perfect continuous uses 'since' for point-in-time."},
        {"id": f"{p}-e4", "difficulty": "Intermediate", "question": f"[Intermediate] ({title}) Spot the error: 'Neither the coach nor the players was present.'", "steps": ["Nearer subject is 'players' (plural).", "Replace 'was' with 'were'."], "answer": "were", "explanation": "Verb agrees with the nearer subject in 'neither...nor'."},
        {"id": f"{p}-e5", "difficulty": "Advanced", "question": f"[Advanced] ({title}) Correct: 'I look forward to meet you soon.'", "steps": ["In 'look forward to', 'to' is a preposition.", "Prepositions take a gerund (-ing form)."], "answer": "meeting", "explanation": "'Look forward to meeting' is grammatically standard."},
    ]
    practice = [
        {"id": f"{p}-p1", "difficulty": "Easy", "question": f"({title}) Choose the correct article: 'He works at ___ university.'", "options": ["a", "an", "the", "no article"], "correct_index": 0, "explanation": "'University' begins with a 'yu' consonant sound, so 'a' is used."},
        {"id": f"{p}-p2", "difficulty": "Easy", "question": f"({title}) Fill in: 'She congratulated him ___ his success.'", "options": ["for", "on", "at", "with"], "correct_index": 1, "explanation": "'Congratulate' takes the preposition 'on'."},
        {"id": f"{p}-p3", "difficulty": "Easy", "question": f"({title}) Choose the synonym of 'Lucid':", "options": ["Vague", "Clear", "Obscure", "Harsh"], "correct_index": 1, "explanation": "'Lucid' means clear and easy to understand."},
        {"id": f"{p}-p4", "difficulty": "Easy", "question": f"({title}) Choose the antonym of 'Abundant':", "options": ["Plentiful", "Ample", "Scarce", "Rich"], "correct_index": 2, "explanation": "'Scarce' is the opposite of 'Abundant'."},
        {"id": f"{p}-p5", "difficulty": "Intermediate", "question": f"({title}) 'One of my friends ___ moving to Pune.'", "options": ["are", "is", "were", "have"], "correct_index": 1, "explanation": "Subject is 'One' (singular), so 'is' is correct."},
        {"id": f"{p}-p6", "difficulty": "Intermediate", "question": f"({title}) 'Hardly had we arrived ___ it started raining.'", "options": ["than", "when", "then", "that"], "correct_index": 1, "explanation": "'Hardly...when' is the correct correlative pair."},
        {"id": f"{p}-p7", "difficulty": "Intermediate", "question": f"({title}) 'Please abstain ___ making noise.'", "options": ["to", "from", "of", "with"], "correct_index": 1, "explanation": "'Abstain' is followed by 'from'."},
        {"id": f"{p}-p8", "difficulty": "Intermediate", "question": f"({title}) Choose the correctly spelled word:", "options": ["Accommodate", "Acommodate", "Accomodate", "Acomodate"], "correct_index": 0, "explanation": "'Accommodate' has double 'c' and double 'm'."},
        {"id": f"{p}-p9", "difficulty": "Advanced", "question": f"({title}) 'If I ___ you, I would start revising early.'", "options": ["am", "was", "were", "be"], "correct_index": 2, "explanation": "Subjunctive conditional uses 'were' after 'If I'."},
        {"id": f"{p}-p10", "difficulty": "Advanced", "question": f"({title}) 'No sooner did the bell ring ___ the students stood up.'", "options": ["when", "than", "then", "that"], "correct_index": 1, "explanation": "'No sooner...than' is the standard grammatical pairing."},
    ]
    return concepts, formulas, examples, practice


def build_all_42_modules() -> List[Dict]:
    modules: List[Dict] = []

    for idx, (title, diff, summary, f1, f2) in enumerate(QA_TOPICS, start=1):
        c, f, e, p = _default_qa_content(idx, title, summary, f1, f2)
        modules.append(
            _build_module(
                "Quantitative Aptitude",
                "qa",
                idx,
                title,
                diff,
                summary,
                [f"Understand core definitions in {title}", f"Apply shortcuts to solve {title} MCQs accurately"],
                c,
                f,
                e,
                p,
            )
        )

    for idx, (title, diff, summary, f1, f2) in enumerate(LR_TOPICS, start=1):
        c, f, e, p = _default_lr_content(idx, title, summary, f1, f2)
        modules.append(
            _build_module(
                "Logical Reasoning",
                "lr",
                idx,
                title,
                diff,
                summary,
                [f"Master logical frameworks for {title}", f"Solve Easy to Advanced {title} puzzles step by step"],
                c,
                f,
                e,
                p,
            )
        )

    for idx, (title, diff, summary, f1, f2) in enumerate(VA_TOPICS, start=1):
        c, f, e, p = _default_va_content(idx, title, summary, f1, f2)
        modules.append(
            _build_module(
                "Verbal Ability",
                "va",
                idx,
                title,
                diff,
                summary,
                [f"Apply {title} rules in placement verbal tests", f"Identify and correct common errors in {title}"],
                c,
                f,
                e,
                p,
            )
        )

    return modules
