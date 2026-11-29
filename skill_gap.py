# skill_gap.py
"""
Member 2 — Skill Gap Scoring Engine

Responsibility: turn raw skill ratings (self-assessed and/or interview-derived)
into a structured skill-gap report. This module does NOT talk to the UI, does
NOT generate roadmaps, and does NOT pick jobs — it only scores.
"""

class SkillGapAnalyzer:
    MAX_SCORE = 5

    # ---------- Per-skill gap ----------

    @staticmethod
    def calculate_gap(user_rating):
        """Gap for a single skill: how far below the max score the user is."""
        return SkillGapAnalyzer.MAX_SCORE - user_rating

    @staticmethod
    def analyze(skill_scores):
        """
        Per-skill breakdown.
        skill_scores: {"Python": 4, "SQL": 2, ...}  (0-5 scale)
        """
        gaps = {}
        for skill, score in skill_scores.items():
            gap = SkillGapAnalyzer.calculate_gap(score)
            if gap >= 3:
                level = "High"
            elif gap >= 2:
                level = "Medium"
            else:
                level = "Low"
            gaps[skill] = {
                "rating": score,
                "gap": gap,
                "priority": level,
            }
        return gaps

    @staticmethod
    def average_gap(skill_scores):
        if not skill_scores:
            return 0
        total = sum(SkillGapAnalyzer.MAX_SCORE - v for v in skill_scores.values())
        return round(total / len(skill_scores), 2)

    # ---------- Aggregate scoring ----------

    @staticmethod
    def overall_readiness_score(skill_scores, weights=None):
        """Weighted composite readiness score, 0-100."""
        if not skill_scores:
            return 0.0

        weights = weights or {}
        total_weight = sum(weights.get(s, 1) for s in skill_scores)
        if total_weight == 0:
            return 0.0

        weighted_sum = sum(score * weights.get(s, 1) for s, score in skill_scores.items())
        max_possible = SkillGapAnalyzer.MAX_SCORE * total_weight
        return round((weighted_sum / max_possible) * 100, 1)

    @staticmethod
    def readiness_level(overall_score):
        if overall_score >= 80:
            return "Advanced"
        elif overall_score >= 60:
            return "Intermediate"
        elif overall_score >= 40:
            return "Beginner"
        else:
            return "Novice"

    @staticmethod
    def top_gaps(skill_scores, n=3):
        """Skill names with the largest gaps, worst first."""
        gaps = SkillGapAnalyzer.analyze(skill_scores)
        ranked = sorted(gaps.items(), key=lambda kv: kv[1]["gap"], reverse=True)
        return [skill for skill, _ in ranked[:n]]

    # ---------- Full report (this is what Member 3 consumes) ----------

    @staticmethod
    def build_report(skill_scores, weights=None, top_n=3):
        """The full Member 2 scoring output structural payload."""
        if not skill_scores:
            return {
                "overall_score": 0.0,
                "readiness_level": SkillGapAnalyzer.readiness_level(0.0),
                "top_gaps": [],
                "skill_breakdown": {},
            }

        overall = SkillGapAnalyzer.overall_readiness_score(skill_scores, weights)
        return {
            "overall_score": overall,
            "readiness_level": SkillGapAnalyzer.readiness_level(overall),
            "top_gaps": SkillGapAnalyzer.top_gaps(skill_scores, n=top_n),
            "skill_breakdown": SkillGapAnalyzer.analyze(skill_scores),
        }