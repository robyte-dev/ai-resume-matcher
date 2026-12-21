"""Generate deterministic synthetic recruitment datasets."""

import json
import random

from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any

# Dataset configuration
DEFAULT_SEED = 42

NUM_CANDIDATES = 300
NUM_JOBS = 60
NUM_APPLICATIONS = 1200

# Fixed date range for reproducibility
START_DATE = datetime(2025, 1, 1, tzinfo=timezone.utc)
END_DATE = datetime(2025, 6, 30, 23, 59, 59, tzinfo=timezone.utc)

CITIES = [
    "Addis Ababa",
    "Hawassa",
    "Bahir Dar",
    "Adama",
    "Mekelle",
    "Dire Dawa",
    "Jimma",
    "Gondar",
]

FIRST_NAMES = [
    "Abebe",
    "Hana",
    "Dawit",
    "Sara",
    "Yonas",
    "Meron",
    "Samuel",
    "Rahel",
    "Daniel",
    "Liya",
]

LAST_NAMES = [
    "Bekele",
    "Tesfaye",
    "Kebede",
    "Mekonnen",
    "Tadesse",
    "Alemu",
    "Getachew",
    "Haile",
]

SKILL_VARIATIONS = {
    "Python": ["Python", "python", "PYTHON"],
    "JavaScript": ["JavaScript", "javascript", "JS"],
    "Node.js": ["Node.js", "NodeJS"],
    "React": ["React", "react", "ReactJS"],
    "SQL": ["SQL", "sql"],
    "Java": ["Java", "JAVA"],
    "Docker": ["Docker", "docker"],
    "AWS": ["AWS", "Amazon Web Services"],
    "FastAPI": ["FastAPI", "fastapi"],
    "Git": ["Git", "GIT"],
    "HTML": ["HTML", "html"],
    "CSS": ["CSS", "css"],
}

SKILLS = list(SKILL_VARIATIONS.keys())

JOB_TITLES = [
    "Python Developer",
    "Frontend Developer",
    "Backend Developer",
    "Full Stack Developer",
    "Machine Learning Engineer",
    "Data Analyst",
    "Software Engineer",
    "AI Engineer",
    "DevOps Engineer",
    "Java Developer",
]

def random_timestamp(rng: random.Random) -> str:
    """Generate a random ISO 8601 timestamp within the configured date range."""

    total_seconds = int((END_DATE - START_DATE).total_seconds())

    offset = rng.randint(0, total_seconds)

    timestamp = START_DATE + timedelta(seconds=offset)

    return timestamp.isoformat()

def generate_candidates(
    rng: random.Random,
) -> list[dict[str, Any]]:
    """Generate synthetic candidate profiles."""

    candidates = []

    for number in range(1, NUM_CANDIDATES + 1):

        candidate_id = f"C{number:04d}"

        first_name = rng.choice(FIRST_NAMES)
        last_name = rng.choice(LAST_NAMES)

        city = rng.choice(CITIES)

        years_exp = rng.randint(0, 12)

        skill_count = rng.randint(2, 5)

        selected_skills = rng.sample(SKILLS, skill_count)

        raw_skills = [
            rng.choice(SKILL_VARIATIONS[skill])
            for skill in selected_skills
        ]

        resume_text = (
            f"{first_name} {last_name} is a software professional "
            f"based in {city} with {years_exp} years of experience. "
            f"Skills include {', '.join(raw_skills)}."
        )

        candidate = {
            "candidate_id": candidate_id,
            "city": city,
            "years_exp": years_exp,
            "raw_skills": raw_skills,
            "resume_text": resume_text,
        }

        candidates.append(candidate)

    return candidates

def generate_jobs(
    rng: random.Random,
) -> list[dict[str, Any]]:
    """Generate synthetic job postings."""

    jobs = []

    for number in range(1, NUM_JOBS + 1):

        job_id = f"J{number:04d}"

        title = rng.choice(JOB_TITLES)

        required_count = rng.randint(2, 4)

        required_skills = rng.sample(SKILLS, required_count)

        remaining_skills = [
            skill
            for skill in SKILLS
            if skill not in required_skills
        ]

        preferred_count = rng.randint(1, 3)

        preferred_skills = rng.sample(
            remaining_skills,
            preferred_count,
        )

        job = {
            "job_id": job_id,
            "title": title,
            "required_skills": required_skills,
            "preferred_skills": preferred_skills,
            "created_at": random_timestamp(rng),
        }

        jobs.append(job)

    return jobs

def generate_applications(
    rng: random.Random,
    candidates: list[dict[str, Any]],
    jobs: list[dict[str, Any]],
) -> list[dict[str, Any]]:
    """Generate unique candidate-job application outcomes."""

    candidate_job_pairs = [
        (candidate["candidate_id"], job["job_id"])
        for candidate in candidates
        for job in jobs
    ]

    selected_pairs = rng.sample(
        candidate_job_pairs,
        NUM_APPLICATIONS,
    )

    applications = []

    for candidate_id, job_id in selected_pairs:

        application = {
            "candidate_id": candidate_id,
            "job_id": job_id,
            "applied_at": random_timestamp(rng),
            "shortlisted": rng.choice([0, 1]),
        }

        applications.append(application)

    return applications

def generate_dataset(
    seed: int = DEFAULT_SEED,
) -> dict[str, list[dict[str, Any]]]:
    """Generate all recruitment datasets using a fixed random seed."""

    rng = random.Random(seed)

    candidates = generate_candidates(rng)

    jobs = generate_jobs(rng)

    applications = generate_applications(
        rng,
        candidates,
        jobs,
    )

    return {
        "candidates": candidates,
        "jobs": jobs,
        "applications": applications,
    }


def write_dataset(
    dataset: dict[str, list[dict[str, Any]]],
    output_dir: Path,
) -> None:
    """Write each dataset to a separate JSON file."""

    output_dir.mkdir(parents=True, exist_ok=True)

    for name, records in dataset.items():

        output_path = output_dir / f"{name}.json"

        with output_path.open("w", encoding="utf-8") as file:
            json.dump(
                records,
                file,
                indent=2,
                sort_keys=True,
                ensure_ascii=False,
            )

            file.write("\n")

def main() -> None:
    """Generate and save the default synthetic datasets."""

    dataset = generate_dataset(seed=DEFAULT_SEED)

    output_dir = Path("data/synthetic")

    write_dataset(dataset, output_dir)

    print("Synthetic datasets generated successfully.")

    for name, records in dataset.items():
        print(f"{name}: {len(records)} records")


if __name__ == "__main__":
    main()
