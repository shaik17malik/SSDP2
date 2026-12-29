import asyncio
from datetime import datetime, timedelta, timezone
from pathlib import Path
import sys

SERVER_DIR = Path(__file__).resolve().parents[1]
if str(SERVER_DIR) not in sys.path:
    sys.path.insert(0, str(SERVER_DIR))

from app.core.config import settings  # noqa: E402
from app.core.database import connect_db, get_db  # noqa: E402
from app.core.security import hash_password  # noqa: E402
from scripts.curriculum_generator import build_all_42_modules  # noqa: E402
from scripts.question_bank_generator import build_all_bank_questions  # noqa: E402


SECTIONS = [
    {
        "name": "Quantitative Aptitude",
        "slug": "quantitative-aptitude",
        "description": "Master numerical reasoning, arithmetic speed, percentages, ratios, algebra, and placement problem-solving.",
        "expected_module_count": 19,
        "order": 1,
        "is_active": True,
    },
    {
        "name": "Logical Reasoning",
        "slug": "logical-reasoning",
        "description": "Develop analytical deduction, series recognition, coding-decoding, seating arrangements, and pattern logic.",
        "expected_module_count": 14,
        "order": 2,
        "is_active": True,
    },
    {
        "name": "Verbal Ability",
        "slug": "verbal-ability",
        "description": "Strengthen grammar precision, contextual vocabulary, idioms, reading comprehension, and sentence correction.",
        "expected_module_count": 9,
        "order": 3,
        "is_active": True,
    },
]


INSTITUTES = [
    ("PES Institute of Technology and Management, Shivamogga", "PESITM-SMG", "Shivamogga", "Karnataka"),
    ("PES University, Bengaluru", "PESU-BLR", "Bengaluru", "Karnataka"),
    ("PES College of Engineering, Mandya", "PESCE-MDY", "Mandya", "Karnataka"),
    ("PES University Electronic City Campus, Bengaluru", "PESU-EC", "Bengaluru", "Karnataka"),
    ("Presidency University, Bengaluru", "PRES-BLR", "Bengaluru", "Karnataka"),
    ("P.A. College of Engineering, Mangaluru", "PACE-MNG", "Mangaluru", "Karnataka"),
    ("PDA College of Engineering, Kalaburagi", "PDACE-KLB", "Kalaburagi", "Karnataka"),
    ("RV College of Engineering, Bengaluru", "RVCE-BLR", "Bengaluru", "Karnataka"),
    ("BMS College of Engineering, Bengaluru", "BMSCE-BLR", "Bengaluru", "Karnataka"),
    ("B.M.S. Institute of Technology and Management, Bengaluru", "BMSIT-BLR", "Bengaluru", "Karnataka"),
    ("M.S. Ramaiah Institute of Technology, Bengaluru", "MSRIT-BLR", "Bengaluru", "Karnataka"),
    ("JSS Science and Technology University, Mysuru", "JSSSTU-MYS", "Mysuru", "Karnataka"),
    ("JSS Academy of Technical Education, Bengaluru", "JSSATE-BLR", "Bengaluru", "Karnataka"),
    ("Siddaganga Institute of Technology, Tumakuru", "SIT-TMK", "Tumakuru", "Karnataka"),
    ("National Institute of Technology Karnataka, Surathkal", "NITK-SRK", "Surathkal", "Karnataka"),
    ("Manipal Institute of Technology, Manipal", "MIT-MPL", "Manipal", "Karnataka"),
    ("Dayananda Sagar College of Engineering, Bengaluru", "DSCE-BLR", "Bengaluru", "Karnataka"),
    ("Nitte Meenakshi Institute of Technology, Bengaluru", "NMIT-BLR", "Bengaluru", "Karnataka"),
    ("NMAM Institute of Technology, Nitte", "NMAMIT-NIT", "Nitte", "Karnataka"),
    ("Malnad College of Engineering, Hassan", "MCE-HSN", "Hassan", "Karnataka"),
    ("Sahyadri College of Engineering and Management, Mangaluru", "SCEM-MNG", "Mangaluru", "Karnataka"),
    ("KLE Technological University, Hubballi", "KLETU-HBL", "Hubballi", "Karnataka"),
    ("CMR Institute of Technology, Bengaluru", "CMRIT-BLR", "Bengaluru", "Karnataka"),
    ("New Horizon College of Engineering, Bengaluru", "NHCE-BLR", "Bengaluru", "Karnataka"),
    ("The National Institute of Engineering, Mysuru", "NIE-MYS", "Mysuru", "Karnataka"),
    ("Christ University, Bengaluru", "CU-BLR", "Bengaluru", "Karnataka"),
    ("Jain (Deemed-to-be University), Bengaluru", "JU-BLR", "Bengaluru", "Karnataka"),
    ("Visvesvaraya Technological University, Belagavi", "VTU-BGM", "Belagavi", "Karnataka"),
    ("Vellore Institute of Technology, Vellore", "VIT-VLR", "Vellore", "Tamil Nadu"),
    ("SRM Institute of Science and Technology, Chennai", "SRM-CHN", "Chennai", "Tamil Nadu"),
]


REFERENCE_MODULES = [
    {
        "title": "Number System & Divisibility",
        "slug": "qa-number-system-and-divisibility",
        "section": "Quantitative Aptitude",
        "difficulty": "Beginner",
        "description": "Reference module covering number classification, divisibility tests, unit digits, HCF/LCM, and remainder shortcuts for placement exams.",
        "estimated_minutes": 50,
        "order": 1,
        "introduction": (
            "The Number System is the foundation of Quantitative Aptitude. Almost every placement aptitude exam—"
            "including TCS NQT, Infosys, Wipro, Accenture, and banking/PSU tests—includes direct questions on "
            "divisibility, remainders, factors, unit digits, and HCF/LCM.\n\n"
            "In this beginner-friendly module, you will start with basic number types, move step-by-step through "
            "divisibility shortcuts, study 7 graded solved examples, test yourself on 12 interactive practice MCQs, "
            "and complete a dedicated homework assignment."
        ),
        "concepts": [
            {
                "id": "ns-c1",
                "title": "1. Classification of Numbers",
                "summary": "Natural, Whole, Integers, Prime, Composite, Rational & Co-prime numbers.",
                "explanation": (
                    "• Natural Numbers (N): Counting numbers starting from 1 (1, 2, 3, ...).\n"
                    "• Whole Numbers (W): Natural numbers including zero (0, 1, 2, 3, ...).\n"
                    "• Integers (Z): All positive and negative whole numbers including 0 (..., -2, -1, 0, 1, 2, ...).\n"
                    "• Prime Numbers: Numbers greater than 1 having exactly two factors: 1 and itself (2, 3, 5, 7, 11, 13...). Note: 2 is the only even prime.\n"
                    "• Co-prime Numbers: Two numbers whose HCF (GCD) is 1, e.g., (8, 15)."
                ),
                "example": "Are 9 and 16 co-prime? Factors of 9 = {1,3,9}; factors of 16 = {1,2,4,8,16}. HCF = 1, so Yes!",
                "table_headers": ["Type", "Definition", "Examples"],
                "table_rows": [
                    ["Natural", "Counting numbers >= 1", "1, 2, 3, 10"],
                    ["Whole", "Natural numbers + 0", "0, 1, 2, 10"],
                    ["Prime", "Exactly 2 factors", "2, 3, 5, 7, 11"],
                    ["Composite", "More than 2 factors", "4, 6, 8, 9, 12"],
                ],
            },
            {
                "id": "ns-c2",
                "title": "2. Divisibility Rules (2 through 11)",
                "summary": "Fast inspection checks without performing long division.",
                "explanation": (
                    "Divisibility rules save crucial seconds in timed tests by letting you verify factors mentally:\n"
                    "• By 2: Last digit is even (0, 2, 4, 6, 8).\n"
                    "• By 3: Sum of all digits is divisible by 3.\n"
                    "• By 4: Number formed by the last two digits is divisible by 4.\n"
                    "• By 5: Last digit is 0 or 5.\n"
                    "• By 6: Divisible by both 2 and 3.\n"
                    "• By 8: Last three digits are divisible by 8.\n"
                    "• By 9: Sum of all digits is divisible by 9.\n"
                    "• By 11: |(Sum of odd-place digits) - (Sum of even-place digits)| is 0 or a multiple of 11."
                ),
                "example": "Check 5,472 for 9: 5 + 4 + 7 + 2 = 18. Since 18 is divisible by 9, 5,472 is divisible by 9.",
                "table_headers": ["Divisor", "Rule", "Quick Check"],
                "table_rows": [
                    ["3", "Sum of digits divisible by 3", "432 -> 4+3+2=9 (Yes)"],
                    ["4", "Last 2 digits divisible by 4", "716 -> 16 (Yes)"],
                    ["8", "Last 3 digits divisible by 8", "3104 -> 104 (Yes)"],
                    ["11", "Alternating digit sum diff is 0 or 11k", "1331 -> (1+3)-(3+1)=0 (Yes)"],
                ],
            },
            {
                "id": "ns-c3",
                "title": "3. Division Algorithm & Cyclicity of Unit Digits",
                "summary": "Dividend = Divisor × Quotient + Remainder, and power unit-digit cycles.",
                "explanation": (
                    "Every integer division obeys: Dividend = (Divisor × Quotient) + Remainder, with 0 <= Remainder < Divisor.\n\n"
                    "For Unit Digits of powers a^n:\n"
                    "• Digits 0, 1, 5, 6 always end in the same digit for any positive power.\n"
                    "• Digits 4 and 9 cycle every 2 powers (4: 4,6; 9: 9,1).\n"
                    "• Digits 2, 3, 7, 8 cycle every 4 powers: divide exponent n by 4 and use the remainder (if remainder is 0, use power 4)."
                ),
                "example": "Unit digit of 7^25: 25 mod 4 = 1, so unit digit is 7^1 = 7.",
                "table_headers": ["Base Digit", "Cycle Length", "Unit Digit Pattern"],
                "table_rows": [
                    ["0, 1, 5, 6", "1", "Same digit always"],
                    ["4", "2", "4 (odd), 6 (even)"],
                    ["9", "2", "9 (odd), 1 (even)"],
                    ["2, 3, 7, 8", "4", "Repeats every 4th power"],
                ],
            },
        ],
        "formulas_and_shortcuts": [
            {"id": "ns-f1", "title": "Division Identity", "formula": "Dividend = Divisor × Quotient + Remainder", "note": "Always verify 0 <= Remainder < Divisor."},
            {"id": "ns-f2", "title": "HCF × LCM Property", "formula": "HCF(a, b) × LCM(a, b) = a × b", "note": "Valid for any two positive integers a and b."},
            {"id": "ns-f3", "title": "Sum of First n Natural Numbers", "formula": "S = n(n + 1) / 2", "note": "Example: sum of 1 to 20 = 20 × 21 / 2 = 210."},
            {"id": "ns-f4", "title": "Negative Remainder Trick", "formula": "(a × b) mod d = ((a mod d) × (b mod d)) mod d", "note": "Replace large numbers by their remainders before multiplying."},
        ],
        "solved_examples": [
            {
                "id": "ns-e1",
                "difficulty": "Easy",
                "question": "Find the remainder when 438 is divided by 9.",
                "steps": [
                    "Sum the digits of 438: 4 + 3 + 8 = 15.",
                    "Divide 15 by 9: 15 = 9 × 1 + 6.",
                    "The remainder of a number divided by 9 equals the remainder of its digit sum divided by 9.",
                ],
                "answer": "6",
                "explanation": "Using the digit-sum shortcut for 9 avoids full division and gives 6 immediately.",
            },
            {
                "id": "ns-e2",
                "difficulty": "Easy",
                "question": "Which digit should replace '*' in 64*8 so that the number is divisible by 4 and 3?",
                "steps": [
                    "Check divisibility by 4: last two digits are '*8'. Possible digits for *8 divisible by 4 are 0, 2, 4, 6, 8 (since 08, 28, 48, 68, 88 are multiples of 4).",
                    "Check divisibility by 3: sum = 6 + 4 + * + 8 = 18 + *.",
                    "Since 18 is already divisible by 3, * must be a multiple of 3 among {0, 2, 4, 6, 8}.",
                    "Both * = 0 and * = 6 work; smallest digit is 0 (largest is 6).",
                ],
                "answer": "0 (smallest) or 6 (largest)",
                "explanation": "Always test the restrictive last-digit rule first, then apply the digit-sum condition.",
            },
            {
                "id": "ns-e3",
                "difficulty": "Easy",
                "question": "Two numbers have HCF = 12 and LCM = 180. If one number is 36, find the other.",
                "steps": [
                    "Use the identity: First × Second = HCF × LCM.",
                    "36 × Second = 12 × 180.",
                    "Second = (12 × 180) / 36 = 180 / 3 = 60.",
                ],
                "answer": "60",
                "explanation": "Product of two numbers always equals the product of their HCF and LCM.",
            },
            {
                "id": "ns-e4",
                "difficulty": "Intermediate",
                "question": "Find the unit digit of 3^47 + 4^22.",
                "steps": [
                    "For 3^47: cyclicity of 3 is 4. Divide 47 by 4 -> remainder is 3. Unit digit of 3^3 = 7.",
                    "For 4^22: 22 is even, and 4 raised to an even power ends in 6.",
                    "Add the unit digits: 7 + 6 = 13 -> unit digit is 3.",
                ],
                "answer": "3",
                "explanation": "Compute unit digits independently for each term using cyclicity, then add.",
            },
            {
                "id": "ns-e5",
                "difficulty": "Intermediate",
                "question": "A number when divided by 56 leaves a remainder of 29. What remainder will it leave when divided by 8?",
                "steps": [
                    "Let the number be N = 56k + 29.",
                    "Notice that 56 is divisible by 8 (56 = 8 × 7), so 56k is completely divisible by 8.",
                    "Divide 29 by 8: 29 = 8 × 3 + 5.",
                ],
                "answer": "5",
                "explanation": "Whenever the second divisor divides the first divisor, simply divide the original remainder by the new divisor.",
            },
            {
                "id": "ns-e6",
                "difficulty": "Intermediate",
                "question": "Find the remainder when 73 × 75 × 78 is divided by 7.",
                "steps": [
                    "Find individual remainders mod 7: 73 = 7×10 + 3 -> 3; 75 -> 5; 78 -> 1.",
                    "Multiply the remainders: 3 × 5 × 1 = 15.",
                    "Divide 15 by 7: 15 = 7 × 2 + 1.",
                ],
                "answer": "1",
                "explanation": "Modular multiplication lets you reduce each factor before multiplying.",
            },
            {
                "id": "ns-e7",
                "difficulty": "Advanced",
                "question": "Find the largest 4-digit number divisible by 12, 15, and 18.",
                "steps": [
                    "Find LCM(12, 15, 18): 12=2²×3, 15=3×5, 18=2×3² -> LCM = 2²×3²×5 = 180.",
                    "Largest 4-digit number is 9999.",
                    "Divide 9999 by 180: 9999 = 180 × 55 + 99.",
                    "Subtract the remainder: 9999 - 99 = 9900.",
                ],
                "answer": "9900",
                "explanation": "Any common multiple must be a multiple of the LCM (180); subtracting the remainder from 9999 yields the largest 4-digit multiple.",
            },
        ],
        "practice_questions": [
            {"id": "ns-p1", "difficulty": "Easy", "question": "Which of the following numbers is divisible by 9?", "options": ["4,512", "7,389", "6,241", "5,113"], "correct_index": 1, "explanation": "Digit sum of 7,389 = 7+3+8+9 = 27, which is divisible by 9."},
            {"id": "ns-p2", "difficulty": "Easy", "question": "What is the only even prime number?", "options": ["0", "2", "4", "6"], "correct_index": 1, "explanation": "2 has exactly two factors (1 and 2); all larger even numbers are divisible by 2."},
            {"id": "ns-p3", "difficulty": "Easy", "question": "Find the unit digit of 6^43.", "options": ["2", "4", "6", "8"], "correct_index": 2, "explanation": "Any positive power of 6 always ends in 6."},
            {"id": "ns-p4", "difficulty": "Easy", "question": "What is the remainder when 94 is divided by 7?", "options": ["1", "2", "3", "4"], "correct_index": 2, "explanation": "94 = 7 × 13 + 3, so the remainder is 3."},
            {"id": "ns-p5", "difficulty": "Easy", "question": "If HCF of two numbers is 8 and their product is 384, what is their LCM?", "options": ["36", "48", "56", "64"], "correct_index": 1, "explanation": "LCM = Product / HCF = 384 / 8 = 48."},
            {"id": "ns-p6", "difficulty": "Intermediate", "question": "Which of these numbers is divisible by 11?", "options": ["1,452", "2,345", "3,561", "4,218"], "correct_index": 0, "explanation": "For 1,452: (1+5) - (4+2) = 6 - 6 = 0, so it is divisible by 11."},
            {"id": "ns-p7", "difficulty": "Intermediate", "question": "A number divided by 45 leaves remainder 18. What is the remainder when divided by 15?", "options": ["1", "2", "3", "6"], "correct_index": 2, "explanation": "Since 15 divides 45, divide 18 by 15: 18 = 15 × 1 + 3."},
            {"id": "ns-p8", "difficulty": "Intermediate", "question": "Find the unit digit of 2^35.", "options": ["2", "4", "6", "8"], "correct_index": 3, "explanation": "35 mod 4 = 3; 2^3 = 8."},
            {"id": "ns-p9", "difficulty": "Intermediate", "question": "What is the sum of the first 15 natural numbers?", "options": ["105", "120", "135", "150"], "correct_index": 1, "explanation": "n(n+1)/2 = 15 × 16 / 2 = 120."},
            {"id": "ns-p10", "difficulty": "Intermediate", "question": "Which pair of numbers is co-prime?", "options": ["(12, 18)", "(15, 25)", "(14, 27)", "(21, 35)"], "correct_index": 2, "explanation": "HCF(14, 27) = 1, whereas the other pairs share common factors > 1."},
            {"id": "ns-p11", "difficulty": "Advanced", "question": "Find the remainder when 41 × 42 × 43 is divided by 8.", "options": ["2", "4", "6", "0"], "correct_index": 2, "explanation": "Remainders mod 8 are 1, 2, 3. Product = 1×2×3 = 6."},
            {"id": "ns-p12", "difficulty": "Advanced", "question": "Find the smallest 3-digit number divisible by 6, 8, and 12.", "options": ["108", "120", "144", "132"], "correct_index": 1, "explanation": "LCM(6, 8, 12) = 24. Smallest 3-digit multiple of 24 is 24 × 5 = 120."},
        ],
    },
    {
        "title": "Syllogisms & Deductive Logic",
        "slug": "lr-syllogisms-and-deductive-logic",
        "section": "Logical Reasoning",
        "difficulty": "Beginner",
        "description": "Learn Venn diagram reasoning, universal/particular quantifiers, and 'Either-Or' rules for Logical Reasoning sections.",
        "estimated_minutes": 40,
        "order": 1,
        "introduction": (
            "Syllogisms test your ability to draw strictly valid conclusions from two or more given statements—"
            "even when the statements sound unusual in real life. Rather than relying on intuition, you will use "
            "Venn diagrams and quantifier rules to verify every conclusion."
        ),
        "concepts": [
            {
                "id": "syl-c1",
                "title": "1. Standard Quantifiers (All, Some, No, Some Not)",
                "summary": "Translating statements into precise set relationships.",
                "explanation": (
                    "• 'All A are B': Set A sits completely inside Set B. Note: 'All B are A' does NOT automatically follow.\n"
                    "• 'Some A are B': Sets A and B share at least one overlapping element.\n"
                    "• 'No A is B': Sets A and B are completely disjoint (0 overlap).\n"
                    "• 'Some A are not B': At least part of A lies outside B."
                ),
                "example": "From 'All pens are books', we can conclude 'Some books are pens', NOT 'All books are pens'.",
                "table_headers": ["Statement", "Valid Immediate Inference", "Invalid Trap"],
                "table_rows": [
                    ["All A are B", "Some B are A", "All B are A"],
                    ["Some A are B", "Some B are A", "All A are B"],
                    ["No A is B", "No B is A", "Some A are B"],
                ],
            },
            {
                "id": "syl-c2",
                "title": "2. Venn Diagram & Complementary 'Either-Or' Rule",
                "summary": "Testing definite vs. possible conclusions across all valid diagrams.",
                "explanation": (
                    "A conclusion is definitely true ONLY if it holds in every possible Venn diagram satisfying the statements.\n\n"
                    "Complementary 'Either-Or' applies when two individual conclusions are uncertain on their own, share the same subject and predicate, and form a complementary pair (e.g., 'Some A are B' and 'No A is B')."
                ),
                "example": "If 'Some cats are white' and 'Some white things are dogs', cat and dog may or may not overlap -> Either Some cats are dogs OR No cat is a dog.",
                "table_headers": [],
                "table_rows": [],
            },
        ],
        "formulas_and_shortcuts": [
            {"id": "syl-f1", "title": "All + All = All", "formula": "All A are B + All B are C => All A are C", "note": "Transitive chain rule."},
            {"id": "syl-f2", "title": "All + No = No", "formula": "All A are B + No B is C => No A is C", "note": "If outer set B is disjoint from C, inner set A is also disjoint."},
            {"id": "syl-f3", "title": "Some + Some = No Definite Bridge", "formula": "Some A are B + Some B are C => No definite link between A and C", "note": "A and C may be disjoint or overlapping."},
        ],
        "solved_examples": [
            {"id": "syl-e1", "difficulty": "Easy", "question": "Statements: All apples are fruits. All fruits are healthy. Conclusion: All apples are healthy.", "steps": ["Draw Apples inside Fruits.", "Draw Fruits inside Healthy.", "Apples automatically lie inside Healthy."], "answer": "Valid (Follows)", "explanation": "By the All + All transitive rule, All apples are healthy."},
            {"id": "syl-e2", "difficulty": "Easy", "question": "Statements: All engineers are graduates. No graduate is careless. Conclusion: No engineer is careless.", "steps": ["Engineers lie completely inside Graduates.", "Graduates and Careless are disjoint."], "answer": "Valid (Follows)", "explanation": "Anything inside Graduates cannot overlap with Careless."},
            {"id": "syl-e3", "difficulty": "Intermediate", "question": "Statements: Some books are novels. Some novels are poems. Conclusion: Some books are poems.", "steps": ["Draw Books overlapping Novels.", "Draw Novels overlapping Poems without touching Books."], "answer": "Does NOT follow", "explanation": "Books and Poems need not intersect; Some + Some gives no definite bridge."},
            {"id": "syl-e4", "difficulty": "Intermediate", "question": "Statements: All keys are locks. Some locks are doors. Conclusion: Some doors are locks.", "steps": ["'Some locks are doors' converts directly to 'Some doors are locks'."], "answer": "Valid (Follows)", "explanation": "Overlap between Locks and Doors is symmetric."},
            {"id": "syl-e5", "difficulty": "Advanced", "question": "Statements: Some birds are parrots. No parrot is black. Conclusion: Some birds are not black.", "steps": ["The birds that are parrots cannot be black.", "Therefore, at least those birds are not black."], "answer": "Valid (Follows)", "explanation": "Some + No yields 'Some A are not C'."},
        ],
        "practice_questions": [
            {"id": "syl-p1", "difficulty": "Easy", "question": "Statements: All desks are tables. All tables are wood. Which follows?", "options": ["All wood is desk", "All desks are wood", "No desk is wood", "Some desks are not wood"], "correct_index": 1, "explanation": "All + All gives All desks are wood."},
            {"id": "syl-p2", "difficulty": "Easy", "question": "Statements: No lion is a deer. Some deers are fast. Which definitely follows?", "options": ["No lion is fast", "All fast animals are deer", "Some fast animals are not lions", "All lions are fast"], "correct_index": 2, "explanation": "The fast animals that are deers cannot be lions."},
            {"id": "syl-p3", "difficulty": "Easy", "question": "If 'All roses are red', which converse is definitely true?", "options": ["All red things are roses", "Some red things are roses", "No red thing is a rose", "None"], "correct_index": 1, "explanation": "'All A are B' implies 'Some B are A'."},
            {"id": "syl-p4", "difficulty": "Intermediate", "question": "Statements: Some cups are plates. Some plates are spoons. Which definitely follows?", "options": ["All cups are spoons", "Some cups are spoons", "Some plates are cups", "No cup is spoon"], "correct_index": 2, "explanation": "'Some cups are plates' converts to 'Some plates are cups'."},
            {"id": "syl-p5", "difficulty": "Intermediate", "question": "Statements: All cars are vehicles. No vehicle is a bicycle. Which follows?", "options": ["Some cars are bicycles", "No car is a bicycle", "All bicycles are cars", "Some bicycles are vehicles"], "correct_index": 1, "explanation": "All + No yields No car is a bicycle."},
            {"id": "syl-p6", "difficulty": "Easy", "question": "Statements: All doctors are educated. All educated people read. Which follows?", "options": ["All who read are doctors", "All doctors read", "Some doctors do not read", "No doctor reads"], "correct_index": 1, "explanation": "Transitive chain: Doctors -> Educated -> Read."},
            {"id": "syl-p7", "difficulty": "Intermediate", "question": "Statements: Some laptops are tablets. All tablets are gadgets. Which follows?", "options": ["All laptops are gadgets", "Some laptops are gadgets", "No laptop is a gadget", "All gadgets are tablets"], "correct_index": 1, "explanation": "The laptops that are tablets are also gadgets."},
            {"id": "syl-p8", "difficulty": "Intermediate", "question": "Statements: No paper is stone. All stones are heavy. Which follows?", "options": ["No heavy thing is paper", "Some heavy things are not paper", "All papers are heavy", "All heavy things are stones"], "correct_index": 1, "explanation": "The heavy things that are stones cannot be paper."},
            {"id": "syl-p9", "difficulty": "Advanced", "question": "Statements: Only a few students are toppers (meaning some are, some are not). Which is true?", "options": ["All students are toppers", "Some students are not toppers", "No student is a topper", "All toppers are students"], "correct_index": 1, "explanation": "'Only a few' implies both 'Some are' and 'Some are not'."},
            {"id": "syl-p10", "difficulty": "Advanced", "question": "Statements: All stars are moons. No moon is a planet. Some planets are comets. Which follows?", "options": ["No star is a planet", "Some stars are comets", "All comets are moons", "No comet is a star"], "correct_index": 0, "explanation": "All stars are inside moons, and no moon is a planet, so no star is a planet."},
        ],
    },
    {
        "title": "Reading Comprehension & Inference",
        "slug": "va-reading-comprehension-and-inference",
        "section": "Verbal Ability",
        "difficulty": "Beginner",
        "description": "Develop active passage reading, main-idea identification, tone analysis, and evidence-based inference skills.",
        "estimated_minutes": 40,
        "order": 1,
        "introduction": (
            "Reading Comprehension (RC) carries the highest weightage in Verbal Ability across campus placement drives. "
            "Strong RC performance does not come from memorizing words alone—it comes from identifying the author's "
            "main claim, spotting transition words ('however', 'moreover', 'therefore'), and avoiding extreme answer traps."
        ),
        "concepts": [
            {
                "id": "rc-c1",
                "title": "1. Main Idea vs. Supporting Details",
                "summary": "Distinguishing the central thesis from illustrative examples.",
                "explanation": (
                    "• Main Idea: The overarching takeaway the entire paragraph supports.\n"
                    "• Supporting Details: Facts, statistics, or examples used to prove the main idea.\n"
                    "• Contrast Signals: Words like 'However', 'Yet', 'Although', and 'Nevertheless' often introduce the author's true stance."
                ),
                "example": "In 'Practice takes time; however, consistent daily drills build lasting confidence', the main claim follows 'however'.",
                "table_headers": ["Signal Word", "Function", "Reading Cue"],
                "table_rows": [
                    ["However / Yet", "Contrast", "Expect a shift in viewpoint"],
                    ["Therefore / Thus", "Conclusion", "Key takeaway follows"],
                    ["For instance", "Example", "Supports prior claim"],
                ],
            },
            {
                "id": "rc-c2",
                "title": "2. Valid Inference & Eliminating Extreme Traps",
                "summary": "How to stay strictly within passage evidence.",
                "explanation": (
                    "An inference must be logically supported by what the passage states—never bring outside assumptions.\n"
                    "Be cautious of options containing absolute words like 'always', 'never', 'only', or 'completely' unless the passage states them explicitly."
                ),
                "example": "If a passage says 'Most graduates benefit from mock interviews', 'All graduates fail without mocks' is an extreme trap.",
                "table_headers": [],
                "table_rows": [],
            },
        ],
        "formulas_and_shortcuts": [
            {"id": "rc-f1", "title": "PRE Method", "formula": "Preview Question -> Read Actively -> Eliminate Extremes", "note": "Saves re-reading time on longer passages."},
            {"id": "rc-f2", "title": "Tone Check", "formula": "Positive / Critical / Analytical / Neutral", "note": "Match the author's adjectives to identify tone."},
        ],
        "solved_examples": [
            {"id": "rc-e1", "difficulty": "Easy", "question": "Passage: 'Solar costs fell by 60% over the decade, yet grid storage remains the decisive hurdle.' What is the main hurdle?", "steps": ["Locate the contrast word 'yet'.", "Identify what follows 'yet': grid storage."], "answer": "Grid storage", "explanation": "Contrast markers highlight the central limitation."},
            {"id": "rc-e2", "difficulty": "Easy", "question": "Passage: 'Even brief daily reading improves sentence fluency.' What can be inferred?", "steps": ["Check whether consistency matters more than marathon sessions."], "answer": "Consistent short reading builds fluency", "explanation": "Directly supported by 'Even brief daily reading'."},
            {"id": "rc-e3", "difficulty": "Intermediate", "question": "Identify tone: 'The policy promises reform, though its vague timelines invite skepticism.'", "steps": ["Note balanced words: 'promises reform' vs 'vague...skepticism'."], "answer": "Cautiously skeptical", "explanation": "Acknowledges intent while questioning execution."},
            {"id": "rc-e4", "difficulty": "Intermediate", "question": "Why are options with 'always' often wrong in RC?", "steps": ["Passages usually describe tendencies rather than universal absolutes."], "answer": "They overstate passage claims", "explanation": "Extreme qualifiers rarely match nuanced academic prose."},
            {"id": "rc-e5", "difficulty": "Advanced", "question": "Passage: 'Automation shifts demand toward problem framing rather than rote calculation.' What skill grows in value?", "steps": ["Identify what demand shifts 'toward'."], "answer": "Problem framing", "explanation": "'Toward X rather than Y' prioritizes X."},
        ],
        "practice_questions": [
            {"id": "rc-p1", "difficulty": "Easy", "question": "Which signal word usually introduces a contrast?", "options": ["Moreover", "However", "Additionally", "Similarly"], "correct_index": 1, "explanation": "'However' signals a contrasting point."},
            {"id": "rc-p2", "difficulty": "Easy", "question": "Which word typically introduces a conclusion?", "options": ["Therefore", "Although", "For example", "Meanwhile"], "correct_index": 0, "explanation": "'Therefore' marks a logical conclusion."},
            {"id": "rc-p3", "difficulty": "Easy", "question": "Passage: 'Peer feedback helps writers spot blind spots early.' What is the benefit?", "options": ["Eliminates writing", "Identifies blind spots early", "Replaces grammar rules", "Guarantees publication"], "correct_index": 1, "explanation": "Stated directly in the sentence."},
            {"id": "rc-p4", "difficulty": "Intermediate", "question": "Which option is most likely an extreme trap when a passage says 'Many students prefer interactive quizzes'?", "options": ["Some students enjoy quizzes", "Interactive quizzes are popular", "Every student dislikes textbooks", "Students engage with quizzes"], "correct_index": 2, "explanation": "'Every student dislikes textbooks' goes far beyond the text."},
            {"id": "rc-p5", "difficulty": "Intermediate", "question": "Passage: 'While electric buses cut tailpipe emissions, charging depots require careful planning.' The author is primarily:", "options": ["Dismissing electric buses", "Noting a benefit alongside a practical requirement", "Arguing against public transit", "Ignoring infrastructure"], "correct_index": 1, "explanation": "'While A, B' balances a benefit with an operational need."},
            {"id": "rc-p6", "difficulty": "Easy", "question": "In vocabulary-in-context questions, what should guide your choice?", "options": ["Alphabetical order", "Surrounding sentence meaning", "Word length", "First dictionary entry only"], "correct_index": 1, "explanation": "Context determines the intended sense of a word."},
            {"id": "rc-p7", "difficulty": "Intermediate", "question": "Passage: 'Data visualizations clarify trends faster than dense tables.' What does this imply?", "options": ["Tables have no use", "Visual charts aid rapid trend comprehension", "Charts never mislead", "Numbers are unnecessary"], "correct_index": 1, "explanation": "Directly matches 'clarify trends faster'."},
            {"id": "rc-p8", "difficulty": "Intermediate", "question": "What is the tone of a passage presenting pros and cons neutrally?", "options": ["Objective", "Sarcastic", "Hostile", "Euphoric"], "correct_index": 0, "explanation": "Balanced presentation without emotional bias is objective."},
            {"id": "rc-p9", "difficulty": "Advanced", "question": "Passage: 'Sleep consolidates memory; skipping rest before exams undermines recall.' What does the passage advise against?", "options": ["Taking mock tests", "Pulling all-nighters before exams", "Studying in daylight", "Reviewing formulas"], "correct_index": 1, "explanation": "Skipping rest undermines recall."},
            {"id": "rc-p10", "difficulty": "Advanced", "question": "A valid inference must ALWAYS be:", "options": ["An outside fact", "Supported by evidence in the passage", "An extreme claim", "Identical word-for-word"], "correct_index": 1, "explanation": "Inferences are reasoned conclusions backed by the text."},
        ],
    },
]


async def seed_institutes(db) -> None:
    now = datetime.now(timezone.utc)
    if await db.institutes.count_documents({}) == 0:
        for name, code, city, state in INSTITUTES:
            await db.institutes.update_one(
                {"code": code},
                {
                    "$setOnInsert": {
                        "name": name,
                        "code": code,
                        "city": city,
                        "state": state,
                        "is_custom": False,
                        "created_at": now,
                    }
                },
                upsert=True,
            )


async def seed_curriculum_and_assessments(db) -> None:
    now = datetime.now(timezone.utc)

    # 1. Seed 3 Sections
    for sec in SECTIONS:
        await db.sections.update_one(
            {"slug": sec["slug"]},
            {"$set": sec},
            upsert=True,
        )

    # 2. Seed all 42 modules (19 QA + 14 LR + 9 VA) if not yet populated
    if await db.modules.count_documents({}) < 42:
        await db.modules.delete_many({})
        await db.module_progress.delete_many({})
        for mod in build_all_42_modules():
            doc = dict(mod)
            doc["is_published"] = True
            doc["is_archived"] = False
            doc["created_at"] = now
            doc["updated_at"] = now
            await db.modules.insert_one(doc)

    # 3. Seed Homework Assignments across sections if empty
    if await db.homework_assignments.count_documents({}) == 0:
        qa_mod = await db.modules.find_one({"section": "Quantitative Aptitude", "order": 1})
        lr_mod = await db.modules.find_one({"section": "Logical Reasoning", "order": 1})
        va_mod = await db.modules.find_one({"section": "Verbal Ability", "order": 1})
        due = (now + timedelta(days=7)).strftime("%Y-%m-%d")
        if qa_mod:
            await db.homework_assignments.insert_one(
                {
                    "module_id": qa_mod["_id"],
                    "module_title": qa_mod["title"],
                    "section": qa_mod["section"],
                    "title": "Week 1 Homework: Number System & Divisibility Drills",
                    "instructions": (
                        "Answer all 3 objective checks and briefly explain your divisibility strategy."
                    ),
                    "due_date": due,
                    "max_marks": 20,
                    "objective_questions": [
                        {
                            "id": "hw-q1",
                            "question": "Find the remainder when 643 is divided by 9.",
                            "options": ["2", "4", "6", "8"],
                            "correct_index": 1,
                            "marks": 5,
                            "explanation": "6 + 4 + 3 = 13 -> 13 mod 9 = 4.",
                        },
                        {
                            "id": "hw-q2",
                            "question": "What is the unit digit of 7^21?",
                            "options": ["1", "3", "7", "9"],
                            "correct_index": 2,
                            "marks": 5,
                            "explanation": "21 mod 4 = 1, so unit digit is 7^1 = 7.",
                        },
                        {
                            "id": "hw-q3",
                            "question": "If HCF(a, b) = 15 and LCM(a, b) = 180, with a = 45, find b.",
                            "options": ["45", "60", "75", "90"],
                            "correct_index": 1,
                            "marks": 5,
                            "explanation": "b = (15 × 180) / 45 = 60.",
                        },
                    ],
                    "created_by_name": "Dr. Meera Nair",
                    "is_active": True,
                    "created_at": now,
                }
            )
        if lr_mod:
            await db.homework_assignments.insert_one(
                {
                    "module_id": lr_mod["_id"],
                    "module_title": lr_mod["title"],
                    "section": lr_mod["section"],
                    "title": "Week 1 Homework: Blood Relations Tree Drill",
                    "instructions": "Solve the relation check and sketch a 3-generation family tree explanation.",
                    "due_date": due,
                    "max_marks": 15,
                    "objective_questions": [
                        {
                            "id": "hw-lr1",
                            "question": "A is B's father and B is C's mother. How is A related to C?",
                            "options": ["Uncle", "Grandfather", "Brother", "Cousin"],
                            "correct_index": 1,
                            "marks": 5,
                            "explanation": "A is C's maternal grandfather.",
                        }
                    ],
                    "created_by_name": "Dr. Meera Nair",
                    "is_active": True,
                    "created_at": now,
                }
            )
        if va_mod:
            await db.homework_assignments.insert_one(
                {
                    "module_id": va_mod["_id"],
                    "module_title": va_mod["title"],
                    "section": va_mod["section"],
                    "title": "Week 1 Homework: Articles & Determiners",
                    "instructions": "Complete the article check and write 2 example sentences using 'an' before silent consonants.",
                    "due_date": due,
                    "max_marks": 15,
                    "objective_questions": [
                        {
                            "id": "hw-va1",
                            "question": "He is ___ honest officer at ___ university.",
                            "options": ["a, an", "an, a", "an, an", "a, a"],
                            "correct_index": 1,
                            "marks": 5,
                            "explanation": "'honest' starts with a vowel sound ('an'); 'university' starts with 'yu' ('a').",
                        }
                    ],
                    "created_by_name": "Dr. Meera Nair",
                    "is_active": True,
                    "created_at": now,
                }
            )

    # 4. Seed 330-Question Bank (110 per section) if not yet populated
    if await db.question_bank.count_documents({}) < 300:
        await db.question_bank.delete_many({})
        bank_docs = build_all_bank_questions()
        if bank_docs:
            await db.question_bank.insert_many(bank_docs)

    # 5. Seed 4 Weekly Assessment Categories (30 questions: 10 Easy, 10 Intermediate, 10 Advanced, 30 mins)
    due_date = (now + timedelta(days=5)).strftime("%Y-%m-%d")
    assessment_specs = [
        {
            "title": "Week 1: Quantitative Aptitude Assessment",
            "category": "Quantitative Aptitude",
            "week_label": "Week 1",
            "due_date": due_date,
            "description": "30-question randomized weekly test (10 Easy, 10 Intermediate, 10 Advanced) covering Quantitative Aptitude.",
            "question_count": 30,
            "duration_minutes": 30,
            "marks_per_question": 1,
            "total_marks": 30,
            "difficulty_distribution": {"Easy": 33, "Intermediate": 34, "Advanced": 33},
            "section_distribution": {"Quantitative Aptitude": 30},
            "order": 1,
            "is_active": True,
        },
        {
            "title": "Week 2: Logical Reasoning Assessment",
            "category": "Logical Reasoning",
            "week_label": "Week 2",
            "due_date": due_date,
            "description": "30-question randomized weekly test (10 Easy, 10 Intermediate, 10 Advanced) covering Logical Reasoning.",
            "question_count": 30,
            "duration_minutes": 30,
            "marks_per_question": 1,
            "total_marks": 30,
            "difficulty_distribution": {"Easy": 33, "Intermediate": 34, "Advanced": 33},
            "section_distribution": {"Logical Reasoning": 30},
            "order": 2,
            "is_active": True,
        },
        {
            "title": "Week 3: Verbal Ability Assessment",
            "category": "Verbal Ability",
            "week_label": "Week 3",
            "due_date": due_date,
            "description": "30-question randomized weekly test (10 Easy, 10 Intermediate, 10 Advanced) covering Verbal Ability.",
            "question_count": 30,
            "duration_minutes": 30,
            "marks_per_question": 1,
            "total_marks": 30,
            "difficulty_distribution": {"Easy": 33, "Intermediate": 34, "Advanced": 33},
            "section_distribution": {"Verbal Ability": 30},
            "order": 3,
            "is_active": True,
        },
        {
            "title": "Week 4: Combined Soft Skills Assessment",
            "category": "Combined",
            "week_label": "Week 4",
            "due_date": due_date,
            "description": "30-question full placement simulation combining Quantitative Aptitude, Logical Reasoning, and Verbal Ability.",
            "question_count": 30,
            "duration_minutes": 30,
            "marks_per_question": 1,
            "total_marks": 30,
            "difficulty_distribution": {"Easy": 33, "Intermediate": 34, "Advanced": 33},
            "section_distribution": {
                "Quantitative Aptitude": 10,
                "Logical Reasoning": 10,
                "Verbal Ability": 10,
            },
            "order": 4,
            "is_active": True,
        },
    ]
    for spec in assessment_specs:
        await db.assessments.update_one(
            {"category": spec["category"]},
            {"$set": {**spec, "updated_at": now}, "$setOnInsert": {"created_at": now}},
            upsert=True,
        )


async def seed_database(force_if_empty: bool = True) -> None:
    db = get_db()
    await seed_institutes(db)
    await seed_curriculum_and_assessments(db)

    if settings.APP_ENV.lower() == "production":
        # Never create publicly known demo accounts in production.
        email = settings.ADMIN_BOOTSTRAP_EMAIL.strip().lower()
        password = settings.ADMIN_BOOTSTRAP_PASSWORD
        if email and password and len(password) >= 12:
            existing_admin = await db.users.find_one({"email": email})
            now = datetime.now(timezone.utc)
            password_hash = await hash_password(password)
            if existing_admin:
                if existing_admin.get("role") != "admin":
                    raise RuntimeError(
                        "ADMIN_BOOTSTRAP_EMAIL belongs to a non-admin account. "
                        "Set ADMIN_BOOTSTRAP_EMAIL to a dedicated admin email."
                    )
                # Keep the configured bootstrap credentials in sync with an
                # existing admin account, including accounts created earlier.
                await db.users.update_one(
                    {"_id": existing_admin["_id"]},
                    {"$set": {
                        "password_hash": password_hash,
                        "is_active": True,
                        "updated_at": now,
                    }},
                )
            else:
                await db.users.insert_one({
                    "full_name": "Platform Administrator",
                    "email": email,
                    "password_hash": password_hash,
                    "role": "admin",
                    "department": "Administration",
                    "is_active": True,
                    "created_at": now,
                    "updated_at": now,
                })
        return

    if force_if_empty and await db.users.count_documents({}) > 0:
        return

    now = datetime.now(timezone.utc)
    student_hash = await hash_password("Password123!")
    faculty_hash = await hash_password("FacultyPass123!")
    admin_hash = await hash_password("AdminPass123!")

    async def upsert_user(filter_q, doc):
        existing = await db.users.find_one(filter_q)
        if existing:
            return existing
        res = await db.users.insert_one(doc)
        doc["_id"] = res.inserted_id
        return doc

    default_inst = await db.institutes.find_one({"code": "MSRIT-BLR"})
    default_inst_id = str(default_inst["_id"]) if default_inst else ""
    default_inst_name = default_inst["name"] if default_inst else "M.S. Ramaiah Institute of Technology, Bengaluru"

    student = await upsert_user(
        {"email": "student@college.edu"},
        {
            "full_name": "Aarav Sharma",
            "username": "aarav_sharma",
            "email": "student@college.edu",
            "password_hash": student_hash,
            "role": "student",
            "usn": "1MS24CS042",
            "branch": "Computer Science and Engineering (CSE)",
            "semester": 5,
            "institute_id": default_inst_id,
            "institute_code": "MSRIT-BLR",
            "institute_name": default_inst_name,
            "points": 0,
            "streak_days": 3,
            "is_active": True,
            "created_at": now,
            "updated_at": now,
        },
    )
    faculty = await upsert_user(
        {"email": "faculty@ssp.edu"},
        {
            "full_name": "Dr. Meera Nair",
            "email": "faculty@ssp.edu",
            "password_hash": faculty_hash,
            "role": "faculty",
            "department": "Aptitude & Placement Training",
            "is_active": True,
            "created_at": now,
            "updated_at": now,
        },
    )
    await upsert_user(
        {"email": "admin@ssp.edu"},
        {
            "full_name": "Platform Administrator",
            "email": "admin@ssp.edu",
            "password_hash": admin_hash,
            "role": "admin",
            "department": "Academic Excellence",
            "is_active": True,
            "created_at": now,
            "updated_at": now,
        },
    )

    await db.platform_settings.update_one(
        {"_id": "global"},
        {
            "$setOnInsert": {
                "assessment_weight": 0.40,
                "activities_weight": 0.40,
                "modules_weight": 0.20,
                "passing_readiness_threshold": 70.0,
                "updated_at": now,
            }
        },
        upsert=True,
    )

    await db.faculty_assignments.update_one(
        {"student_id": student["_id"]},
        {
            "$setOnInsert": {
                "student_id": student["_id"],
                "faculty_id": faculty["_id"],
                "created_at": now,
                "updated_at": now,
            }
        },
        upsert=True,
    )

    if await db.notifications.count_documents({"user_id": student["_id"]}) == 0:
        await db.notifications.insert_one(
            {
                "user_id": student["_id"],
                "title": "Welcome to SSDP!",
                "message": "Explore Quantitative Aptitude, Logical Reasoning, and Verbal Ability modules, or take an independent timed assessment.",
                "kind": "info",
                "link": "/student/modules",
                "is_read": False,
                "created_at": now,
            }
        )


async def _cli_main():
    await connect_db()
    await seed_database(force_if_empty=False)
    print("SSDP database seeded successfully.")


if __name__ == "__main__":
    asyncio.run(_cli_main())
