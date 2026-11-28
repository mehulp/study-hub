from datetime import datetime, timezone
from typing import get_args

import pytest

from app.schemas import InterviewPalPackKey
from app.templates import TEMPLATES


def ingest_payload(source="manual", external_id="plan-item-1", **overrides):
    payload = {
        "source": source,
        "external_id": external_id,
        "title": "Example Resource",
        "url": "https://example.com",
        "saved_at": datetime.now(timezone.utc).isoformat(),
    }
    payload.update(overrides)
    return payload


def create_item(client, headers, **overrides):
    return client.post("/", json=ingest_payload(**overrides), headers=headers).json()


def create_plan(client, headers, name="4-Week Prep", **overrides):
    body = {"name": name, **overrides}
    return client.post("/plans", json=body, headers=headers)


# ---------- Plan CRUD ----------


def test_create_plan_success(client, auth_headers):
    response = create_plan(client, auth_headers, description="System design fundamentals")
    assert response.status_code == 201
    body = response.json()
    assert body["name"] == "4-Week Prep"
    assert body["description"] == "System design fundamentals"
    assert body["items"] == []


def test_create_plan_without_token_rejected(client):
    response = client.post("/plans", json={"name": "x"})
    assert response.status_code == 401


def test_create_plan_blank_name_rejected(client, auth_headers):
    response = create_plan(client, auth_headers, name="   ")
    assert response.status_code == 422


def test_list_plans_returns_only_own_plans(client, auth_headers, other_headers):
    create_plan(client, auth_headers, name="Mine")
    create_plan(client, other_headers, name="Not mine")

    response = client.get("/plans", headers=auth_headers)
    assert response.status_code == 200
    names = [p["name"] for p in response.json()]
    assert "Mine" in names
    assert "Not mine" not in names


def test_get_plan_not_owned_returns_404(client, auth_headers, other_headers):
    plan = create_plan(client, other_headers).json()
    response = client.get(f"/plans/{plan['id']}", headers=auth_headers)
    assert response.status_code == 404


def test_get_nonexistent_plan_returns_404(client, auth_headers):
    response = client.get("/plans/00000000-0000-0000-0000-000000000000", headers=auth_headers)
    assert response.status_code == 404


def test_update_plan_renames(client, auth_headers):
    plan = create_plan(client, auth_headers).json()
    response = client.patch(f"/plans/{plan['id']}", json={"name": "Renamed"}, headers=auth_headers)
    assert response.status_code == 200
    assert response.json()["name"] == "Renamed"


def test_update_plan_blank_name_rejected(client, auth_headers):
    plan = create_plan(client, auth_headers).json()
    response = client.patch(f"/plans/{plan['id']}", json={"name": "  "}, headers=auth_headers)
    assert response.status_code == 400


def test_delete_plan_success(client, auth_headers):
    plan = create_plan(client, auth_headers).json()
    response = client.delete(f"/plans/{plan['id']}", headers=auth_headers)
    assert response.status_code == 204
    assert client.get(f"/plans/{plan['id']}", headers=auth_headers).status_code == 404


def test_delete_plan_does_not_delete_underlying_item(client, auth_headers):
    item = create_item(client, auth_headers)
    plan = create_plan(client, auth_headers).json()
    client.post(f"/plans/{plan['id']}/items", json={"item_id": item["id"]}, headers=auth_headers)

    client.delete(f"/plans/{plan['id']}", headers=auth_headers)

    assert client.get(f"/{item['id']}", headers=auth_headers).status_code == 200


# ---------- Plan items ----------


def test_add_plan_item_success(client, auth_headers):
    item = create_item(client, auth_headers, title="Consistent Hashing", tags=["caching", "distributed-systems"])
    plan = create_plan(client, auth_headers).json()

    response = client.post(f"/plans/{plan['id']}/items", json={"item_id": item["id"]}, headers=auth_headers)
    assert response.status_code == 201
    body = response.json()
    assert body["item_id"] == item["id"]
    assert body["title"] == "Consistent Hashing"
    assert sorted(body["tags"]) == ["caching", "distributed-systems"]
    assert body["status"] == "not_started"


def test_add_plan_item_with_full_metadata(client, auth_headers):
    item = create_item(client, auth_headers)
    plan = create_plan(client, auth_headers).json()

    response = client.post(
        f"/plans/{plan['id']}/items",
        json={
            "item_id": item["id"],
            "status": "in_progress",
            "order_index": 1,
            "priority": "high",
            "target_date": "2026-10-01",
            "estimated_effort_minutes": 45,
        },
        headers=auth_headers,
    )
    assert response.status_code == 201
    body = response.json()
    assert body["status"] == "in_progress"
    assert body["order_index"] == 1
    assert body["priority"] == "high"
    assert body["target_date"] == "2026-10-01"
    assert body["estimated_effort_minutes"] == 45


def test_add_plan_item_duplicate_returns_409(client, auth_headers):
    item = create_item(client, auth_headers)
    plan = create_plan(client, auth_headers).json()
    client.post(f"/plans/{plan['id']}/items", json={"item_id": item["id"]}, headers=auth_headers)

    response = client.post(f"/plans/{plan['id']}/items", json={"item_id": item["id"]}, headers=auth_headers)
    assert response.status_code == 409


def test_add_plan_item_belonging_to_another_user_returns_404(client, auth_headers, other_headers):
    foreign_item = create_item(client, other_headers)
    plan = create_plan(client, auth_headers).json()

    response = client.post(
        f"/plans/{plan['id']}/items", json={"item_id": foreign_item["id"]}, headers=auth_headers
    )
    assert response.status_code == 404


def test_add_item_to_plan_not_owned_returns_404(client, auth_headers, other_headers):
    item = create_item(client, auth_headers)
    foreign_plan = create_plan(client, other_headers).json()

    response = client.post(
        f"/plans/{foreign_plan['id']}/items", json={"item_id": item["id"]}, headers=auth_headers
    )
    assert response.status_code == 404


def test_get_plan_includes_its_items(client, auth_headers):
    item = create_item(client, auth_headers)
    plan = create_plan(client, auth_headers).json()
    client.post(f"/plans/{plan['id']}/items", json={"item_id": item["id"]}, headers=auth_headers)

    response = client.get(f"/plans/{plan['id']}", headers=auth_headers)
    assert response.status_code == 200
    assert len(response.json()["items"]) == 1
    assert response.json()["items"][0]["item_id"] == item["id"]


def test_update_plan_item_status(client, auth_headers):
    item = create_item(client, auth_headers)
    plan = create_plan(client, auth_headers).json()
    client.post(f"/plans/{plan['id']}/items", json={"item_id": item["id"]}, headers=auth_headers)

    response = client.patch(
        f"/plans/{plan['id']}/items/{item['id']}", json={"status": "completed"}, headers=auth_headers
    )
    assert response.status_code == 200
    assert response.json()["status"] == "completed"


def test_update_plan_item_null_status_rejected(client, auth_headers):
    item = create_item(client, auth_headers)
    plan = create_plan(client, auth_headers).json()
    client.post(f"/plans/{plan['id']}/items", json={"item_id": item["id"]}, headers=auth_headers)

    response = client.patch(
        f"/plans/{plan['id']}/items/{item['id']}", json={"status": None}, headers=auth_headers
    )
    assert response.status_code == 400


def test_update_plan_item_clears_priority_with_explicit_null(client, auth_headers):
    item = create_item(client, auth_headers)
    plan = create_plan(client, auth_headers).json()
    client.post(
        f"/plans/{plan['id']}/items",
        json={"item_id": item["id"], "priority": "high"},
        headers=auth_headers,
    )

    response = client.patch(
        f"/plans/{plan['id']}/items/{item['id']}", json={"priority": None}, headers=auth_headers
    )
    assert response.status_code == 200
    assert response.json()["priority"] is None


def test_update_nonexistent_plan_item_returns_404(client, auth_headers):
    plan = create_plan(client, auth_headers).json()
    response = client.patch(
        f"/plans/{plan['id']}/items/00000000-0000-0000-0000-000000000000",
        json={"status": "completed"},
        headers=auth_headers,
    )
    assert response.status_code == 404


def test_remove_plan_item_success(client, auth_headers):
    item = create_item(client, auth_headers)
    plan = create_plan(client, auth_headers).json()
    client.post(f"/plans/{plan['id']}/items", json={"item_id": item["id"]}, headers=auth_headers)

    response = client.delete(f"/plans/{plan['id']}/items/{item['id']}", headers=auth_headers)
    assert response.status_code == 204
    assert client.get(f"/plans/{plan['id']}", headers=auth_headers).json()["items"] == []


def test_remove_nonexistent_plan_item_returns_404(client, auth_headers):
    plan = create_plan(client, auth_headers).json()
    response = client.delete(
        f"/plans/{plan['id']}/items/00000000-0000-0000-0000-000000000000", headers=auth_headers
    )
    assert response.status_code == 404


# ---------- InterviewPal practice pack pairing (migration 0004) ----------

PACK = "system-design-week-1"


def test_plan_without_a_pairing_has_none(client, auth_headers):
    plan = create_plan(client, auth_headers).json()
    assert plan["interviewpal_pack_key"] is None
    assert client.get(f"/plans/{plan['id']}", headers=auth_headers).json()["interviewpal_pack_key"] is None
    assert client.get("/plans", headers=auth_headers).json()[0]["interviewpal_pack_key"] is None


def test_create_plan_with_a_supported_pack_key(client, auth_headers):
    response = create_plan(client, auth_headers, interviewpal_pack_key=PACK)
    assert response.status_code == 201
    assert response.json()["interviewpal_pack_key"] == PACK
    # survives a reload (a fresh GET)
    assert client.get(f"/plans/{response.json()['id']}", headers=auth_headers).json()["interviewpal_pack_key"] == PACK


@pytest.mark.parametrize("bad", ["not-a-pack", "", "System Design — Week 1", "SYSTEM-DESIGN-WEEK-1", "system-design-week-1 ", 7, ["system-design-week-1"]])
def test_create_plan_rejects_unsupported_pack_keys(client, auth_headers, bad):
    response = create_plan(client, auth_headers, interviewpal_pack_key=bad)
    assert response.status_code == 422
    assert client.get("/plans", headers=auth_headers).json() == []  # nothing was created


def test_update_can_set_a_supported_pack_key(client, auth_headers):
    plan = create_plan(client, auth_headers).json()
    response = client.patch(f"/plans/{plan['id']}", json={"interviewpal_pack_key": PACK}, headers=auth_headers)
    assert response.status_code == 200
    assert response.json()["interviewpal_pack_key"] == PACK
    assert response.json()["name"] == "4-Week Prep"  # nothing else changed


def test_update_that_omits_the_field_keeps_the_pairing(client, auth_headers):
    plan = create_plan(client, auth_headers, interviewpal_pack_key=PACK).json()
    for body in ({"name": "Renamed"}, {"description": "New text"}, {}):
        response = client.patch(f"/plans/{plan['id']}", json=body, headers=auth_headers)
        assert response.status_code == 200
        assert response.json()["interviewpal_pack_key"] == PACK, body


def test_explicit_null_clears_the_pairing(client, auth_headers):
    plan = create_plan(client, auth_headers, interviewpal_pack_key=PACK).json()
    response = client.patch(f"/plans/{plan['id']}", json={"interviewpal_pack_key": None}, headers=auth_headers)
    assert response.status_code == 200
    assert response.json()["interviewpal_pack_key"] is None
    assert client.get(f"/plans/{plan['id']}", headers=auth_headers).json()["interviewpal_pack_key"] is None
    # clearing, then renaming, leaves it cleared
    again = client.patch(f"/plans/{plan['id']}", json={"name": "Still unpaired"}, headers=auth_headers)
    assert again.json()["interviewpal_pack_key"] is None


def test_update_rejects_an_unsupported_key_and_changes_nothing(client, auth_headers):
    plan = create_plan(client, auth_headers, interviewpal_pack_key=PACK).json()
    response = client.patch(f"/plans/{plan['id']}", json={"name": "X", "interviewpal_pack_key": "nope"}, headers=auth_headers)
    assert response.status_code == 422
    saved = client.get(f"/plans/{plan['id']}", headers=auth_headers).json()
    assert saved["interviewpal_pack_key"] == PACK and saved["name"] == "4-Week Prep"


def test_the_same_pack_can_be_paired_with_several_plans(client, auth_headers):
    first = create_plan(client, auth_headers, name="Week 1").json()
    second = create_plan(client, auth_headers, name="Week 1 (copy)").json()
    for plan in (first, second):
        response = client.patch(f"/plans/{plan['id']}", json={"interviewpal_pack_key": PACK}, headers=auth_headers)
        assert response.json()["interviewpal_pack_key"] == PACK
    keys = {p["id"]: p["interviewpal_pack_key"] for p in client.get("/plans", headers=auth_headers).json()}
    assert keys == {first["id"]: PACK, second["id"]: PACK}


def test_another_user_cannot_read_or_change_a_pairing(client, auth_headers, other_headers):
    plan = create_plan(client, auth_headers, interviewpal_pack_key=PACK).json()
    assert client.get(f"/plans/{plan['id']}", headers=other_headers).status_code == 404
    assert client.patch(f"/plans/{plan['id']}", json={"interviewpal_pack_key": None}, headers=other_headers).status_code == 404
    assert client.patch(f"/plans/{plan['id']}", json={"interviewpal_pack_key": PACK}, headers=other_headers).status_code == 404
    assert client.get(f"/plans/{plan['id']}", headers=auth_headers).json()["interviewpal_pack_key"] == PACK
    assert client.get("/plans", headers=other_headers).json() == []


def test_pairing_requires_a_token(client):
    assert client.post("/plans", json={"name": "x", "interviewpal_pack_key": PACK}).status_code == 401


# ---------- Several packs per plan (migration 0005): the list form ----------

HASHING = "system-design-consistent-hashing"
CAP = "system-design-cap-consistency"


def test_a_plan_with_no_pairing_has_an_empty_list(client, auth_headers):
    plan = create_plan(client, auth_headers).json()
    assert plan["interviewpal_pack_keys"] == []
    assert plan["interviewpal_pack_key"] is None


def test_create_with_several_packs_keeps_their_order(client, auth_headers):
    response = create_plan(client, auth_headers, interviewpal_pack_keys=[CAP, HASHING, PACK])
    assert response.status_code == 201
    body = response.json()
    assert body["interviewpal_pack_keys"] == [CAP, HASHING, PACK]
    assert body["interviewpal_pack_key"] == CAP  # the deprecated alias is the first
    assert client.get(f"/plans/{body['id']}", headers=auth_headers).json()["interviewpal_pack_keys"] == [CAP, HASHING, PACK]


@pytest.mark.parametrize("bad", [["nope"], [HASHING, "nope"], [HASHING, HASHING], [""], "system-design-week-1", [7], [[HASHING]]])
def test_unsupported_or_repeated_pack_lists_are_rejected(client, auth_headers, bad):
    assert create_plan(client, auth_headers, interviewpal_pack_keys=bad).status_code == 422
    assert client.get("/plans", headers=auth_headers).json() == []


def test_update_with_a_list_sets_it_and_omitting_keeps_it(client, auth_headers):
    plan = create_plan(client, auth_headers).json()
    response = client.patch(f"/plans/{plan['id']}", json={"interviewpal_pack_keys": [HASHING, CAP]}, headers=auth_headers)
    assert response.json()["interviewpal_pack_keys"] == [HASHING, CAP]
    for body in ({"name": "Renamed"}, {"description": "x"}, {}):
        kept = client.patch(f"/plans/{plan['id']}", json=body, headers=auth_headers)
        assert kept.json()["interviewpal_pack_keys"] == [HASHING, CAP], body


def test_an_explicit_empty_list_or_null_clears_the_pairing(client, auth_headers):
    plan = create_plan(client, auth_headers, interviewpal_pack_keys=[HASHING, CAP]).json()
    cleared = client.patch(f"/plans/{plan['id']}", json={"interviewpal_pack_keys": []}, headers=auth_headers).json()
    assert cleared["interviewpal_pack_keys"] == [] and cleared["interviewpal_pack_key"] is None
    again = client.patch(f"/plans/{plan['id']}", json={"interviewpal_pack_keys": [CAP]}, headers=auth_headers).json()
    assert again["interviewpal_pack_keys"] == [CAP]
    nulled = client.patch(f"/plans/{plan['id']}", json={"interviewpal_pack_keys": None}, headers=auth_headers).json()
    assert nulled["interviewpal_pack_keys"] == []


def test_a_bad_list_on_update_is_rejected_and_changes_nothing(client, auth_headers):
    plan = create_plan(client, auth_headers, interviewpal_pack_keys=[HASHING]).json()
    for bad in (["nope"], [HASHING, HASHING]):
        response = client.patch(f"/plans/{plan['id']}", json={"name": "X", "interviewpal_pack_keys": bad}, headers=auth_headers)
        assert response.status_code == 422
    saved = client.get(f"/plans/{plan['id']}", headers=auth_headers).json()
    assert saved["interviewpal_pack_keys"] == [HASHING] and saved["name"] == "4-Week Prep"


def test_the_old_single_key_form_still_works_as_a_list_of_one(client, auth_headers):
    plan = create_plan(client, auth_headers, interviewpal_pack_key=HASHING).json()
    assert plan["interviewpal_pack_keys"] == [HASHING]
    set_one = client.patch(f"/plans/{plan['id']}", json={"interviewpal_pack_key": CAP}, headers=auth_headers).json()
    assert set_one["interviewpal_pack_keys"] == [CAP]
    cleared = client.patch(f"/plans/{plan['id']}", json={"interviewpal_pack_key": None}, headers=auth_headers).json()
    assert cleared["interviewpal_pack_keys"] == []
    # the list wins when both are sent
    both = client.patch(f"/plans/{plan['id']}", json={"interviewpal_pack_keys": [HASHING], "interviewpal_pack_key": CAP}, headers=auth_headers).json()
    assert both["interviewpal_pack_keys"] == [HASHING]


def test_the_same_pack_list_can_belong_to_several_plans_and_only_the_owner_sees_it(client, auth_headers, other_headers):
    first = create_plan(client, auth_headers, name="Week 1", interviewpal_pack_keys=[HASHING, CAP]).json()
    second = create_plan(client, auth_headers, name="Week 1 again", interviewpal_pack_keys=[HASHING]).json()
    keys = {p["id"]: p["interviewpal_pack_keys"] for p in client.get("/plans", headers=auth_headers).json()}
    assert keys == {first["id"]: [HASHING, CAP], second["id"]: [HASHING]}
    assert client.get(f"/plans/{first['id']}", headers=other_headers).status_code == 404
    assert client.patch(f"/plans/{first['id']}", json={"interviewpal_pack_keys": []}, headers=other_headers).status_code == 404
    assert client.get(f"/plans/{first['id']}", headers=auth_headers).json()["interviewpal_pack_keys"] == [HASHING, CAP]


def test_the_deprecated_single_key_column_stays_equal_to_the_first_pack(client, auth_headers, db_session):
    """Migration 0005 keeps the old column so the previous release still works against this schema (code rollback is safe)."""
    from sqlalchemy import text

    def stored(plan_id):
        row = db_session.execute(
            text("SELECT interviewpal_pack_key, interviewpal_pack_keys FROM items.learning_plans WHERE id = :id"), {"id": plan_id}
        ).one()
        return row[0], row[1]

    plan = create_plan(client, auth_headers, interviewpal_pack_keys=[CAP, HASHING]).json()
    assert stored(plan["id"]) == (CAP, [CAP, HASHING])
    client.patch(f"/plans/{plan['id']}", json={"interviewpal_pack_keys": [HASHING]}, headers=auth_headers)
    assert stored(plan["id"]) == (HASHING, [HASHING])
    client.patch(f"/plans/{plan['id']}", json={"name": "renamed"}, headers=auth_headers)  # omitted: unchanged
    assert stored(plan["id"]) == (HASHING, [HASHING])
    client.patch(f"/plans/{plan['id']}", json={"interviewpal_pack_key": None}, headers=auth_headers)  # the deprecated form clears both
    assert stored(plan["id"]) == (None, [])
    client.patch(f"/plans/{plan['id']}", json={"interviewpal_pack_keys": []}, headers=auth_headers)
    assert stored(plan["id"]) == (None, [])


def test_a_plan_last_written_by_the_release_before_0005_still_shows_its_pack(client, auth_headers, db_session):
    """After a code rollback the older release writes only the single-key column; rolling forward again must not lose it."""
    from sqlalchemy import text

    plan = create_plan(client, auth_headers).json()
    db_session.execute(
        text("UPDATE items.learning_plans SET interviewpal_pack_key = :k, interviewpal_pack_keys = '[]'::jsonb WHERE id = :id"),
        {"k": PACK, "id": plan["id"]},
    )
    db_session.expire_all()
    seen = client.get(f"/plans/{plan['id']}", headers=auth_headers).json()
    assert seen["interviewpal_pack_keys"] == [PACK] and seen["interviewpal_pack_key"] == PACK
    # an explicit clear still clears (both columns), and a list write replaces it
    cleared = client.patch(f"/plans/{plan['id']}", json={"interviewpal_pack_keys": []}, headers=auth_headers).json()
    assert cleared["interviewpal_pack_keys"] == []


# ---------- Plan templates ----------

TEMPLATE_KEY = "system-design-foundations-week-1"


def test_every_template_uses_supported_pack_keys_and_unique_urls():
    supported = set(get_args(InterviewPalPackKey))
    for template in TEMPLATES.values():
        assert set(template.pack_keys) <= supported, template.key
        urls = [r.url for r in template.resources]
        assert len(urls) == len(set(urls)), template.key
        assert all(r.minutes > 0 and r.title.strip() for r in template.resources), template.key


def test_list_templates(client, auth_headers):
    response = client.get("/plans/templates", headers=auth_headers)
    assert response.status_code == 200
    keys = [t["key"] for t in response.json()]
    assert TEMPLATE_KEY in keys


def test_templates_need_a_signed_in_user(client):
    assert client.get("/plans/templates").status_code == 401
    assert client.post(f"/plans/templates/{TEMPLATE_KEY}/start").status_code == 401


def test_start_template_creates_an_ordered_plan_with_packs(client, auth_headers):
    template = TEMPLATES[TEMPLATE_KEY]
    response = client.post(f"/plans/templates/{TEMPLATE_KEY}/start", headers=auth_headers)
    assert response.status_code == 201
    plan = response.json()
    assert plan["name"] == template.name
    assert plan["interviewpal_pack_keys"] == list(template.pack_keys)
    assert [i["url"] for i in plan["items"]] == [r.url for r in template.resources]
    assert all(i["status"] == "not_started" for i in plan["items"])
    assert [i["estimated_effort_minutes"] for i in plan["items"]] == [r.minutes for r in template.resources]
    # The resources are now the user's own items, with the template's tags.
    library = {i["url"]: i for i in client.get("/", headers=auth_headers).json()}
    first = template.resources[0]
    assert set(library[first.url]["tags"]) == set(first.tags)


def test_start_template_reuses_a_resource_the_user_already_saved(client, auth_headers):
    url = TEMPLATES[TEMPLATE_KEY].resources[0].url
    mine = create_item(client, auth_headers, external_id=url, url=url, title="My own title", notes="my notes")
    plan = client.post(f"/plans/templates/{TEMPLATE_KEY}/start", headers=auth_headers).json()
    assert plan["items"][0]["item_id"] == mine["id"]
    assert plan["items"][0]["title"] == "My own title"
    same_url = [i for i in client.get("/", headers=auth_headers).json() if i["url"] == url]
    assert len(same_url) == 1


def test_starting_a_template_twice_makes_two_plans_without_duplicating_resources(client, auth_headers):
    first = client.post(f"/plans/templates/{TEMPLATE_KEY}/start", headers=auth_headers).json()
    second = client.post(f"/plans/templates/{TEMPLATE_KEY}/start", headers=auth_headers).json()
    assert first["id"] != second["id"]
    assert [i["item_id"] for i in first["items"]] == [i["item_id"] for i in second["items"]]


def test_start_unknown_template_returns_404(client, auth_headers):
    assert client.post("/plans/templates/no-such-template/start", headers=auth_headers).status_code == 404


def test_items_added_by_hand_come_after_the_template_order(client, auth_headers):
    plan = client.post(f"/plans/templates/{TEMPLATE_KEY}/start", headers=auth_headers).json()
    extra = create_item(client, auth_headers, external_id="extra", url="https://example.com/extra")
    client.post(f"/plans/{plan['id']}/items", json={"item_id": extra["id"]}, headers=auth_headers)
    items = client.get(f"/plans/{plan['id']}", headers=auth_headers).json()["items"]
    assert items[-1]["item_id"] == extra["id"]


# ---------- Practice results from InterviewPal ----------


def practice(client, headers, plan_id, **overrides):
    body = {"pack_key": "system-design-week-1", "session_ref": "abc12345-session-1", "questions": 6, "answered": 5,
            "got": 3, "partly": 1, "missed": 1, **overrides}
    return client.post(f"/plans/{plan_id}/practice", json=body, headers=headers)


def test_record_practice_adds_a_summary_per_pack(client, auth_headers):
    plan = create_plan(client, auth_headers, interviewpal_pack_keys=["system-design-consistent-hashing", "system-design-week-1"]).json()
    assert plan["practice"] == []
    response = practice(client, auth_headers, plan["id"])
    assert response.status_code == 200
    [summary] = response.json()["practice"]
    assert summary["pack_key"] == "system-design-week-1"
    assert (summary["sessions"], summary["last_answered"], summary["last_got"]) == (1, 5, 3)
    # A later session of another pack: the plan's pack order decides the order of the summaries.
    practice(client, auth_headers, plan["id"], pack_key="system-design-consistent-hashing", session_ref="abc12345-session-2", got=0, partly=0, missed=0)
    keys = [s["pack_key"] for s in client.get(f"/plans/{plan['id']}", headers=auth_headers).json()["practice"]]
    assert keys == ["system-design-consistent-hashing", "system-design-week-1"]


def test_the_same_session_is_recorded_once(client, auth_headers):
    plan = create_plan(client, auth_headers).json()
    practice(client, auth_headers, plan["id"])
    again = practice(client, auth_headers, plan["id"], answered=6)
    assert again.status_code == 200
    [summary] = again.json()["practice"]
    assert summary["sessions"] == 1 and summary["last_answered"] == 5


def test_latest_session_is_the_summary(client, auth_headers):
    plan = create_plan(client, auth_headers).json()
    practice(client, auth_headers, plan["id"], session_ref="first-session-1", got=1, partly=0, missed=0)
    practice(client, auth_headers, plan["id"], session_ref="second-session-2", got=4, partly=0, missed=0)
    [summary] = client.get(f"/plans/{plan['id']}", headers=auth_headers).json()["practice"]
    assert summary["sessions"] == 2 and summary["last_got"] == 4


@pytest.mark.parametrize(
    "overrides",
    [
        {"pack_key": "not-a-pack"},
        {"session_ref": "short"},
        {"session_ref": "has spaces in it"},
        {"questions": 0},
        {"answered": 7},
        {"got": 4, "partly": 1, "missed": 1},
    ],
)
def test_bad_practice_records_are_rejected(client, auth_headers, overrides):
    plan = create_plan(client, auth_headers).json()
    assert practice(client, auth_headers, plan["id"], **overrides).status_code == 422


def test_practice_on_someone_elses_plan_is_404(client, auth_headers, other_headers):
    plan = create_plan(client, auth_headers).json()
    assert practice(client, other_headers, plan["id"]).status_code == 404
    assert client.post(f"/plans/{plan['id']}/practice", json={}).status_code == 401


def test_deleting_a_plan_deletes_its_practice(client, auth_headers, db_session):
    from app.models import PlanPractice

    plan = create_plan(client, auth_headers).json()
    practice(client, auth_headers, plan["id"])
    client.delete(f"/plans/{plan['id']}", headers=auth_headers)
    db_session.expire_all()
    assert db_session.query(PlanPractice).filter(PlanPractice.plan_id == plan["id"]).count() == 0


# ---------- Copying a shared plan ----------


def copy_body(**overrides):
    return {
        "name": "Week 1 (from Priya)",
        "description": "Read in order.",
        "interviewpal_pack_keys": ["system-design-week-1", "not-a-pack-we-know", "system-design-week-1"],
        "resources": [
            {"title": "B first", "url": "https://example.com/b", "tags": ["CAP"], "notes": "shared note"},
            {"title": "A second", "url": "https://example.com/a"},
        ],
        **overrides,
    }


def test_copy_a_shared_plan_into_my_plans(client, auth_headers):
    response = client.post("/plans/copy", json=copy_body(), headers=auth_headers)
    assert response.status_code == 201
    plan = response.json()
    assert plan["name"] == "Week 1 (from Priya)"
    assert plan["interviewpal_pack_keys"] == ["system-design-week-1"]  # unknown keys dropped, repeats removed
    assert [i["title"] for i in plan["items"]] == ["B first", "A second"]  # the shared reading order
    assert all(i["status"] == "not_started" for i in plan["items"]) and plan["practice"] == []
    library = {i["url"]: i for i in client.get("/", headers=auth_headers).json()}
    assert library["https://example.com/b"]["tags"] == ["cap"] and library["https://example.com/b"]["notes"] == "shared note"


def test_copy_reuses_my_own_copy_of_a_resource(client, auth_headers):
    mine = create_item(client, auth_headers, external_id="https://example.com/a", url="https://example.com/a", title="My A")
    plan = client.post("/plans/copy", json=copy_body(), headers=auth_headers).json()
    assert plan["items"][1]["item_id"] == mine["id"] and plan["items"][1]["title"] == "My A"


@pytest.mark.parametrize(
    "overrides",
    [{"name": "  "}, {"resources": [{"title": "", "url": "https://x.example"}]}, {"resources": [{"title": "t", "url": "u"}] * 101}],
)
def test_copy_rejects_bad_input(client, auth_headers, overrides):
    assert client.post("/plans/copy", json=copy_body(**overrides), headers=auth_headers).status_code == 422


def test_copy_needs_a_signed_in_user(client):
    assert client.post("/plans/copy", json=copy_body()).status_code == 401


# ---------- Delete my account ----------


def test_delete_account_data_removes_only_the_callers_data(client, auth_headers, other_headers):
    mine = create_plan(client, auth_headers).json()
    item = create_item(client, auth_headers, external_id="del-1", url="https://example.com/del")
    client.post(f"/plans/{mine['id']}/items", json={"item_id": item["id"]}, headers=auth_headers)
    practice(client, auth_headers, mine["id"])
    theirs = create_plan(client, other_headers).json()

    assert client.delete("/account", headers=auth_headers).status_code == 204
    assert client.get("/plans", headers=auth_headers).json() == []
    assert client.get("/", headers=auth_headers).json() == []
    assert client.get(f"/plans/{theirs['id']}", headers=other_headers).status_code == 200
    assert client.delete("/account", headers=auth_headers).status_code == 204  # safe to repeat
    assert client.delete("/account").status_code == 401
