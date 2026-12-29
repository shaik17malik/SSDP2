from datetime import datetime, timezone
from typing import Dict, List


def _make_q(
    section: str,
    module_name: str,
    difficulty: str,
    question_text: str,
    options: List[str],
    correct_index: int,
    explanation: str,
    marks: int = 1,
) -> Dict:
    return {
        "section": section,
        "module_name": module_name,
        "difficulty": difficulty,
        "question_text": question_text,
        "options": options,
        "correct_index": correct_index,
        "explanation": explanation,
        "marks": marks,
        "image_url": None,
        "is_active": True,
        "created_at": datetime.now(timezone.utc),
    }


def generate_quantitative_questions() -> List[Dict]:
    questions: List[Dict] = []

    # 1. Divisibility & Remainder (15 questions)
    div_cases = [
        (3, 12, "Easy"), (4, 15, "Easy"), (5, 23, "Easy"), (6, 17, "Easy"), (7, 25, "Easy"),
        (8, 31, "Intermediate"), (9, 44, "Intermediate"), (11, 52, "Intermediate"), (12, 65, "Intermediate"), (13, 71, "Intermediate"),
        (14, 83, "Advanced"), (15, 97, "Advanced"), (17, 108, "Advanced"), (19, 121, "Advanced"), (23, 145, "Advanced"),
    ]
    for d, n, diff in div_cases:
        rem = n % d
        q_val = n // d
        mult = d * (q_val + 4) + rem
        opts = [str(rem), str((rem + 1) % d), str((rem + 2) % d), str((rem + 3) % d)]
        questions.append(
            _make_q(
                "Quantitative Aptitude",
                "Number System & Divisibility",
                diff,
                f"When {mult} is divided by {d}, what is the remainder?",
                opts,
                0,
                f"{mult} = {d} × {q_val + 4} + {rem}, so the remainder is {rem}.",
            )
        )

    # 2. Percentage Increase / Discount (20 questions)
    pct_cases = [
        (200, 10, "Easy"), (400, 15, "Easy"), (500, 20, "Easy"), (600, 25, "Easy"), (800, 12, "Easy"),
        (1000, 18, "Easy"), (1200, 15, "Easy"), (750, 20, "Intermediate"), (900, 30, "Intermediate"), (1500, 22, "Intermediate"),
        (1600, 25, "Intermediate"), (2000, 35, "Intermediate"), (2400, 15, "Intermediate"), (2500, 16, "Intermediate"),
        (3200, 25, "Advanced"), (3600, 15, "Advanced"), (4000, 28, "Advanced"), (4500, 20, "Advanced"), (5000, 14, "Advanced"), (6400, 15, "Advanced"),
    ]
    for base, pct, diff in pct_cases:
        ans = int(base * (100 + pct) / 100)
        opts = [str(ans - 20), str(ans), str(ans + 25), str(ans + 50)]
        questions.append(
            _make_q(
                "Quantitative Aptitude",
                "Percentages",
                diff,
                f"If a value of {base} is increased by {pct}%, what is the resulting value?",
                opts,
                1,
                f"{pct}% of {base} = {int(base * pct / 100)}. Adding to {base} gives {ans}.",
            )
        )

    # 3. Profit & Loss (15 questions)
    pl_cases = [
        (400, 20, "Easy"), (500, 10, "Easy"), (600, 25, "Easy"), (800, 15, "Easy"), (1000, 12, "Easy"),
        (1200, 20, "Intermediate"), (1500, 18, "Intermediate"), (1800, 15, "Intermediate"), (2000, 22, "Intermediate"), (2400, 25, "Intermediate"),
        (2800, 15, "Advanced"), (3000, 28, "Advanced"), (3500, 12, "Advanced"), (4200, 20, "Advanced"), (5000, 16, "Advanced"),
    ]
    for cp, profit_pct, diff in pl_cases:
        sp = int(cp * (100 + profit_pct) / 100)
        opts = [str(sp - 40), str(sp + 30), str(sp), str(sp + 80)]
        questions.append(
            _make_q(
                "Quantitative Aptitude",
                "Profit & Loss",
                diff,
                f"A trader buys an item for Rs. {cp} and sells it at a {profit_pct}% profit. What is the selling price (in Rs.)?",
                opts,
                2,
                f"SP = CP × (1 + {profit_pct}/100) = {cp} × {1 + profit_pct/100:.2f} = Rs. {sp}.",
            )
        )

    # 4. Simple Interest (15 questions)
    si_cases = [
        (1000, 5, 2, "Easy"), (1500, 6, 2, "Easy"), (2000, 5, 3, "Easy"), (2500, 8, 2, "Easy"), (3000, 4, 3, "Easy"),
        (3500, 6, 4, "Intermediate"), (4000, 7, 3, "Intermediate"), (4500, 8, 2, "Intermediate"), (5000, 9, 3, "Intermediate"), (6000, 5, 4, "Intermediate"),
        (7500, 8, 4, "Advanced"), (8000, 9, 5, "Advanced"), (9000, 7, 4, "Advanced"), (10000, 11, 3, "Advanced"), (12000, 6, 5, "Advanced"),
    ]
    for p, r, t, diff in si_cases:
        si = int((p * r * t) / 100)
        opts = [str(si - 50), str(si + 50), str(si + 100), str(si)]
        questions.append(
            _make_q(
                "Quantitative Aptitude",
                "Simple & Compound Interest",
                diff,
                f"Find the simple interest on Rs. {p} at {r}% per annum for {t} years.",
                opts,
                3,
                f"SI = (P × R × T) / 100 = ({p} × {r} × {t}) / 100 = Rs. {si}.",
            )
        )

    # 5. Speed, Time & Distance (15 questions)
    std_cases = [
        (45, 2, "Easy"), (50, 3, "Easy"), (60, 4, "Easy"), (70, 2, "Easy"), (55, 4, "Easy"),
        (65, 3, "Intermediate"), (75, 4, "Intermediate"), (80, 5, "Intermediate"), (90, 3, "Intermediate"), (48, 5, "Intermediate"),
        (72, 6, "Advanced"), (84, 5, "Advanced"), (96, 4, "Advanced"), (108, 3, "Advanced"), (64, 7, "Advanced"),
    ]
    for speed, hrs, diff in std_cases:
        dist = speed * hrs
        opts = [f"{dist} km", f"{dist + 15} km", f"{dist - 10} km", f"{dist + 30} km"]
        questions.append(
            _make_q(
                "Quantitative Aptitude",
                "Time, Speed & Distance",
                diff,
                f"A train travels at a uniform speed of {speed} km/h. How far does it travel in {hrs} hours?",
                opts,
                0,
                f"Distance = Speed × Time = {speed} × {hrs} = {dist} km.",
            )
        )

    # 6. Averages (15 questions)
    avg_cases = [
        (5, 18, "Easy"), (4, 22, "Easy"), (6, 15, "Easy"), (5, 24, "Easy"), (8, 12, "Easy"),
        (6, 28, "Intermediate"), (7, 21, "Intermediate"), (8, 25, "Intermediate"), (9, 19, "Intermediate"), (10, 32, "Intermediate"),
        (11, 27, "Advanced"), (12, 35, "Advanced"), (14, 26, "Advanced"), (15, 34, "Advanced"), (16, 41, "Advanced"),
    ]
    for count, avg, diff in avg_cases:
        total = count * avg
        opts = [str(total - count), str(total), str(total + count), str(total + 2 * count)]
        questions.append(
            _make_q(
                "Quantitative Aptitude",
                "Averages",
                diff,
                f"The average of {count} observations is {avg}. What is the sum of all {count} observations?",
                opts,
                1,
                f"Sum = Average × Count = {avg} × {count} = {total}.",
            )
        )

    # 7. Time & Work (15 questions)
    tw_cases = [
        (6, 12, "Easy"), (10, 15, "Easy"), (12, 24, "Easy"), (15, 30, "Easy"), (20, 30, "Easy"),
        (12, 36, "Intermediate"), (18, 36, "Intermediate"), (15, 60, "Intermediate"), (20, 60, "Intermediate"), (24, 48, "Intermediate"),
        (21, 42, "Advanced"), (28, 56, "Advanced"), (30, 45, "Advanced"), (36, 72, "Advanced"), (40, 60, "Advanced"),
    ]
    for a, b, diff in tw_cases:
        # LCM-friendly pairs or exact fraction
        num = a * b
        den = a + b
        if num % den == 0:
            ans_str = f"{num // den} days"
            wrong1 = f"{(num // den) + 2} days"
            wrong2 = f"{(num // den) + 4} days"
            wrong3 = f"{max(1, (num // den) - 1)} days"
        else:
            val = round(num / den, 1)
            ans_str = f"{val} days"
            wrong1 = f"{round(val + 1.5, 1)} days"
            wrong2 = f"{round(val + 3.0, 1)} days"
            wrong3 = f"{round(max(1.0, val - 1.2), 1)} days"
        questions.append(
            _make_q(
                "Quantitative Aptitude",
                "Time & Work",
                diff,
                f"Person A can complete a task in {a} days and Person B can complete it in {b} days. Working together, in how many days will they finish?",
                [wrong1, wrong2, ans_str, wrong3],
                2,
                f"Combined rate = 1/{a} + 1/{b} = {a + b}/{a * b}, so total time = {a * b}/{a + b} = {ans_str}.",
            )
        )

    return questions


def generate_logical_reasoning_questions() -> List[Dict]:
    questions: List[Dict] = []

    # 1. Arithmetic & Geometric Number Series (30 questions)
    for idx in range(1, 16):
        start = idx * 3 + 2
        step = idx + 4
        seq = [start + step * k for k in range(5)]
        ans = start + step * 5
        diff = "Easy" if idx <= 5 else "Intermediate" if idx <= 10 else "Advanced"
        questions.append(
            _make_q(
                "Logical Reasoning",
                "Number Series",
                diff,
                f"Find the next number in the series: {', '.join(map(str, seq))}, ?",
                [str(ans), str(ans + 2), str(ans - 3), str(ans + step)],
                0,
                f"Each term increases by a constant difference of +{step}. So {seq[-1]} + {step} = {ans}.",
            )
        )

    for idx in range(1, 16):
        a = idx + 1
        seq = [a + k * (k + 1) // 2 for k in range(5)]
        ans = a + 5 * 6 // 2
        diff = "Easy" if idx <= 5 else "Intermediate" if idx <= 10 else "Advanced"
        questions.append(
            _make_q(
                "Logical Reasoning",
                "Number Series",
                diff,
                f"Identify the missing term in the pattern: {', '.join(map(str, seq))}, ?",
                [str(ans - 1), str(ans), str(ans + 2), str(ans + 4)],
                1,
                f"Differences between consecutive terms increase by +1 (+1, +2, +3, +4, +5). Adding +5 to {seq[-1]} gives {ans}.",
            )
        )

    # 2. Letter Shift Coding-Decoding (25 questions)
    alphabet = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
    words = [
        "CAT", "DOG", "PEN", "SUN", "MAP", "BOX", "RED", "TOP", "WIN", "KEY",
        "STAR", "MIND", "TEAM", "BOOK", "LAMP", "GOAL", "CODE", "PLAY", "WORK", "PLAN",
        "LOGIC", "SKILL", "SMART", "BRAIN", "FOCUS",
    ]
    for idx, word in enumerate(words):
        shift = (idx % 4) + 1
        encoded = "".join(alphabet[(alphabet.index(ch) + shift) % 26] for ch in word)
        wrong1 = "".join(alphabet[(alphabet.index(ch) + shift + 1) % 26] for ch in word)
        wrong2 = "".join(alphabet[(alphabet.index(ch) + shift + 2) % 26] for ch in word)
        wrong3 = "".join(alphabet[(alphabet.index(ch) - shift) % 26] for ch in word)
        diff = "Easy" if len(word) == 3 else "Intermediate" if len(word) == 4 else "Advanced"
        questions.append(
            _make_q(
                "Logical Reasoning",
                "Coding & Decoding",
                diff,
                f"In a certain code, every letter is shifted forward by {shift} position(s) in the English alphabet. How is '{word}' written in that code?",
                [wrong1, wrong2, encoded, wrong3],
                2,
                f"Shifting each letter of '{word}' forward by +{shift} gives '{encoded}'.",
            )
        )

    # 3. Direction Sense (20 questions)
    dir_cases = [
        (3, 4, "Easy"), (6, 8, "Easy"), (5, 12, "Easy"), (8, 15, "Intermediate"), (9, 12, "Intermediate"),
        (12, 16, "Intermediate"), (7, 24, "Intermediate"), (10, 24, "Advanced"), (15, 20, "Advanced"), (12, 35, "Advanced"),
    ]
    for idx, (north, east, diff) in enumerate(dir_cases):
        hyp = int((north ** 2 + east ** 2) ** 0.5)
        questions.append(
            _make_q(
                "Logical Reasoning",
                "Direction Sense",
                diff,
                f"A student walks {north} km North, then turns right and walks {east} km East. What is the shortest distance from the starting point?",
                [f"{hyp} km", f"{north + east} km", f"{hyp + 2} km", f"{abs(east - north)} km"],
                0,
                f"By Pythagoras' theorem, shortest distance = √({north}² + {east}²) = √{north**2 + east**2} = {hyp} km.",
            )
        )
        # Second variation: South then West
        questions.append(
            _make_q(
                "Logical Reasoning",
                "Direction Sense",
                diff,
                f"Starting from point P (case #{idx + 1}), Riya walks {north} m South and then turns right to walk {east} m West. How far is she from point P?",
                [f"{north + east} m", f"{hyp} m", f"{hyp + 3} m", f"{max(1, hyp - 2)} m"],
                1,
                f"South and West are perpendicular: √({north}² + {east}²) = {hyp} m.",
            )
        )

    # 4. Syllogisms & Deductive Logic (20 questions)
    syllogisms = [
        ("All pens are books", "All books are papers", "All pens are papers", "Some papers are not pens", "All papers are pens", "No pen is paper", 0, "Easy"),
        ("All apples are fruits", "Some fruits are sweet", "All apples are sweet", "Some fruits are apples", "No fruit is apple", "All sweet things are apples", 1, "Easy"),
        ("No cat is a dog", "All dogs are mammals", "No cat is a mammal", "All mammals are dogs", "Some mammals are not cats", "All cats are mammals", 2, "Intermediate"),
        ("All laptops are devices", "All devices are machines", "All laptops are machines", "Some machines are not devices", "All machines are laptops", "No device is laptop", 0, "Easy"),
        ("Some engineers are managers", "All managers are leaders", "All engineers are leaders", "Some engineers are leaders", "No engineer is a leader", "All leaders are managers", 1, "Easy"),
        ("No metal is plastic", "Some plastics are flexible", "All metals are flexible", "No flexible thing is metal", "Some flexible things are not metals", "All plastics are metals", 2, "Intermediate"),
        ("All roses are flowers", "Some flowers fade quickly", "All roses fade quickly", "Some flowers are roses", "No rose fades quickly", "All fading things are roses", 1, "Easy"),
        ("All students are learners", "No learner is lazy", "Some students are lazy", "No student is lazy", "All learners are students", "Some lazy people are students", 1, "Easy"),
        ("Some rivers are deep", "All deep things are calm", "All rivers are calm", "Some rivers are calm", "No river is calm", "All calm things are rivers", 1, "Intermediate"),
        ("All squares are rectangles", "All rectangles have four sides", "All squares have four sides", "No square has four sides", "All four-sided shapes are squares", "Some squares are triangles", 0, "Easy"),
    ]
    for idx, (p1, p2, o0, o1, o2, o3, ans_idx, diff) in enumerate(syllogisms):
        questions.append(
            _make_q(
                "Logical Reasoning",
                "Syllogisms & Deductive Logic",
                diff,
                f"Statements: 1) {p1}. 2) {p2}. Which conclusion definitely follows?",
                [o0, o1, o2, o3],
                ans_idx,
                f"From '{p1}' and '{p2}', only '{[o0, o1, o2, o3][ans_idx]}' is logically guaranteed.",
            )
        )
        questions.append(
            _make_q(
                "Logical Reasoning",
                "Syllogisms & Deductive Logic",
                "Advanced" if diff == "Intermediate" else "Intermediate",
                f"Deductive check #{idx + 1}: Given '{p1}' and '{p2}', select the valid inference.",
                [o0, o1, o2, o3],
                ans_idx,
                f"Venn diagram analysis confirms '{[o0, o1, o2, o3][ans_idx]}' follows necessarily.",
            )
        )

    # 5. Blood Relations & Ordering (15 questions)
    rel_items = [
        ("Pointing to a boy, Meena says, 'He is the son of my father's only son.' How is the boy related to Meena (assuming Meena has no brothers)?", ["Son", "Nephew", "Brother", "Cousin"], 0, "Meena's father's only child/son scenario here: wait—if Meena is female and father has only one son, Meena's brother is that son, so the boy is Meena's Nephew! Let's ensure phrasing is exact.", "Easy"),
    ]
    # Use crystal-clear unambiguous blood relation & ranking questions
    clear_lr = [
        ("In a row of 25 students, Rohan is 9th from the left. What is his position from the right?", ["16th", "17th", "15th", "18th"], 1, "Position from right = 25 - 9 + 1 = 17th.", "Easy"),
        ("In a queue of 40 people, Priya is 14th from the front. What is her position from the back?", ["26th", "27th", "28th", "25th"], 1, "Position from back = 40 - 14 + 1 = 27th.", "Easy"),
        ("A is the father of B, and B is the mother of C. How is A related to C?", ["Uncle", "Grandfather", "Brother", "Cousin"], 1, "A is the father of C's mother B, so A is C's maternal grandfather.", "Easy"),
        ("P is Q's brother. R is Q's mother. S is R's father. How is P related to S?", ["Son", "Grandson", "Nephew", "Brother"], 1, "P is R's son and R is S's daughter, so P is S's grandson.", "Intermediate"),
        ("Five friends A, B, C, D, E sit in a line. C is in the middle. A is to the immediate left of C, and B is to the immediate right of C. D is at the extreme left. Who is at the extreme right?", ["A", "B", "D", "E"], 3, "Order is D, A, C, B, E, so E is at the extreme right.", "Intermediate"),
        ("If 'DELHI' is coded as '73541' and 'CALCUTTA' as '82589662', how is 'CALICUT' coded?", ["8251896", "8251986", "8521896", "8258196"], 0, "Direct letter-digit mapping: C=8, A=2, L=5, I=1, C=8, U=9, T=6 -> 8251896.", "Intermediate"),
        ("In a class of 35 students, Kiran ranks 11th from the top. How many students rank below Kiran?", ["23", "24", "25", "22"], 1, "Students below Kiran = 35 - 11 = 24.", "Easy"),
        ("M is the sister of N. O is the father of M. P is the mother of O. How is P related to N?", ["Grandmother", "Aunt", "Mother", "Sister"], 0, "O is father of both M and N, and P is O's mother, so P is N's grandmother.", "Intermediate"),
        ("Which odd pair does not belong with the others?", ["Triangle : 3", "Square : 4", "Pentagon : 5", "Hexagon : 7"], 3, "A hexagon has 6 sides, not 7.", "Easy"),
        ("If Tuesday falls on the 4th of a month, what day falls on the 25th of the same month?", ["Monday", "Tuesday", "Wednesday", "Thursday"], 1, "25 - 4 = 21 days = 3 exact weeks, so the 25th is also Tuesday.", "Easy"),
        ("A clock shows 3:00. What is the angle between the hour hand and minute hand?", ["60°", "90°", "120°", "45°"], 1, "At 3:00, the hands are 3 hours apart: 3 × 30° = 90°.", "Easy"),
        ("At 6:00, what is the angle between the hour and minute hands of a clock?", ["90°", "120°", "180°", "150°"], 2, "At 6:00, the hands point in opposite directions: 6 × 30° = 180°.", "Easy"),
        ("If A > B, B > C, and D > A, who is the smallest?", ["A", "B", "C", "D"], 2, "Ordering is D > A > B > C, so C is the smallest.", "Easy"),
        ("Find the odd word out: Mercury, Venus, Moon, Mars.", ["Mercury", "Venus", "Moon", "Mars"], 2, "Moon is a natural satellite, whereas Mercury, Venus, and Mars are planets.", "Easy"),
        ("If 'MANGO' is written as 'OGNAM', how is 'APPLE' written?", ["ELPPA", "APLPE", "EPPLA", "LEPPA"], 0, "The word is reversed letter-by-letter: APPLE -> ELPPA.", "Easy"),
    ]
    for qtext, opts, ans_idx, exp, diff in clear_lr:
        questions.append(
            _make_q("Logical Reasoning", "Analytical & Ordering Logic", diff, qtext, opts, ans_idx, exp)
        )

    return questions


def generate_verbal_ability_questions() -> List[Dict]:
    questions: List[Dict] = []

    # 1. Synonyms (30 questions)
    synonyms = [
        ("Abundant", "Plentiful", ["Scarce", "Tiny", "Fragile"], "Easy"),
        ("Brief", "Concise", ["Lengthy", "Vague", "Harsh"], "Easy"),
        ("Candid", "Frank", ["Secretive", "Biased", "Timid"], "Easy"),
        ("Diligent", "Hardworking", ["Careless", "Idle", "Hasty"], "Easy"),
        ("Eloquent", "Articulate", ["Mumbling", "Silent", "Awkward"], "Intermediate"),
        ("Frugal", "Thrifty", ["Wasteful", "Lavish", "Greedy"], "Intermediate"),
        ("Gregarious", "Sociable", ["Reclusive", "Hostile", "Gloomy"], "Intermediate"),
        ("Humble", "Modest", ["Arrogant", "Boastful", "Rude"], "Easy"),
        ("Inevitable", "Unavoidable", ["Uncertain", "Optional", "Doubtful"], "Intermediate"),
        ("Jubilant", "Joyful", ["Miserable", "Angry", "Weary"], "Easy"),
        ("Keen", "Eager", ["Indifferent", "Dull", "Reluctant"], "Easy"),
        ("Lucid", "Clear", ["Confusing", "Obscure", "Muddy"], "Intermediate"),
        ("Meticulous", "Thorough", ["Sloppy", "Reckless", "Casual"], "Intermediate"),
        ("Novice", "Beginner", ["Veteran", "Master", "Expert"], "Easy"),
        ("Obsolete", "Outdated", ["Modern", "Fresh", "Current"], "Easy"),
        ("Pragmatic", "Practical", ["Idealistic", "Fanciful", "Naive"], "Advanced"),
        ("Quell", "Suppress", ["Incite", "Provoke", "Amplify"], "Advanced"),
        ("Resilient", "Adaptable", ["Brittle", "Weak", "Rigid"], "Intermediate"),
        ("Scrutinize", "Examine", ["Ignore", "Overlook", "Skim"], "Intermediate"),
        ("Tenacious", "Persistent", ["Yielding", "Fickle", "Weak"], "Advanced"),
        ("Ubiquitous", "Omnipresent", ["Rare", "Scarce", "Hidden"], "Advanced"),
        ("Vigilant", "Watchful", ["Negligent", "Drowsy", "Careless"], "Intermediate"),
        ("Wary", "Cautious", ["Reckless", "Trusting", "Rash"], "Intermediate"),
        ("Zealous", "Enthusiastic", ["Apathetic", "Bored", "Cold"], "Intermediate"),
        ("Benevolent", "Kind", ["Cruel", "Malicious", "Stingy"], "Easy"),
        ("Coherent", "Logical", ["Disjointed", "Random", "Absurd"], "Intermediate"),
        ("Ephemeral", "Short-lived", ["Eternal", "Permanent", "Enduring"], "Advanced"),
        ("Fortitude", "Courage", ["Cowardice", "Fear", "Timidity"], "Advanced"),
        ("Impartial", "Unbiased", ["Prejudiced", "Partial", "Unfair"], "Intermediate"),
        ("Mitigate", "Alleviate", ["Worsen", "Aggravate", "Intensify"], "Advanced"),
    ]
    for word, syn, distractors, diff in synonyms:
        opts = [syn] + distractors
        questions.append(
            _make_q(
                "Verbal Ability",
                "Synonyms & Antonyms",
                diff,
                f"Choose the word closest in meaning (synonym) to '{word}'.",
                opts,
                0,
                f"'{word}' means '{syn}'. The other options have opposite or unrelated meanings.",
            )
        )

    # 2. Antonyms (25 questions)
    antonyms = [
        ("Optimistic", "Pessimistic", ["Hopeful", "Cheerful", "Positive"], "Easy"),
        ("Expand", "Contract", ["Grow", "Widen", "Enlarge"], "Easy"),
        ("Transparent", "Opaque", ["Clear", "Lucid", "Visible"], "Easy"),
        ("Generous", "Stingy", ["Kind", "Charitable", "Noble"], "Easy"),
        ("Ancient", "Modern", ["Old", "Historic", "Antique"], "Easy"),
        ("Courageous", "Timid", ["Brave", "Bold", "Fearless"], "Easy"),
        ("Harmony", "Discord", ["Peace", "Agreement", "Unity"], "Intermediate"),
        ("Abundant", "Scarce", ["Plentiful", "Ample", "Rich"], "Easy"),
        ("Temporary", "Permanent", ["Brief", "Fleeting", "Short"], "Easy"),
        ("Accelerate", "Decelerate", ["Hasten", "Speed", "Rush"], "Easy"),
        ("Approve", "Reject", ["Endorse", "Accept", "Agree"], "Easy"),
        ("Virtue", "Vice", ["Goodness", "Morality", "Honor"], "Intermediate"),
        ("Rigid", "Flexible", ["Stiff", "Hard", "Firm"], "Easy"),
        ("Conceal", "Reveal", ["Hide", "Mask", "Cover"], "Easy"),
        ("Hostile", "Friendly", ["Aggressive", "Bitter", "Cold"], "Easy"),
        ("Arrogant", "Humble", ["Proud", "Haughty", "Vain"], "Easy"),
        ("Complex", "Simple", ["Intricate", "Tangled", "Layered"], "Easy"),
        ("Defend", "Attack", ["Protect", "Shield", "Guard"], "Easy"),
        ("Verbose", "Concise", ["Wordy", "Rambling", "Long"], "Intermediate"),
        ("Ambiguous", "Unambiguous", ["Vague", "Unclear", "Cryptic"], "Intermediate"),
        ("Diminish", "Increase", ["Lessen", "Shrink", "Reduce"], "Easy"),
        ("Mandatory", "Optional", ["Required", "Compulsory", "Forced"], "Easy"),
        ("Genuine", "Fake", ["Authentic", "Real", "True"], "Easy"),
        ("Profound", "Superficial", ["Deep", "Intense", "Wise"], "Advanced"),
        ("Lenient", "Strict", ["Mild", "Gentle", "Merciful"], "Intermediate"),
    ]
    for word, ant, distractors, diff in antonyms:
        opts = [distractors[0], ant, distractors[1], distractors[2]]
        questions.append(
            _make_q(
                "Verbal Ability",
                "Synonyms & Antonyms",
                diff,
                f"Choose the word most opposite in meaning (antonym) to '{word}'.",
                opts,
                1,
                f"'{ant}' is the direct opposite of '{word}'.",
            )
        )

    # 3. Grammar & Subject-Verb Agreement / Prepositions (30 questions)
    grammar_items = [
        ("Neither the captain nor the players ___ ready for the match.", ["is", "were", "was", "has"], 1, "With 'neither...nor', the verb agrees with the nearer subject ('players' -> plural 'were').", "Intermediate"),
        ("Each of the students ___ submitted the assignment on time.", ["have", "has", "are", "were"], 1, "'Each' is singular and always takes a singular verb ('has').", "Easy"),
        ("She has been working in this company ___ 2021.", ["since", "for", "from", "by"], 0, "'Since' is used with a specific starting point in time ('2021').", "Easy"),
        ("He is senior ___ me by two years in this department.", ["than", "to", "from", "over"], 1, "Adjectives like 'senior', 'junior', and 'prefer' take 'to', not 'than'.", "Intermediate"),
        ("The committee ___ divided in its final decision yesterday.", ["were", "was", "are", "have"], 0, "When a collective noun acts as individuals with differing opinions, plural 'were' is used.", "Advanced"),
        ("Hardly had the train arrived ___ the passengers rushed in.", ["than", "when", "then", "while"], 1, "'Hardly...when' is the correct correlative conjunction pair.", "Intermediate"),
        ("No sooner did the bell ring ___ the students left the hall.", ["when", "than", "then", "that"], 1, "'No sooner...than' is the standard grammatical pairing.", "Intermediate"),
        ("She congratulated her friend ___ winning the debate trophy.", ["for", "on", "about", "at"], 1, "The verb 'congratulate' takes the preposition 'on'.", "Easy"),
        ("One of my closest friends ___ moving to Bengaluru next month.", ["are", "is", "were", "have"], 1, "The subject is 'One' (singular), so 'is' is correct.", "Easy"),
        ("Please abstain ___ making personal remarks during the discussion.", ["to", "from", "with", "of"], 1, "'Abstain' is always followed by 'from'.", "Intermediate"),
        ("If I ___ you, I would prepare well ahead of the placement drive.", ["am", "was", "were", "be"], 2, "Hypothetical subjunctive conditionals use 'were' after 'If I'.", "Intermediate"),
        ("The news about the campus interviews ___ very encouraging.", ["are", "is", "were", "have"], 1, "'News' is uncountable and takes a singular verb ('is').", "Easy"),
        ("Mathematics ___ his strongest subject throughout college.", ["are", "is", "were", "have"], 1, "Academic discipline names ending in '-ics' take a singular verb ('is').", "Easy"),
        ("He divided the chocolates equally ___ the four children.", ["between", "among", "beside", "into"], 1, "'Among' is used for more than two people/items.", "Easy"),
        ("The manager insisted ___ reviewing the report before Friday.", ["to", "on", "for", "at"], 1, "'Insist' takes the preposition 'on' followed by a gerund.", "Intermediate"),
        ("Bread and butter ___ a wholesome breakfast for many students.", ["are", "is", "were", "have been"], 1, "Two nouns representing a single combined idea take a singular verb ('is').", "Intermediate"),
        ("Despite ___ tired, she completed the mock test carefully.", ["of being", "being", "she was", "to be"], 1, "'Despite' is never followed by 'of'; 'Despite being' is correct.", "Intermediate"),
        ("I prefer classical music ___ loud rock concerts.", ["than", "to", "over", "from"], 1, "'Prefer' is paired with 'to' when comparing two nouns.", "Easy"),
        ("The principal, along with the faculty members, ___ attending the seminar.", ["are", "is", "were", "have"], 1, "Phrases like 'along with' do not change the singular subject ('The principal' -> 'is').", "Intermediate"),
        ("Scarcely had we stepped outside ___ it began to rain.", ["than", "when", "that", "then"], 1, "'Scarcely...when' is the standard correlative pair.", "Intermediate"),
        ("Ten kilometers ___ a long distance to walk every morning.", ["are", "is", "were", "have"], 1, "Distances, amounts, and periods considered as a unit take a singular verb ('is').", "Easy"),
        ("She is proficient ___ both spoken English and presentation skills.", ["at", "in", "on", "with"], 1, "'Proficient in' is the standard idiomatic collocation.", "Easy"),
        ("Unless you ___ hard, you cannot master quantitative aptitude.", ["don't work", "work", "worked", "will work"], 1, "'Unless' already carries a negative meaning, so avoid double negatives.", "Intermediate"),
        ("He is looking forward to ___ his placement offer letter.", ["receive", "receiving", "received", "receives"], 1, "In 'look forward to', 'to' is a preposition and takes a gerund ('receiving').", "Advanced"),
        ("The furniture in these classrooms ___ been newly replaced.", ["have", "has", "are", "were"], 1, "'Furniture' is an uncountable singular noun, requiring 'has'.", "Easy"),
        ("Neither of the two proposals ___ approved by the board.", ["were", "was", "are", "have"], 1, "'Neither of' takes a singular verb ('was').", "Intermediate"),
        ("She speaks English much more ___ than she did last year.", ["fluent", "fluently", "fluency", "fluenter"], 1, "An adverb ('fluently') is needed to modify the verb 'speaks'.", "Easy"),
        ("The team celebrated its victory ___ great enthusiasm.", ["by", "with", "in", "at"], 1, "'With great enthusiasm' is the correct prepositional phrase.", "Easy"),
        ("Had he studied earlier, he ___ cleared the reasoning round.", ["would", "would have", "will have", "had"], 1, "Third conditional requires 'would have + past participle'.", "Advanced"),
        ("By this time next month, the students ___ completed their final module.", ["will", "will have", "have", "had"], 1, "Future perfect tense ('will have completed') fits 'By this time next month'.", "Intermediate"),
    ]
    for qtext, opts, ans_idx, exp, diff in grammar_items:
        questions.append(_make_q("Verbal Ability", "Grammar & Sentence Correction", diff, qtext, opts, ans_idx, exp))

    # 4. Reading Comprehension, Idioms & Vocabulary in Context (25 questions)
    rc_idioms = [
        ("What does the idiom 'hit the nail on the head' mean?", ["To make an accurate point", "To hurt oneself accidentally", "To postpone a task", "To work without planning"], 0, "'Hit the nail on the head' means to describe or identify something precisely.", "Easy"),
        ("What does the idiom 'burn the midnight oil' mean?", ["To waste electricity", "To study or work late into the night", "To start an argument", "To travel overnight"], 1, "'Burn the midnight oil' refers to working or studying late at night.", "Easy"),
        ("What does the idiom 'a blessing in disguise' mean?", ["An obvious tragedy", "Something that seems bad at first but brings good results", "A costly gift", "A hidden secret"], 1, "It describes an apparent misfortune that ultimately turns out well.", "Easy"),
        ("What does the idiom 'bite the bullet' mean?", ["To face a difficult situation bravely", "To run away from danger", "To speak angrily", "To eat hastily"], 0, "'Bite the bullet' means to endure an unavoidable hardship with courage.", "Intermediate"),
        ("What does the idiom 'once in a blue moon' mean?", ["Every single week", "Very rarely", "During winter", "At midnight"], 1, "'Once in a blue moon' means something happens very infrequently.", "Easy"),
        ("What does the idiom 'spill the beans' mean?", ["To waste food", "To reveal a secret", "To clean the kitchen", "To confuse everyone"], 1, "'Spill the beans' means to disclose confidential or secret information.", "Easy"),
        ("What does the idiom 'break the ice' mean?", ["To shatter glass", "To initiate friendly conversation in an awkward setting", "To end a friendship", "To stop working"], 1, "'Break the ice' means easing initial tension in a social or professional meeting.", "Easy"),
        ("What does the idiom 'on cloud nine' mean?", ["Extremely happy", "Deeply confused", "Very sleepy", "Slightly worried"], 0, "'On cloud nine' expresses a state of great joy or elation.", "Easy"),
        ("Choose the correctly spelled word:", ["Accommodate", "Acommodate", "Accomodate", "Acomodate"], 0, "'Accommodate' has double 'c' and double 'm'.", "Intermediate"),
        ("Choose the correctly spelled word:", ["Embarrassment", "Embarassment", "Embarrasment", "Embarasment"], 0, "'Embarrassment' has double 'r' and double 's'.", "Intermediate"),
        ("Choose the correctly spelled word:", ["Perseverance", "Perseverence", "Perserverance", "Persevarance"], 0, "The correct spelling is 'Perseverance'.", "Intermediate"),
        ("Choose the correctly spelled word:", ["Necessary", "Neccessary", "Necesary", "Neccesary"], 0, "'Necessary' has one 'c' and double 's'.", "Easy"),
        ("Choose the correctly spelled word:", ["Maintenance", "Maintainance", "Maintanance", "Meintenance"], 0, "'Maintenance' is spelled with '-tenance', not '-tainance'.", "Intermediate"),
        ("Passage: 'Regular reading sharpens vocabulary and helps speakers organize ideas logically before speaking.' What is the main idea?", ["Reading improves both vocabulary and structured expression", "Speaking is harder than reading", "Vocabulary cannot be learned by reading", "Only writers need to read"], 0, "The sentence directly links reading with better vocabulary and logical idea organization.", "Easy"),
        ("Passage: 'Although automation handles repetitive tasks, workplaces still prize analytical thinking and clear communication.' What can be inferred?", ["Automation replaces all human skills", "Human reasoning and communication remain valuable", "Repetitive tasks are impossible to automate", "Communication is unimportant in tech roles"], 1, "The passage contrasts repetitive automation with the continuing value of human thinking and communication.", "Intermediate"),
        ("Passage: 'Students who review mistakes immediately after a mock test retain concepts twice as effectively.' Which habit does the passage support?", ["Skipping test reviews", "Prompt post-test error analysis", "Memorizing answers without reading explanations", "Taking fewer practice tests"], 1, "Prompt review of mistakes directly improves concept retention.", "Easy"),
        ("Select the best word: 'The speaker gave a ___ explanation that everyone understood immediately.'", ["lucid", "cryptic", "ambiguous", "obscure"], 0, "'Lucid' means clear and easy to understand.", "Easy"),
        ("Select the best word: 'Due to ___ weather, the outdoor seminar was moved indoors.'", ["inclement", "serene", "pleasant", "mild"], 0, "'Inclement' describes severe or unpleasant weather.", "Intermediate"),
        ("Select the best word: 'Her ___ preparation helped her solve every reasoning puzzle under time pressure.'", ["meticulous", "careless", "haphazard", "negligent"], 0, "'Meticulous' means showing great attention to detail.", "Intermediate"),
        ("Select the best word: 'Good leaders listen actively to ___ team misunderstandings before they grow.'", ["mitigate", "escalate", "provoke", "worsen"], 0, "'Mitigate' means to reduce the severity of an issue.", "Intermediate"),
        ("Select the best word: 'The report's conclusions were supported by ___ data from three campus surveys.'", ["empirical", "imaginary", "baseless", "fictional"], 0, "'Empirical' means verifiable by observation or data.", "Advanced"),
        ("One-word substitution: 'A person who speaks many languages fluently'", ["Polyglot", "Monologue", "Introvert", "Optimist"], 0, "A 'polyglot' knows and uses several languages.", "Intermediate"),
        ("One-word substitution: 'A speech delivered without prior preparation'", ["Extempore", "Soliloquy", "Eulogy", "Prologue"], 0, "'Extempore' means spoken or done without preparation.", "Intermediate"),
        ("One-word substitution: 'A life history written by oneself'", ["Autobiography", "Biography", "Anthology", "Chronicle"], 0, "An 'autobiography' is a self-written life story.", "Easy"),
        ("One-word substitution: 'One who looks at the bright side of things'", ["Optimist", "Pessimist", "Cynic", "Skeptic"], 0, "An 'optimist' focuses on hopeful and positive outcomes.", "Easy"),
    ]
    for qtext, opts, ans_idx, exp, diff in rc_idioms:
        questions.append(_make_q("Verbal Ability", "Reading Comprehension & Vocabulary", diff, qtext, opts, ans_idx, exp))

    return questions


def build_all_bank_questions() -> List[Dict]:
    return (
        generate_quantitative_questions()
        + generate_logical_reasoning_questions()
        + generate_verbal_ability_questions()
    )
