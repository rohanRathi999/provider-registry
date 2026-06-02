API_KEY = "changeme"
HEADERS = {"X-API-Key": API_KEY}

VALID_PAYLOAD = {
    "name": "Dr. Jane Smith",
    "npi": "1234567893",
    "license_number": "ML-12345",
    "state": "CA",
}


class TestCreateProvider:
    async def test_create_valid_provider_returns_201(self, client):
        response = await client.post("/api/v1/providers", json=VALID_PAYLOAD, headers=HEADERS)
        assert response.status_code == 201
        body = response.json()
        assert body["validation_status"] == "valid"
        assert "provider_id" in body

    async def test_create_provider_invalid_npi_returns_422(self, client):
        payload = {**VALID_PAYLOAD, "npi": "1234567890"}
        response = await client.post("/api/v1/providers", json=payload, headers=HEADERS)
        assert response.status_code == 422
        body = response.json()["detail"]
        assert body["validation_status"] == "invalid"
        fields = [e["field"] for e in body["errors"]]
        assert "npi" in fields

    async def test_create_provider_invalid_state_returns_422(self, client):
        payload = {**VALID_PAYLOAD, "state": "ZZ"}
        response = await client.post("/api/v1/providers", json=payload, headers=HEADERS)
        assert response.status_code == 422
        body = response.json()["detail"]
        assert body["validation_status"] == "invalid"
        fields = [e["field"] for e in body["errors"]]
        assert "state" in fields

    async def test_create_provider_invalid_license_returns_422(self, client):
        payload = {**VALID_PAYLOAD, "license_number": "X"}
        response = await client.post("/api/v1/providers", json=payload, headers=HEADERS)
        assert response.status_code == 422
        body = response.json()["detail"]
        assert body["validation_status"] == "invalid"
        fields = [e["field"] for e in body["errors"]]
        assert "license_number" in fields

    async def test_create_provider_multiple_errors(self, client):
        payload = {**VALID_PAYLOAD, "npi": "0000000000", "state": "ZZ"}
        response = await client.post("/api/v1/providers", json=payload, headers=HEADERS)
        assert response.status_code == 422
        errors = response.json()["detail"]["errors"]
        fields = [e["field"] for e in errors]
        assert "npi" in fields
        assert "state" in fields

    async def test_create_duplicate_npi_returns_409(self, client):
        await client.post("/api/v1/providers", json=VALID_PAYLOAD, headers=HEADERS)
        response = await client.post("/api/v1/providers", json=VALID_PAYLOAD, headers=HEADERS)
        assert response.status_code == 409
        assert response.json()["detail"]["error"] == "NPI already registered"

    async def test_create_provider_no_api_key_returns_401(self, client):
        response = await client.post("/api/v1/providers", json=VALID_PAYLOAD)
        assert response.status_code == 401

    async def test_create_provider_missing_field_returns_422(self, client):
        payload = {"name": "Dr. Smith", "npi": "1234567893", "state": "CA"}
        response = await client.post("/api/v1/providers", json=payload, headers=HEADERS)
        assert response.status_code == 422


class TestGetProvider:
    async def test_get_existing_provider(self, client):
        create_resp = await client.post("/api/v1/providers", json=VALID_PAYLOAD, headers=HEADERS)
        provider_id = create_resp.json()["provider_id"]
        response = await client.get(f"/api/v1/providers/{provider_id}", headers=HEADERS)
        assert response.status_code == 200
        body = response.json()
        assert body["npi"] == VALID_PAYLOAD["npi"]
        assert body["state"] == VALID_PAYLOAD["state"]
        assert body["validation_status"] == "valid"

    async def test_get_nonexistent_provider_returns_404(self, client):
        response = await client.get(
            "/api/v1/providers/00000000-0000-0000-0000-000000000000",
            headers=HEADERS,
        )
        assert response.status_code == 404


class TestHealth:
    async def test_health_no_auth(self, client):
        response = await client.get("/health")
        assert response.status_code == 200
        assert response.json() == {"status": "ok"}
