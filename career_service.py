# career_service.py
"""
CareerService Component.
Populates the Skill Audit tab with comprehensive skills for all 9 core developer tracks.
"""

class CareerService:

    _CAREER_SKILLS = {
        "Data Scientist": ["Python", "Database", "OOP Principles", "Git"],
        "Software Engineer": ["Python", "OOP Principles", "System Design", "Git", "Testing"],
        "Web Developer": ["System Design", "OOP Principles", "Git", "Testing"],
        "Mobile App Developer": ["OOP Principles", "System Design", "Git", "Testing"],
        "AI Engineer": ["Python", "OOP Principles", "Database", "System Design", "Git"],
        "DevOps Engineer": ["System Design", "Git", "Testing", "Python"],
        "Cybersecurity Analyst": ["System Design", "Database", "Git", "Testing"],
        "Game Developer": ["OOP Principles", "System Design", "Git", "Testing"],
        "Embedded Systems Engineer": ["Python", "OOP Principles", "System Design", "Git"]
    }

    @staticmethod
    def get_skills(career: str):
        # Fallback to standard core stack if unexpected track is chosen
        return CareerService._CAREER_SKILLS.get(
            career, ["Python", "OOP Principles", "System Design", "Git", "Testing"]
        )