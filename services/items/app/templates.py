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
        PlanTemplate(
            key="system-design-foundations-week-2",
            name="System Design Foundations — Week 2",
            description=(
                "Caching, message queues and rate limiting: the building blocks that keep a busy system fast and "
                "standing. Read each topic, then practise it in InterviewPal."
            ),
            pack_keys=(
                "system-design-caching",
                "system-design-message-queues",
                "system-design-rate-limiting",
            ),
            resources=(
                TemplateResource(
                    "Caching Best Practices (AWS)",
                    "https://aws.amazon.com/caching/best-practices/",
                    ("caching", "system-design"),
                    "Cache-aside, write-through, TTLs and eviction in one short page.",
                    15,
                ),
                TemplateResource(
                    "Scaling Memcache at Facebook",
                    "https://www.usenix.org/system/files/conference/nsdi13/nsdi13-final170_update.pdf",
                    ("caching", "consistency", "system-design"),
                    "Read the parts on leases (against stale sets and thundering herds) and on invalidation across many servers.",
                    40,
                ),
                TemplateResource(
                    "Apache Kafka: design and delivery semantics",
                    "https://kafka.apache.org/documentation/#design",
                    ("message-queues", "system-design"),
                    "Read the design section, especially message delivery semantics and the consumer position.",
                    30,
                ),
                TemplateResource(
                    "Amazon SQS dead-letter queues",
                    "https://docs.aws.amazon.com/AWSSimpleQueueService/latest/SQSDeveloperGuide/sqs-dead-letter-queues.html",
                    ("message-queues", "reliability"),
                    "How poison messages are set aside after a number of retries, and how to redrive them.",
                    10,
                ),
                TemplateResource(
                    "Scaling your API with rate limiters (Stripe)",
                    "https://stripe.com/blog/rate-limiters",
                    ("rate-limiting", "system-design"),
                    "The rate limiters and load shedders Stripe runs in production, and why each one exists.",
                    15,
                ),
                TemplateResource(
                    "Counting things, a lot of different things (Cloudflare)",
                    "https://blog.cloudflare.com/counting-things-a-lot-of-different-things/",
                    ("rate-limiting", "system-design"),
                    "The sliding window counter, explained with the numbers.",
                    15,
                ),
                TemplateResource(
                    "Timeouts, retries and backoff with jitter (AWS Builders' Library)",
                    "https://aws.amazon.com/builders-library/timeouts-retries-and-backoff-with-jitter/",
                    ("reliability", "rate-limiting"),
                    "How well-behaved clients retry without making an overload worse.",
                    20,
                ),
            ),
        ),
        PlanTemplate(
            key="behavioural-and-leadership",
            name="Behavioural and Leadership Interviews",
            description=(
                "Prepare your stories and your leadership answers: the STAR structure first, then the questions an "
                "engineering lead or manager meets about direction, change and scaling teams."
            ),
            pack_keys=("behavioural-star", "engineering-leadership"),
            resources=(
                TemplateResource(
                    "Amazon: preparing for the in-person interview",
                    "https://www.amazon.jobs/en/landing_pages/in-person-interview",
                    ("behavioural", "interviews"),
                    "How behavioural questions are asked and what the STAR method expects.",
                    10,
                ),
                TemplateResource(
                    "Sizing engineering teams (Will Larson)",
                    "https://lethain.com/sizing-engineering-teams/",
                    ("leadership", "teams"),
                    "Rules of thumb for team size and when to split a team.",
                    10,
                ),
                TemplateResource(
                    "Team Topologies: key concepts",
                    "https://teamtopologies.com/key-concepts",
                    ("leadership", "teams"),
                    "Four team types and three interaction modes, for designing team boundaries.",
                    15,
                ),
                TemplateResource(
                    "Architecture decision records",
                    "https://adr.github.io/",
                    ("leadership", "technical-direction"),
                    "A lightweight way to record big technical decisions and why they were made.",
                    10,
                ),
            ),
        ),
    ]
}
