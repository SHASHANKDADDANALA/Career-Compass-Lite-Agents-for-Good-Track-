from typing import List


def get_resources(skill: str) -> List[str]:
    """
    Custom tool that returns example learning resources for a given skill.

    In a real system, this might call external APIs or search engines.
    Here, we keep it simple and deterministic with static strings.
    """
    normalized = skill.lower().strip()

    # A tiny, hard-coded catalogue to make the tool feel more concrete.
    # Everything still returns 1–2 beginner-friendly resource descriptions.
    catalog = {
        "python": [
            "Official Python Tutorial – docs.python.org",
            "Free YouTube playlist: 'Python for Absolute Beginners'",
        ],
        "data analysis": [
            "Kaggle Learn Micro-Course: Intro to Data Analysis",
            "Beginner article: 'What is Data Analysis?'",
        ],
        "machine learning": [
            "Free YouTube playlist: 'Machine Learning Crash Course'",
            "Google Developers: 'Machine Learning Crash Course' site",
        ],
        "sql": [
            "Mode Analytics SQL Tutorial – interactive lessons",
            "Free YouTube series: 'SQL for Data Beginners'",
        ],
        "javascript": [
            "MDN Web Docs – JavaScript Guide",
            "Free Code Camp JavaScript algorithms course",
        ],
        "communication": [
            "Short article: '5 Ways to Improve Communication Skills'",
            "TED video on effective communication",
        ],
    }

    if normalized in catalog:
        return catalog[normalized]

    # Default generic resources if we don't have a specific entry.
    return [
        f"Free YouTube playlist for {skill} basics",
        f"Beginner-friendly article introducing {skill}",
    ]
