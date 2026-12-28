def test_health(client):
    response = client.get("/api/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_isochrone_returns_cells_within_time(client, sol_cell):
    params = {"lat": 40.4169, "lon": -3.7035, "max_minutes": 30}
    response = client.get("/api/isochrone", params=params)

    assert response.status_code == 200
    body = response.json()
    assert body["origin"] == sol_cell
    # La celda a 40 minutos queda fuera
    assert [c["minutes"] for c in body["cells"]] == [0, 5]


def test_point_outside_grid_returns_404(client):
    response = client.get("/api/isochrone", params={"lat": 40.6, "lon": -3.6})
    assert response.status_code == 404


def test_invalid_parameters_return_422(client):
    london = client.get("/api/isochrone", params={"lat": 51.5, "lon": -0.1})
    zero_minutes = client.get("/api/isochrone", params={"lat": 40.4, "lon": -3.7, "max_minutes": 0})
    assert london.status_code == 422
    assert zero_minutes.status_code == 422
