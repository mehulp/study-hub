import uuid
from datetime import date, datetime
from typing import Literal

from pydantic import BaseModel, Field, field_validator, model_validator

# "twitter" retired (Decision #63) — no item has ever actually been created
# with it, since tweet-fetching was never built. "manual" added for
# web-UI-entered resources (Decision #60).
Source = Literal["manual", "chrome", "firefox"]


class ItemIngestRequest(BaseModel):
    source: Source
    external_id: str
    title: str
    url: str
    folder_path: str | None = None
    preview_text: str | None = None
    preview_media_url: str | None = None
    favicon_url: str | None = None
    notes: str | None = None
    tags: list[str] = []
    saved_at: datetime
    # Required only for service-authenticated ingest (Decision #41) — a
    # service token carries no user identity to derive this from, unlike a
    # user token, which ignores this field and always uses its own sub.
    owner_user_id: uuid.UUID | None = None


class ItemUpdateRequest(BaseModel):
    """PATCH payload. Standard partial-update semantics: a field omitted
    from the request body is left unchanged; a field explicitly present
    (even as null/empty) is applied as given. The endpoint distinguishes
    the two via `model_fields_set`, not by treating None as "no change" —
    that's what lets `{"notes": null}` genuinely clear notes rather than
    being indistinguishable from not mentioning notes at all."""

    title: str | None = None
    url: str | None = None
    notes: str | None = None
    preview_media_url: str | None = None
    tags: list[str] | None = None


class ItemResponse(BaseModel):
    id: uuid.UUID
    owner_user_id: uuid.UUID
    source: Source
    external_id: str
    title: str
    url: str
    folder_path: str | None
    preview_text: str | None
    preview_media_url: str | None
    favicon_url: str | None
    notes: str | None
    tags: list[str]
    saved_at: datetime
    created_at: datetime

    model_config = {"from_attributes": True}

    @field_validator("tags", mode="before")
    @classmethod
    def _tags_as_strings(cls, value: list) -> list[str]:
        # `Item.tags` (from_attributes) is a list of ItemTag ORM objects;
        # application code building a response directly may already pass
        # plain strings. Handle both without needing two schema shapes.
        return [v.tag if hasattr(v, "tag") else v for v in value]


# Learning Plans (roadmap Phase 1, Decision #85).
PlanItemStatus = Literal["not_started", "in_progress", "completed", "skipped"]
Priority = Literal["low", "medium", "high"]


# The InterviewPal practice packs a plan may be paired with. Explicit on purpose: anything else is rejected on write (422).
# The keys are InterviewPal's stable pack keys (src/packs.js there); see docs/interviewpal-integration.md.
# To support another pack, add its key here and its label to web/src/lib/interviewpalPacks.ts.
InterviewPalPackKey = Literal[
    "system-design-week-1",
    "system-design-consistent-hashing",
    "system-design-cap-consistency",
    "system-design-caching",
    "system-design-message-queues",
    "system-design-rate-limiting",
    "behavioural-star",
    "engineering-leadership",
]


def _no_duplicate_packs(keys: list[str]) -> list[str]:
    if len(set(keys)) != len(keys):
        raise ValueError("a pack can only be listed once")
    return keys


class PlanCreateRequest(BaseModel):
    name: str
    description: str | None = None
    # The packs this plan is paired with, in order (a week can have several daily sessions).
    interviewpal_pack_keys: list[InterviewPalPackKey] = []
    # Deprecated single-key form (the first pairing release): treated as a list of one. Ignored if the list is given.
    interviewpal_pack_key: InterviewPalPackKey | None = None

    @field_validator("interviewpal_pack_keys")
    @classmethod
    def _unique_keys(cls, value: list[str]) -> list[str]:
        return _no_duplicate_packs(value)

    def pack_keys(self) -> list[str]:
        if "interviewpal_pack_keys" in self.model_fields_set:
            return list(self.interviewpal_pack_keys)
        return [self.interviewpal_pack_key] if self.interviewpal_pack_key else []

    @field_validator("name")
    @classmethod
    def _name_not_blank(cls, value: str) -> str:
        trimmed = value.strip()
        if not trimmed:
            raise ValueError("name cannot be blank")
        return trimmed


class PlanUpdateRequest(BaseModel):
    """PATCH payload — same model_fields_set partial-update semantics as
    ItemUpdateRequest (Decision #64)."""

    name: str | None = None
    description: str | None = None
    # Omitted = keep the saved pairing. An explicit empty list (or null) = remove it. A list of supported keys = set it.
    interviewpal_pack_keys: list[InterviewPalPackKey] | None = None
    # Deprecated single-key form: null clears, a key sets a list of one. Ignored if the list is given.
    interviewpal_pack_key: InterviewPalPackKey | None = None

    @field_validator("interviewpal_pack_keys")
    @classmethod
    def _unique_keys(cls, value: list[str] | None) -> list[str] | None:
        return _no_duplicate_packs(value) if value is not None else value


class PlanItemAddRequest(BaseModel):
    item_id: uuid.UUID
    status: PlanItemStatus = "not_started"
    order_index: int | None = None
    priority: Priority | None = None
    target_date: date | None = None
    estimated_effort_minutes: int | None = None


class PlanItemUpdateRequest(BaseModel):
    """PATCH payload for one plan item's own status/order/priority/etc.
    Same model_fields_set partial-update semantics as ItemUpdateRequest."""

    status: PlanItemStatus | None = None
    order_index: int | None = None
    priority: Priority | None = None
    target_date: date | None = None
    estimated_effort_minutes: int | None = None


class PlanItemResponse(BaseModel):
    # title/url/tags are composed live from the item this row references
    # (a real FK, Decision #85) — not a write-time snapshot the way
    # Board's denormalized fields are (Decision #37). Board snapshots
    # because it's a different service and a live cross-service call on
    # every read was the thing being avoided; here, plan_items and items
    # share a schema, so reading the current row is just a join, not a
    # network call — there's nothing to avoid.
    plan_id: uuid.UUID
    item_id: uuid.UUID
    title: str
    url: str
    tags: list[str]
    status: PlanItemStatus
    order_index: int | None
    priority: Priority | None
    target_date: date | None
    estimated_effort_minutes: int | None
    added_at: datetime


class CopiedResource(BaseModel):
    title: str = Field(min_length=1, max_length=500)
    url: str = Field(min_length=1, max_length=2000)
    tags: list[str] = Field(default=[], max_length=30)
    notes: str | None = Field(default=None, max_length=5000)


class PlanCopyRequest(BaseModel):
    """A shared plan, copied into the caller's own plans (from a shared-plan board's snapshot)."""

    name: str = Field(max_length=200)
    description: str | None = Field(default=None, max_length=2000)
    # Plain strings: keys this release doesn't support are dropped by the endpoint, not rejected.
    interviewpal_pack_keys: list[str] = Field(default=[], max_length=20)
    resources: list[CopiedResource] = Field(default=[], max_length=100)

    @field_validator("name")
    @classmethod
    def _name_not_blank(cls, value: str) -> str:
        trimmed = value.strip()
        if not trimmed:
            raise ValueError("name cannot be blank")
        return trimmed


class PracticeRecordRequest(BaseModel):
    """A finished InterviewPal session, sent back when the learner returns to the plan. Counts only."""

    pack_key: InterviewPalPackKey
    # InterviewPal's session ID: letters, digits and dashes, so a repeated return is recognised and ignored.
    session_ref: str = Field(min_length=8, max_length=64, pattern=r"^[A-Za-z0-9-]+$")
    questions: int = Field(ge=1, le=100)
    answered: int = Field(ge=0, le=100)
    got: int = Field(default=0, ge=0, le=100)
    partly: int = Field(default=0, ge=0, le=100)
    missed: int = Field(default=0, ge=0, le=100)

    @model_validator(mode="after")
    def _counts_add_up(self) -> "PracticeRecordRequest":
        if self.answered > self.questions:
            raise ValueError("answered cannot be more than questions")
        if self.got + self.partly + self.missed > self.answered:
            raise ValueError("self-marks cannot be more than the answered questions")
        return self


class PracticeSummary(BaseModel):
    """How a plan's pack has been practised: how often, when last, and the last session's counts."""

    pack_key: str
    sessions: int
    last_practised_at: datetime
    last_questions: int
    last_answered: int
    last_got: int
    last_partly: int
    last_missed: int


class TemplateResourceResponse(BaseModel):
    title: str
    url: str
    tags: list[str]
    notes: str
    minutes: int


class PlanTemplateResponse(BaseModel):
    key: str
    name: str
    description: str
    interviewpal_pack_keys: list[str]
    resources: list[TemplateResourceResponse]


class PlanResponse(BaseModel):
    id: uuid.UUID
    owner_user_id: uuid.UUID
    name: str
    description: str | None
    # Whatever is saved (plain strings, so a key the client no longer knows can still be shown or cleared).
    interviewpal_pack_keys: list[str] = []
    # Deprecated: the first of the list, for the first pairing release's frontend. Removed once that is gone.
    interviewpal_pack_key: str | None = None
    created_at: datetime
    items: list[PlanItemResponse]
    # One entry per pack that has been practised from this plan, in the plan's pack order.
    practice: list[PracticeSummary] = []
