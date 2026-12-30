"""Explore browse counts and the filters those chips use."""


def test_counts_match_browse_filters(client):
    counts = client.get("/api/v1/opportunities/counts")
    assert counts.status_code == 200, counts.text
    assert "s-maxage=60" in counts.headers.get("cache-control", "")
    body = counts.json()
    assert body["kind"]
    assert all(item["count"] > 0 for group in body.values() for item in group)

    scholarship = next(item for item in body["kind"] if item["code"] == "scholarship")
    listed = client.get("/api/v1/opportunities", params={"category": "scholarship", "page_size": 1})
    assert listed.json()["total"] == scholarship["count"]

    funded = next(item for item in body["funding"] if item["code"] == "fully_funded")
    funded_list = client.get("/api/v1/opportunities", params={"funding_group": "fully_funded", "page_size": 1})
    assert funded_list.json()["total"] == funded["count"]

    girls = next((item for item in body["who"] if item["code"] == "girls"), None)
    if girls:
        girls_list = client.get("/api/v1/opportunities", params={"who": "girls", "page_size": 100})
        assert girls_list.json()["total"] == girls["count"]
        assert all(item["women_only"] is True for item in girls_list.json()["items"])

    college = next(item for item in body["who"] if item["code"] == "college")
    college_list = client.get("/api/v1/opportunities", params={"who": "college", "page_size": 100})
    assert college_list.json()["total"] == college["count"]
    assert all(
        item["education_levels"]
        and any(token in item["education_levels"].lower() for token in ("undergraduate", "postgraduate", "college", "university"))
        for item in college_list.json()["items"]
    )


def test_school_class_chips_use_class_range_and_school_text(client):
    class_eight = client.get("/api/v1/opportunities", params={"who": "class_8_10", "page_size": 100})
    class_eleven = client.get("/api/v1/opportunities", params={"who": "class_11_12", "page_size": 100})
    assert class_eight.status_code == 200
    assert class_eleven.status_code == 200
    eight_slugs = {item["slug"] for item in class_eight.json()["items"]}
    eleven_slugs = {item["slug"] for item in class_eleven.json()["items"]}
    assert "nmmss" in eight_slugs
    assert "nmmss" in eleven_slugs
    assert "chevening-india" not in eight_slugs
    assert "afs-india" in eight_slugs
    assert "afs-india" in eleven_slugs


def test_deadline_windows_and_invalid_browse_values(client):
    rolling = client.get("/api/v1/opportunities", params={"deadline_window": "rolling", "page_size": 100})
    assert rolling.status_code == 200
    assert all(item["is_rolling"] is True for item in rolling.json()["items"])

    check_site = client.get("/api/v1/opportunities", params={"deadline_window": "check_site", "page_size": 100})
    assert check_site.status_code == 200
    assert all(item["is_rolling"] is False and item["application_deadline"] is None for item in check_site.json()["items"])

    counts = client.get("/api/v1/opportunities/counts").json()
    check_chip = next(item for item in counts["deadline"] if item["code"] == "check_site")
    assert check_chip["count"] == check_site.json()["total"]

    bad_who = client.get("/api/v1/opportunities", params={"who": "teachers"})
    assert bad_who.status_code == 400
    bad_window = client.get("/api/v1/opportunities", params={"deadline_window": "someday"})
    assert bad_window.status_code == 400

    soon = client.get("/api/v1/opportunities", params={"deadline_window": "closing_soon", "page_size": 6, "sort": "deadline"})
    assert soon.status_code == 200
    assert len(soon.json()["items"]) <= 6
    assert all(item["application_deadline"] and item["is_rolling"] is False for item in soon.json()["items"])


def test_list_page_size_24(client):
    response = client.get("/api/v1/opportunities", params={"page_size": 24, "page": 1})
    assert response.status_code == 200
    body = response.json()
    assert body["page_size"] == 24
    assert len(body["items"]) <= 24
    assert body["total"] >= len(body["items"])
