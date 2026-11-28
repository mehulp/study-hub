"""Plan templates: curated study tracks a learner can start with one click.

A template is a ready-made learning plan: a name, a short description, an ordered list of resources and the
InterviewPal practice packs that go with them. Starting one creates an ordinary plan the learner owns and can change
freely; nothing links it back to the template afterwards.

Templates live in code, like InterviewPal's packs, so they are reviewed in pull requests and shipped with a release.
Every pack key must be one of `schemas.InterviewPalPackKey` (a test checks this), and every resource URL should be
checked by hand when a template is added or changed.
"""

from dataclasses import dataclass


@dataclass(frozen=True)
class TemplateResource:
    title: str
    url: str
    tags: tuple[str, ...]
    notes: str
    minutes: int  # rough reading time, shown as the plan item's estimated effort


@dataclass(frozen=True)
class PlanTemplate:
    key: str  # stable: never renamed, never reused
    name: str
    description: str
    pack_keys: tuple[str, ...]
    resources: tuple[TemplateResource, ...]


TEMPLATES: dict[str, PlanTemplate] = {
    t.key: t
    for t in [
        PlanTemplate(
            key="system-design-foundations-week-1",
            name="System Design Foundations — Week 1",
            description=(
                "Consistent hashing and the CAP theorem: read the resources in order, practise each topic in "
                "InterviewPal, then finish the week with the mixed review."
            ),
            pack_keys=(
                "system-design-consistent-hashing",
                "system-design-cap-consistency",
                "system-design-week-1",
            ),
            resources=(
                TemplateResource(
                    "Consistent Hashing (Tom White)",
                    "https://tom-e-white.com/2007/11/consistent-hashing.html",
                    ("consistent-hashing", "system-design"),
                    "The classic short explanation, with a diagram of the ring and virtual nodes.",
                    15,
                ),
                TemplateResource(
                    "Dynamo: Amazon's Highly Available Key-value Store",
                    "https://www.allthingsdistributed.com/files/amazon-dynamo-sosp2007.pdf",
                    ("consistent-hashing", "replication", "system-design"),
                    "Sections 4.1 to 4.3: partitioning with consistent hashing, virtual nodes and replication in practice.",
                    40,
                ),
                TemplateResource(
                    "CAP Twelve Years Later: How the \"Rules\" Have Changed",
                    "https://www.infoq.com/articles/cap-twelve-years-later-how-the-rules-have-changed/",
                    ("cap", "consistency", "system-design"),
                    "Brewer on what CAP really says, and why the choice only applies during a partition.",
                    25,
                ),
                TemplateResource(
                    "Please stop calling databases CP or AP",
                    "https://martin.kleppmann.com/2015/05/11/please-stop-calling-databases-cp-or-ap.html",
                    ("cap", "consistency"),
                    "Why the CP/AP labels mislead, and what to say instead in an interview.",
                    20,
                ),
                TemplateResource(
                    "Consistency Models (Jepsen)",
                    "https://jepsen.io/consistency",
                    ("consistency", "system-design"),
                    "A map of consistency models, from linearizable to eventual. Skim it and keep it for reference.",
                    15,
                ),
            ),
        ),
    ]
}
