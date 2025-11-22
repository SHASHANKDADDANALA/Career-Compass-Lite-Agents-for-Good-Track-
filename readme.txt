# Career Compass – Lite  
_A tiny multi-agent CLI app for students & early-career professionals_

**Track:** Agents for Good

Career planning is often overwhelming for students and early-career professionals. They might have some education and a few projects, but they struggle to map these to real job descriptions. Figuring out what skills are actually required, where the gaps are, and how to close them in a structured way can be confusing and stressful.

At the same time, writing a tailored resume for each role is hard. Many learners don’t know how to translate their projects and skills into employer-friendly bullet points, or how to show that they are actively learning the missing skills.

Career Compass – Lite is a small but complete multi-agent system that runs entirely in your terminal. It asks you for your profile, analyzes a target job description, and then generates both a learning path and a resume outline customized to that role. All of this is done using three simple agents, a custom tool, and a lightweight persisted session.

---

## Architecture

The project demonstrates a **sequential multi-agent pipeline** with exactly three agents and a simple session/memory layer:

1. **ProfileAgent**  
   - Interacts with the user over CLI.  
   - Collects `education`, `skills` (comma-separated then normalized), and `projects`.  
   - Writes a structured `profile` dict into `SessionState`.

2. **PathAgent**  
   - Reads `profile` and `job_description` from the session.  
   - Extracts simple keywords from the job description (basic tokenization + stopwords).  
   - Determines:
     - `required_skills` – top 5–10 keywords.
     - `gap_skills` – required skills not already in the user’s `profile["skills"]`.
   - For each `gap_skill`, calls the **custom tool** `get_resources(skill)` which returns 1–2 example learning resources (hard-coded, no external APIs).  
   - Builds a 6-week **learning roadmap** where gap skills are distributed week-by-week with resources.  
   - Writes the `learning_path` dict into `SessionState`.

3. **ResumeAgent**  
   - Reads `profile`, `job_description`, and optionally `learning_path` from the session.  
   - Extracts a simple `target_role` from the first line of the job description.  
   - Produces a `resume_outline` dict with:
     - `summary` – a 3–4 sentence professional summary combining education, skills, and role.
     - `bullets` – 3–5 bullet points that highlight projects, relevant skills, and learning mindset.  
   - Writes the `resume_outline` into `SessionState`.

### Session & Memory

A `SessionState` dataclass in `src/session.py` represents the “memory” of a conversation:

```python
@dataclass
class SessionState:
    user_id: str
    profile: dict | None
    job_description: str | None
    learning_path: dict | None
    resume_outline: dict | None
