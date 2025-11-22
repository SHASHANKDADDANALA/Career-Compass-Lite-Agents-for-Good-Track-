from __future__ import annotations

import string
from dataclasses import dataclass
from typing import Dict, List

from .session import SessionState
from .tools import get_resources
from .utils import log


@dataclass
class ProfileAgent:
    """
    Agent 1: Collect and structure a user's profile via CLI.

    Output:
        session.profile = {
            "education": <str>,
            "skills": <list[str]>,  # normalized (lowercase, stripped)
            "projects": <str or list[str]>
        }
    """

    def run(self, session: SessionState) -> Dict:
        log("Running ProfileAgent...")
        print("\nLet's start by capturing your profile.\n")

        education = input("1) What is your highest education (e.g., 'B.Tech in CSE')? ").strip()

        raw_skills = input(
            "2) List your key skills (comma-separated, e.g., 'Python, SQL, communication'): "
        ).strip()
        skills_list = [s.strip().lower() for s in raw_skills.split(",") if s.strip()]

        projects = input(
            "3) Briefly describe a project or two (you can keep this short): "
        ).strip()

        profile = {
            "education": education,
            "skills": skills_list,
            "projects": projects,
        }

        session.profile = profile
        log("ProfileAgent finished and updated session.profile", level="DEBUG")
        return profile


@dataclass
class PathAgent:
    """
    Agent 2: Analyze job description + profile and build a learning path.

    Steps (simplified and deterministic):
        - Extract simple keywords from job description.
        - Pick top 5–10 as required_skills.
        - gap_skills = required_skills not already in profile["skills"].
        - For each gap skill, call get_resources(skill).
        - Build a week-by-week roadmap.
    """

    max_required_skills: int = 10
    min_required_skills: int = 5
    total_weeks: int = 6  # you can change this to 8 if you prefer

    # Very small, hand-written stopword list for basic filtering
    STOPWORDS = {
        "and",
        "or",
        "the",
        "a",
        "an",
        "to",
        "of",
        "in",
        "for",
        "with",
        "on",
        "as",
        "by",
        "is",
        "are",
        "you",
        "we",
        "our",
        "your",
        "at",
        "from",
        "be",
        "this",
        "that",
        "role",
        "job",
        "will",
        "using",
        "use",
        "junior",
        "senior",
        "associate",
        "developer",
        "engineer",
    }

    def run(self, session: SessionState) -> Dict:
        if not session.profile:
            raise ValueError("Profile must be set in session before running PathAgent.")
        if not session.job_description:
            raise ValueError("Job description must be set in session before running PathAgent.")

        log("Running PathAgent...")
        profile_skills = session.profile.get("skills", [])

        required_skills = self._extract_required_skills(session.job_description)
        gap_skills = [skill for skill in required_skills if skill not in profile_skills]

        roadmap = self._build_roadmap(gap_skills)

        learning_path = {
            "required_skills": required_skills,
            "gap_skills": gap_skills,
            "roadmap": roadmap,
        }

        session.learning_path = learning_path
        log("PathAgent finished and updated session.learning_path", level="DEBUG")
        return learning_path

    def _extract_required_skills(self, job_description: str) -> List[str]:
        """
        Very simple keyword extraction:
            - lowercase
            - remove punctuation
            - split on whitespace
            - filter stopwords and tiny tokens
            - keep unique tokens in order of appearance
        """
        text = job_description.lower()
        # Replace punctuation with spaces
        translator = str.maketrans({ch: " " for ch in string.punctuation})
        text = text.translate(translator)

        tokens = text.split()
        unique_keywords: List[str] = []
        for t in tokens:
            if len(t) < 3:
                continue
            if t in self.STOPWORDS:
                continue
            if t not in unique_keywords:
                unique_keywords.append(t)

        # Take between 5 and 10 keywords, depending on availability
        if len(unique_keywords) < self.min_required_skills:
            required = unique_keywords
        else:
            required = unique_keywords[: self.max_required_skills]

        return required

    def _build_roadmap(self, gap_skills: List[str]) -> List[Dict]:
        """
        Build a simple week-by-week roadmap.

        Strategy:
            - We have a fixed number of weeks (total_weeks).
            - Assign each gap skill to a week in a round-robin fashion.
            - Aggregate the resources for each week.
        """
        if not gap_skills:
            # No gaps: suggest general strengthening of existing skills
            return [
                {
                    "week": i + 1,
                    "focus_skills": ["deepen existing strengths"],
                    "resources": [
                        "Pick one existing skill each week and build a mini-project around it."
                    ],
                }
                for i in range(self.total_weeks)
            ]

        # Initialize empty structure
        weeks: List[Dict] = []
        for i in range(self.total_weeks):
            weeks.append(
                {
                    "week": i + 1,
                    "focus_skills": [],
                    "resources": [],
                }
            )

        # Assign skills round-robin
        for index, skill in enumerate(gap_skills):
            week_index = index % self.total_weeks
            weeks[week_index]["focus_skills"].append(skill)
            weeks[week_index]["resources"].extend(get_resources(skill))

        return weeks


@dataclass
class ResumeAgent:
    """
    Agent 3: Generate a resume summary and bullet points tailored to the target role.

    Output:
        session.resume_outline = {
            "summary": <str>,
            "bullets": <list[str]>
        }
    """

    def run(self, session: SessionState) -> Dict:
        if not session.profile:
            raise ValueError("Profile must be set in session before running ResumeAgent.")
        if not session.job_description:
            raise ValueError("Job description must be set in session before running ResumeAgent.")

        log("Running ResumeAgent...")

        profile = session.profile
        job_description = session.job_description

        target_role = self._extract_target_role(job_description)
        summary = self._build_summary(profile, target_role)
        bullets = self._build_bullets(profile, target_role, session.learning_path)

        resume_outline = {"summary": summary, "bullets": bullets}
        session.resume_outline = resume_outline
        log("ResumeAgent finished and updated session.resume_outline", level="DEBUG")
        return resume_outline

    def _extract_target_role(self, job_description: str) -> str:
        """
        Very simple heuristic: take the first line and trim, then remove anything after '-' or '–'.
        """
        first_line = job_description.strip().splitlines()[0]
        for sep in (" - ", " – ", " | ", " at "):
            if sep in first_line:
                first_line = first_line.split(sep)[0]
        return first_line.strip() or "Target Role"

    def _build_summary(self, profile: Dict, target_role: str) -> str:
        education = profile.get("education", "a student or early-career professional")
        skills = profile.get("skills", [])
        skills_text = ", ".join(skills) if skills else "foundational skills"

        return (
            f"{education} aspiring to grow into the role of {target_role}. "
            f"Comfortable with core skills including {skills_text}. "
            "Eager to apply academic knowledge and personal projects in real-world settings, "
            "while rapidly building any missing skills required for the role. "
            "Motivated by continuous learning, collaboration, and delivering meaningful impact."
        )

    def _build_bullets(
        self,
        profile: Dict,
        target_role: str,
        learning_path: Dict | None,
    ) -> List[str]:
        bullets: List[str] = []

        projects = profile.get("projects", "").strip()
        skills = profile.get("skills", [])

        if projects:
            bullets.append(
                f"Applied {', '.join(skills[:3])} in projects such as: {projects} "
                f"to solve practical problems aligned with {target_role}."
            )
        else:
            bullets.append(
                f"Built small personal projects to practice {', '.join(skills[:3])} "
                f"and explore topics relevant to {target_role}."
            )

        if skills:
            bullets.append(
                f"Strong foundation in {', '.join(skills)} with a focus on writing clean, "
                "readable code and learning from feedback."
            )

        if learning_path and learning_path.get("gap_skills"):
            gap_skills = learning_path["gap_skills"]
            gap_text = ", ".join(gap_skills)
            bullets.append(
                f"Currently following a structured {len(learning_path.get('roadmap', []))}-week "
                f"learning plan to build skills in: {gap_text}."
            )

        bullets.append(
            "Demonstrates a growth mindset by seeking feedback, iterating on projects, "
            "and actively tracking progress against a personal learning roadmap."
        )

        # Ensure between 3 and 5 bullets (truncate if too long)
        return bullets[:5]
