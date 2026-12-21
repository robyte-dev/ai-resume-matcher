"""Tests for synthetic recruitment data generation."""

import json

from datetime import datetime
from pathlib import Path

from matcher.data_gen import (
    DEFAULT_SEED,
    END_DATE,
    NUM_APPLICATIONS,
    NUM_CANDIDATES,
    NUM_JOBS,
    START_DATE,
    generate_dataset,
    write_dataset,
)

def test_dataset_record_counts() -> None:
    """Verify that every dataset has the required number of records."""

    dataset = generate_dataset(seed=DEFAULT_SEED)

    assert len(dataset["candidates"]) == NUM_CANDIDATES

    assert len(dataset["jobs"]) == NUM_JOBS

    assert len(dataset["applications"]) == NUM_APPLICATIONS

def test_candidate_and_job_ids_are_unique() -> None:
    """Verify that candidate and job identifiers are unique."""

    dataset = generate_dataset(seed=DEFAULT_SEED)

    candidate_ids = [
        candidate["candidate_id"]
        for candidate in dataset["candidates"]
    ]

    job_ids = [
        job["job_id"]
        for job in dataset["jobs"]
    ]

    assert len(candidate_ids) == len(set(candidate_ids))

    assert len(job_ids) == len(set(job_ids))

def test_application_references_are_valid() -> None:
    """Verify that applications reference existing candidates and jobs."""

    dataset = generate_dataset(seed=DEFAULT_SEED)

    candidate_ids = {
        candidate["candidate_id"]
        for candidate in dataset["candidates"]
    }

    job_ids = {
        job["job_id"]
        for job in dataset["jobs"]
    }

    for application in dataset["applications"]:

        assert application["candidate_id"] in candidate_ids

        assert application["job_id"] in job_ids


def test_candidate_job_pairs_are_unique() -> None:
    """Verify that a candidate cannot apply to the same job twice."""

    dataset = generate_dataset(seed=DEFAULT_SEED)

    pairs = [
        (
            application["candidate_id"],
            application["job_id"],
        )
        for application in dataset["applications"]
    ]

    assert len(pairs) == len(set(pairs))

def test_candidate_schema() -> None:
    """Verify the required candidate fields and data types."""

    dataset = generate_dataset(seed=DEFAULT_SEED)

    for candidate in dataset["candidates"]:

        assert isinstance(candidate["candidate_id"], str)

        assert isinstance(candidate["city"], str)

        assert isinstance(candidate["years_exp"], int)

        assert isinstance(candidate["raw_skills"], list)

        assert isinstance(candidate["resume_text"], str)


def test_job_schema() -> None:
    """Verify the required job fields and data types."""

    dataset = generate_dataset(seed=DEFAULT_SEED)

    for job in dataset["jobs"]:

        assert isinstance(job["job_id"], str)

        assert isinstance(job["title"], str)

        assert isinstance(job["required_skills"], list)

        assert isinstance(job["preferred_skills"], list)

        assert isinstance(job["created_at"], str)


def test_application_schema() -> None:
    """Verify the required application fields and data types."""

    dataset = generate_dataset(seed=DEFAULT_SEED)

    for application in dataset["applications"]:

        assert isinstance(application["candidate_id"], str)

        assert isinstance(application["job_id"], str)

        assert isinstance(application["applied_at"], str)

        assert application["shortlisted"] in (0, 1)

def test_timestamps_are_within_six_month_range() -> None:
    """Verify that generated timestamps fall within the configured range."""

    dataset = generate_dataset(seed=DEFAULT_SEED)

    for job in dataset["jobs"]:

        created_at = datetime.fromisoformat(job["created_at"])

        assert START_DATE <= created_at <= END_DATE

    for application in dataset["applications"]:

        applied_at = datetime.fromisoformat(
            application["applied_at"]
        )

        assert START_DATE <= applied_at <= END_DATE

def test_same_seed_produces_identical_datasets() -> None:
    """Verify that identical seeds produce identical datasets."""

    first_run = generate_dataset(seed=42)

    second_run = generate_dataset(seed=42)

    assert first_run == second_run

def test_two_runs_produce_byte_identical_files(
    tmp_path: Path,
) -> None:
    """Verify that repeated runs produce identical JSON file bytes."""

    first_output = tmp_path / "run1"

    second_output = tmp_path / "run2"

    first_dataset = generate_dataset(seed=42)

    second_dataset = generate_dataset(seed=42)

    write_dataset(first_dataset, first_output)

    write_dataset(second_dataset, second_output)

    filenames = [
        "candidates.json",
        "jobs.json",
        "applications.json",
    ]

    for filename in filenames:

        first_bytes = (first_output / filename).read_bytes()

        second_bytes = (second_output / filename).read_bytes()

        assert first_bytes == second_bytes


