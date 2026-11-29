# interview_manager.py
"""
Member 2 — Adaptive Field-Specific Interview Engine
Responsibility: Run the interview loop, select tailored questions based on both the
active field track and current adaptive difficulty tier, and evaluate answers.
"""
from skill_gap import SkillGapAnalyzer


class InterviewManager:
    # Restructured Question Bank matching the requested blueprint across all 9 core tracks
    QUESTION_BANK = {
        "Data Scientist": {
            "Python": {
                "easy": "Explain the core concepts of Python and where it's typically used in managing large datasets or building pipelines.",
                "medium": "Explain the difference between indexing and slicing in NumPy arrays, and describe how you handle missing dataset values using Pandas.",
                "hard": "How would you optimize a Python script processing a 50GB dataset? Talk about memory usage, chunking, and how database indexing alters your retrieval speeds."
            }
        },
        "Software Engineer": {
            "OOP Principles": {
                "easy": "What is OOP and how do its core principles help write modular, maintainable software?",
                "medium": "Explain the difference between composition and inheritance. When would you prefer one over the other in production software?",
                "hard": "How would you design a plugin system using advanced OOP principles and design patterns?"
            },
            "Git": {
                "easy": "What is Git and what is version control?",
                "medium": "Explain the difference between git merge and git rebase. When would a team prefer one over the other during active development feature loops?",
                "hard": "How would you recover a commit that was lost after a hard reset using advanced Git reflogs?"
            },
            "Testing": {
                "easy": "What is unit testing and why do we write tests?",
                "medium": "Explain the difference between TDD and traditional testing methods.",
                "hard": "How would you design a mocking strategy for a flaky third-party payment API inside your automated testing suite to maintain strict CI/CD stability?"
            }
        },
        "Web Developer": {
            "System Design": {
                "easy": "What is system scalability and why does it matter when developing user-facing web applications?",
                "medium": "Explain the difference between horizontal and vertical scaling for a web application encountering sudden seasonal user spikes.",
                "hard": "How would you design a highly available microservices web architecture utilizing token-based authentication and secure session caching across servers?"
            }
        },
        "Mobile App Developer": {
            "OOP Principles": {
                "easy": "Explain the core concepts of Object-Oriented Programming and how encapsulation impacts local mobile feature components.",
                "medium": "Explain the difference between inheritance and composition when structuring reusable UI components or API service layers for Android/iOS apps.",
                "hard": "How would you implement design patterns to optimize memory lifecycle management within a mobile UI context?"
            },
            "Git": {
                "easy": "What is version control and why is it crucial for mobile release branching states?",
                "medium": "Explain how merge conflict flows impact a multi-developer team pushing to iOS/Android staging branches.",
                "hard": "How would you safely design an offline-first mobile sync architecture using Git-style conflict resolution logic for locally stored device databases?"
            }
        },
        "AI Engineer": {
            "Python": {
                "easy": "Explain how core Python data structures apply specifically to loading model parameters and tokenized data weights.",
                "medium": "Describe how you use Python tools to manage model training dependencies and reproducibility environments.",
                "hard": "How would you optimize a Python runtime processing tensor transformations under multi-threaded bottlenecks?"
            },
            "Database": {
                "easy": "What is the baseline difference between relational and non-relational database formats?",
                "medium": "Explain the structural difference between SQL and NoSQL backends when deciding where to warehouse massive, unstructured vector embeddings.",
                "hard": "How would you design a highly scalable neural network inference pipeline using OOP factories to swap out model weights dynamically without downtime?"
            }
        },
        "DevOps Engineer": {
            "Git": {
                "easy": "What is version control, and how does Git act as the foundational source of truth in automated deployment pipelines?",
                "medium": "Explain how branch security strategies protect production code from unauthorized automated deployments.",
                "hard": "How would you design a fallback strategy using Git tags and automated rollback loops when a corrupted container gets deployed to horizontal microservices?"
            },
            "Testing": {
                "easy": "What is continuous integration testing?",
                "medium": "Describe a production problem you solved using continuous integration testing scripts to prevent broken configuration files from hitting live clusters.",
                "hard": "How do you orchestrate automated integration/smoke testing environments using clean sandboxed configurations?"
            }
        },
        "Cybersecurity Analyst": {
            "Database": {
                "easy": "What is the structural security difference between SQL and NoSQL systems when analyzing input fields for injection vulnerabilities?",
                "medium": "Explain database indexing and how you would query security log databases efficiently to detect real-time network anomalies.",
                "hard": "How do you optimize large-scale distributed logging indexes to prevent log ingestion dropouts during a DDoS attack?"
            },
            "Git": {
                "easy": "What is version control and why is it used to monitor infrastructure configuration compliance?",
                "medium": "How do you audit repository commit histories to ensure secrets or operational keys haven't been leaked?",
                "hard": "How would you recover a critical security configuration file that was deleted after an incident using Git reflogs, and how do you protect history from tampering?"
            }
        },
        "Game Developer": {
            "OOP Principles": {
                "easy": "Explain OOP principles and how polymorphing applies directly to spawning different game entities (e.g., enemies, items).",
                "medium": "Explain how deep inheritance structures can cause performance bottlenecks in real-time game engines.",
                "hard": "How would you design an optimization strategy using object pooling patterns in OOP to minimize memory leaks during rapid game scene loading states?"
            },
            "System Design": {
                "easy": "What is scalability in multiplayer matchmaking server environments?",
                "medium": "Explain the difference between vertical and horizontal scaling when planning server architectures for multiplayer matchmaking backend instances.",
                "hard": "How would you design a low-latency authoritative state server structure for real-time multiplayer coordination?"
            }
        },
        "Embedded Systems Engineer": {
            "Python": {
                "easy": "What is Python and how is it used as an external testing tool or automation script framework to evaluate firmware hardware components?",
                "medium": "Explain the differences between a list and a tuple in Python, highlighting memory footprint allocations for microcontrollers running test scripts.",
                "hard": "How would you write a custom OOP wrapper package in Python to communicate with an external microchip over serial ports, balancing strict timing limits?"
            }
        }
    }

    CONSISTENCY_THRESHOLD = 2

    def __init__(self, skill_scores=None, max_questions=3):
        self.skill_scores = dict(skill_scores or {})
        self.current_career = "Default"

        # FIX: Fallback to global keys if ratings are completely empty on initialization
        self.skill_order = list(self.skill_scores.keys()) if self.skill_scores else list(self.QUESTION_BANK.keys())

        self.max_questions = max_questions
        self.conversation_history = []
        self.answer_scores = {}
        self.asked_log = []

        self.finished = False
        self.current_question = None
        self.current_skill = None
        self.current_difficulty = None

    def start(self):
        self.finished = False
        self.conversation_history.clear()
        self.answer_scores.clear()
        self.asked_log.clear()
        self.current_question = self._select_next_question()
        return self.current_question

    def submit_answer(self, answer):
        if self.finished:
            return "Interview is already completed."

        score = self._evaluate_answer(answer)
        skill = self.current_skill

        self.conversation_history.append({
            "skill": skill,
            "difficulty": self.current_difficulty,
            "question": self.current_question,
            "answer": answer,
            "evaluated_score": score,
        })
        self.answer_scores.setdefault(skill, []).append(score)

        response = self._feedback_text(score)

        if len(self.conversation_history) >= self.max_questions:
            self.finished = True
            self.current_question = None
            response += "\n\nInterview Completed. Thank you!"
        else:
            self.current_question = self._select_next_question()
            response += f"\n\nNext Question:\n{self.current_question}"

        return response

    def is_finished(self):
        return self.finished

    def set_skill_ratings(self, ratings: dict, career: str = "Default"):
        self.skill_scores.update(ratings)
        self.current_career = career
        self.skill_order = list(ratings.keys()) if ratings else list(self.QUESTION_BANK.keys())

    def get_average_skill_score(self):
        if not self.skill_scores:
            return 0.0
        return sum(self.skill_scores.values()) / len(self.skill_scores)

    def get_interview_derived_scores(self):
        """Mengira purata markah temuduga yang dinilai bagi setiap komponen kemahiran."""
        return {
            skill: round(sum(scores) / len(scores), 2)
            for skill, scores in self.answer_scores.items()
            if scores
        }

    def get_combined_scores(self):
        """
        Menggabungkan penarafan kendiri slider dengan prestasi temuduga.
        Jika sesuatu kemahiran belum ditemuduga, ia kekal mengikut nilai slider.
        Jika sudah ditemuduga, ia mengambil purata (tally seimbang) antara kedua-duanya.
        """
        combined = dict(self.skill_scores)
        derived_scores = self.get_interview_derived_scores()

        for skill, slider_val in combined.items():
            if skill in derived_scores:
                # Menggunakan formula purata adil: (Nilai Slider + Nilai Interview) / 2
                combined[skill] = round((slider_val + derived_scores[skill]) / 2, 2)

        return combined


    def get_skill_gap_report(self, weights=None):
        return SkillGapAnalyzer.build_report(self.get_combined_scores(), weights=weights)

    def get_full_report(self, weights=None):
        return {
            "skill_gap_report": self.get_skill_gap_report(weights=weights),
            "next_question": self.current_question,
            "interview_state": "complete" if self.finished else "continue",
        }

    def _evaluate_answer(self, answer):
        text = answer.strip()
        if len(text) < 10:
            return 1

        score = 2
        lower = text.lower()
        if "because" in lower or "example" in lower:
            score += 1
        if len(text) > 120:
            score += 1
        if any(term in lower for term in
               ("class", "index", "api", "commit", "query", "def ", "architecture", "pandas", "scaling", "buffer")):
            score += 1
        return min(score, 5)

    def _feedback_text(self, score):
        if score <= 1:
            return "Your answer is too short. Try to elaborate more next time."
        elif score >= 4:
            return "Excellent technical explanation with reasoning 👍"
        else:
            return "Not bad, but try adding more concrete architectural context."

    def _is_inconsistent(self, skill):
        scores = self.answer_scores.get(skill, [])
        if len(scores) < 2:
            return False
        return max(scores) - min(scores) >= self.CONSISTENCY_THRESHOLD

    def _select_next_question(self):
        skill = self._pick_skill()
        self.current_skill = skill
        recent_scores = self.answer_scores.get(skill, [])

        if self._is_inconsistent(skill):
            difficulty = "medium"
        else:
            effective_score = recent_scores[-1] if recent_scores else self.skill_scores.get(skill, 2)
            if effective_score <= 2:
                difficulty = "easy"
            elif effective_score <= 3.5:
                difficulty = "medium"
            else:
                difficulty = "hard"

        self.current_difficulty = difficulty
        question = self._get_question(skill, difficulty)
        self.asked_log.append({"skill": skill, "difficulty": difficulty, "question": question})
        return question

    _GENERIC_TEMPLATES = {
        "easy": "Explain how core concepts of {skill} apply specifically to a role as a {career}.",
        "medium": "Describe a production scenario where you utilized {skill} to address field requirements in {career}.",
        "hard": "How would you optimize or safely design a scalable production component utilizing {skill} for a high-performance {career} architecture?",
    }

    def _get_question(self, skill, difficulty):
        # First check if the career exists in the question bank, then check the skill inside that career
        career_bank = self.QUESTION_BANK.get(self.current_career)
        if career_bank and skill in career_bank:
            skill_bank = career_bank.get(skill)
            return skill_bank.get(difficulty, skill_bank["easy"])

        # Global multi-field fallback template fallback if specific track/skill combo isn't completely hardcoded
        template = self._GENERIC_TEMPLATES.get(difficulty, self._GENERIC_TEMPLATES["easy"])
        return template.format(skill=skill, career=self.current_career)

    def _pick_skill(self):
        asked_skills = {log["skill"] for log in self.asked_log}
        for skill in self.skill_order:
            if skill not in asked_skills:
                return skill
        combined = self.get_combined_scores()
        if combined:
            return min(combined, key=combined.get)
        return self.skill_order[len(self.asked_log) % len(self.skill_order)]