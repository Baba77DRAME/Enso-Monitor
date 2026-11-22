def test_list_observations_returns_all(db_client):
    response = db_client.get("/api/v1/observations")
    assert response.status_code == 200

    data = response.json()
    assert data["total"] == 4
    assert len(data["results"]) == 4
    assert data["page"] == 1
    assert data["page_size"] == 50


def test_list_observations_structure(db_client):
    response = db_client.get("/api/v1/observations")
    obs = response.json()["results"][0]

    assert "id" in obs
    assert "season" in obs
    assert "year" in obs
    assert "period_start" in obs
    assert "oni" in obs
    assert "source" in obs


def test_list_observations_sorted_by_date(db_client):
    response = db_client.get("/api/v1/observations")
    results = response.json()["results"]
    dates = [r["period_start"] for r in results]
    assert dates == sorted(dates)


def test_filter_by_start_date(db_client):
    response = db_client.get("/api/v1/observations?start_date=2005-01-01")
    data = response.json()
    assert data["total"] == 2
    for obs in data["results"]:
        assert obs["period_start"] >= "2005-01-01"


def test_filter_by_end_date(db_client):
    response = db_client.get("/api/v1/observations?end_date=2000-12-31")
    data = response.json()
    assert data["total"] == 2
    for obs in data["results"]:
        assert obs["period_start"] <= "2000-12-31"


def test_filter_by_start_and_end_date(db_client):
    response = db_client.get(
        "/api/v1/observations?start_date=2000-07-01&end_date=2005-12-31"
    )
    data = response.json()
    assert data["total"] == 2


def test_reject_invalid_date_format(db_client):
    response = db_client.get("/api/v1/observations?start_date=not-a-date")
    assert response.status_code == 422


def test_reject_start_date_after_end_date(db_client):
    response = db_client.get(
        "/api/v1/observations?start_date=2010-01-01&end_date=2000-01-01"
    )
    assert response.status_code == 422
    assert "start_date" in response.json()["detail"].lower()


def test_reject_invalid_page_size(db_client):
    response = db_client.get("/api/v1/observations?page_size=0")
    assert response.status_code == 422


def test_reject_page_size_too_large(db_client):
    response = db_client.get("/api/v1/observations?page_size=201")
    assert response.status_code == 422


def test_no_results_for_out_of_range_dates(db_client):
    response = db_client.get(
        "/api/v1/observations?start_date=1800-01-01&end_date=1899-12-31"
    )
    assert response.status_code == 200
    data = response.json()
    assert data["total"] == 0
    assert data["results"] == []


def test_pagination_page_size(db_client):
    response = db_client.get("/api/v1/observations?page_size=2")
    data = response.json()
    assert data["total"] == 4
    assert len(data["results"]) == 2
    assert data["page_size"] == 2


def test_pagination_second_page(db_client):
    response = db_client.get("/api/v1/observations?page=2&page_size=2")
    data = response.json()
    assert data["total"] == 4
    assert len(data["results"]) == 2
    assert data["page"] == 2


def test_functional_api_filtered_results_contain_correct_oni_values(db_client):
    response = db_client.get(
        "/api/v1/observations?start_date=2000-01-01&end_date=2000-12-31"
    )
    assert response.status_code == 200
    data = response.json()

    assert data["total"] == 2

    onis = {round(float(obs["oni"]), 1) for obs in data["results"]}
    assert 0.5 in onis
    assert 1.2 in onis

    for obs in data["results"]:
        assert "2000-01-01" <= obs["period_start"] <= "2000-12-31"


def test_functional_api_observations_outside_period_are_excluded(db_client):
    response = db_client.get(
        "/api/v1/observations?start_date=2000-01-01&end_date=2000-12-31"
    )
    data = response.json()

    years_returned = {obs["year"] for obs in data["results"]}
    assert 2005 not in years_returned
    assert 2010 not in years_returned


def test_functional_api_invalid_date_format_rejected_with_422(db_client):
    invalid_inputs = [
        "not-a-date",
        "2000/01/01",
        "01-01-2000",
        "2000-13-01",
    ]
    for bad_date in invalid_inputs:
        response = db_client.get(f"/api/v1/observations?start_date={bad_date}")
        assert response.status_code == 422, (
            f"Date '{bad_date}' devrait être rejetée avec 422, "
            f"reçu {response.status_code}"
        )
