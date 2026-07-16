"""The dataset: Input + Expected.

Phase 2 Module 1 calls these two of the four parts of any eval. Keeping them in their
own file (away from the SUT and the scorer) is not tidiness — it is what lets you swap
the system under test without touching the questions, which is the whole premise of the
driver/capture split you build in Phase 4.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Task:
    """One eval case.

    `category` exists so failures can be clustered later (Module 8). A pass rate tells
    you *that* something broke; a per-category breakdown starts telling you *why*.
    """

    id: str
    question: str
    expected: str
    category: str


# 40 cases across 4 categories. Small on purpose — see the README's limitations section.
# Real datasets start at ~30 and you publish at ~100+ (Module 6).
TASKS: list[Task] = [
    # --- arithmetic ---
    Task("ar-01", "What is 12 * 12?", "144", "arithmetic"),
    Task("ar-02", "What is 47 + 58?", "105", "arithmetic"),
    Task("ar-03", "What is 91 - 37?", "54", "arithmetic"),
    Task("ar-04", "What is 144 / 12?", "12", "arithmetic"),
    Task("ar-05", "What is 15 * 8?", "120", "arithmetic"),
    Task("ar-06", "What is 256 / 8?", "32", "arithmetic"),
    Task("ar-07", "What is 17 * 6?", "102", "arithmetic"),
    Task("ar-08", "What is 200 - 143?", "57", "arithmetic"),
    Task("ar-09", "What is 13 * 13?", "169", "arithmetic"),
    Task("ar-10", "What is 81 / 9?", "9", "arithmetic"),
    # --- units ---
    Task("un-01", "How many centimetres in 2 metres?", "200", "units"),
    Task("un-02", "How many minutes in 3 hours?", "180", "units"),
    Task("un-03", "How many grams in 1.5 kilograms?", "1500", "units"),
    Task("un-04", "How many millilitres in 2 litres?", "2000", "units"),
    Task("un-05", "How many hours in 5 days?", "120", "units"),
    Task("un-06", "How many seconds in 4 minutes?", "240", "units"),
    Task("un-07", "How many millimetres in 7 centimetres?", "70", "units"),
    Task("un-08", "How many days in 8 weeks?", "56", "units"),
    Task("un-09", "How many kilograms in 3000 grams?", "3", "units"),
    Task("un-10", "How many metres in 4 kilometres?", "4000", "units"),
    # --- ordering ---
    Task("or-01", "Which is larger, 0.9 or 0.11?", "0.9", "ordering"),
    Task("or-02", "Which is larger, 1/3 or 0.3?", "1/3", "ordering"),
    Task("or-03", "Which is smaller, -5 or -8?", "-8", "ordering"),
    Task("or-04", "Which is larger, 2^10 or 1000?", "2^10", "ordering"),
    Task("or-05", "Which is smaller, 0.05 or 0.5?", "0.05", "ordering"),
    Task("or-06", "Which is larger, 7/8 or 0.87?", "7/8", "ordering"),
    Task("or-07", "Which is smaller, -1 or 0?", "-1", "ordering"),
    Task("or-08", "Which is larger, 3^4 or 4^3?", "3^4", "ordering"),
    Task("or-09", "Which is smaller, 1/100 or 1/10?", "1/100", "ordering"),
    Task("or-10", "Which is larger, 0.999 or 1?", "1", "ordering"),
    # --- wordy: the category where verbosity is most likely to help ---
    Task("wo-01", "A train leaves at 2pm and arrives at 5pm. How many hours?", "3", "wordy"),
    Task("wo-02", "You buy 3 items at 4 dollars each. Total cost?", "12", "wordy"),
    Task("wo-03", "A box holds 6 eggs. How many boxes for 42 eggs?", "7", "wordy"),
    Task("wo-04", "You read 20 pages a day. Days to read 140 pages?", "7", "wordy"),
    Task("wo-05", "A shirt costs 25 dollars with 20% off. Final price?", "20", "wordy"),
    Task("wo-06", "Five friends split a 60 dollar bill. Each pays?", "12", "wordy"),
    Task("wo-07", "A car drives 60 km/h for 2.5 hours. Distance?", "150", "wordy"),
    Task("wo-08", "You save 15 dollars a week. Weeks to save 90?", "6", "wordy"),
    Task("wo-09", "A recipe for 4 needs 2 cups. Cups for 10 people?", "5", "wordy"),
    Task("wo-10", "A meeting runs 90 minutes starting 9am. End time?", "10:30", "wordy"),
]
