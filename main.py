from __future__ import annotations

from pathlib import Path

from .agents import PathAgent, ProfileAgent, ResumeAgent
from .session import SessionState, load_session
from .utils import log, pretty_print_dict


def prompt_user_id() -> str:
    while True:
        user_id = input("Enter a user id (e.g., your name or email prefix): ").strip()
        if user_id:
            # sanitize a bit for filenames
            return user_id.replace(" ", "_")
        print("User id cannot be empty. Please try again.")


def prompt_job_description() -> str:
    print(
        "\nPaste your job description or role details below.\n"
        "You can paste multiple lines. When you are done, enter a blank line on its own.\n"
    )

    lines = []
    while True:
        line = input()
        if not line.strip():
            break
        lines.append(line)
    job_description = "\n".join(lines).strip()

    if not job_description:
        # Fallback: single-line prompt if user just presses enter
        job_description = input(
            "Job description was empty. Please enter at least a job title and one line of description: "
        ).strip()

    return job_description


def maybe_reuse_profile(session: SessionState) -> None:
    if not session.profile:
        return  # nothing to reuse

    print("\nA saved profile was found for this user.")
    choice = input("Do you want to reuse it? (Y/n): ").strip().lower()
    if choice in ("n", "no"):
        # clear profile so the ProfileAgent will run again
        session.profile = None
        log("User chose to overwrite existing profile.", level="DEBUG")
    else:
        log("Reusing existing profile from session.", level="DEBUG")


def save_outputs(session: SessionState) -> None:
    """
    Optionally save a human-readable text file with the final results.
    """
    base_dir = Path(__file__).resolve().parent.parent
    outputs_dir = base_dir / "outputs"
    outputs_dir.mkdir(parents=True, exist_ok=True)

    file_path = outputs_dir / f"{session.user_id}_career_plan.txt"

    lines = []
    lines.append("Career Compass – Lite\n")
    lines.append("=" * 60 + "\n")

    lines.append("Your Profile\n")
    lines.append("-" * 60 + "\n")
    lines.append(f"Education: {session.profile.get('education', '')}\n")
    lines.append(f"Skills: {', '.join(session.profile.get('skills', []))}\n")
    lines.append(f"Projects: {session.profile.get('projects', '')}\n\n")

    if session.learning_path:
        lines.append("Your Skill Gaps & Learning Path\n")
        lines.append("-" * 60 + "\n")
        lines.append(f"Required skills: {', '.join(session.learning_path.get('required_skills', []))}\n")
        lines.append(f"Gap skills: {', '.join(session.learning_path.get('gap_skills', [])) or 'None'}\n\n")

        lines.append("Roadmap:\n")
        for week in session.learning_path.get("roadmap", []):
            lines.append(f"  Week {week['week']}:\n")
            lines.append(f"    Focus skills: {', '.join(week['focus_skills']) or 'N/A'}\n")
            # Remove duplicates while preserving order for resources
            seen = set()
            resources = []
            for r in week["resources"]:
                if r not in seen:
                    seen.add(r)
                    resources.append(r)
            for r in resources:
                lines.append(f"    - {r}\n")
            lines.append("\n")

    if session.resume_outline:
        lines.append("Your Resume Summary & Bullets\n")
        lines.append("-" * 60 + "\n")
        lines.append("Summary:\n")
        lines.append(session.resume_outline.get("summary", "") + "\n\n")
        lines.append("Bullets:\n")
        for bullet in session.resume_outline.get("bullets", []):
            lines.append(f"- {bullet}\n")

    with file_path.open("w", encoding="utf-8") as f:
        f.writelines(lines)

    log(f"Saved human-readable plan to {file_path}")


def main() -> None:
    print("===========================================")
    print("  Career Compass – Lite (Agents for Good)  ")
    print("===========================================\n")

    user_id = prompt_user_id()
    log(f"Loading session for user_id={user_id}")
    session = load_session(user_id)

    # If a profile exists, offer to reuse it
    maybe_reuse_profile(session)

    # Run ProfileAgent if needed
    if not session.profile:
        profile_agent = ProfileAgent()
        profile_agent.run(session)
    else:
        log("Skipping ProfileAgent; profile already present.", level="DEBUG")

    # Job description is always requested fresh (simpler for demo)
    session.job_description = prompt_job_description()

    # Run PathAgent
    path_agent = PathAgent()
    path_agent.run(session)

    # Run ResumeAgent
    resume_agent = ResumeAgent()
    resume_agent.run(session)

    # Persist session
    session.save()
    log("Session saved to disk.")

    # Print clear output to the terminal
    pretty_print_dict("Your Profile", session.profile)
    pretty_print_dict("Your Skill Gaps & Learning Path", session.learning_path)
    pretty_print_dict("Your Resume Summary & Bullets", session.resume_outline)

    # Optionally save outputs to a text file
    save_outputs(session)

    print("Done! Your session has been saved and a plan file was written to the 'outputs/' folder.\n")


if __name__ == "__main__":
    main()
