import pytest
import sys
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BASE_DIR)

os.chdir(BASE_DIR)

from main import app


@pytest.fixture
def client():
    from starlette.testclient import TestClient
    with TestClient(app) as c:
        yield c


@pytest.fixture
def valid_request():
    return {
        "description": "Spent pharmaceutical solvents from API manufacturing",
        "quantity": 15,
        "location": "bommasandra"
    }


def test_root_endpoint(client):
    response = client.get("/")
    assert response.status_code == 200
    data = response.json()
    assert "service" in data
    assert data["service"] == "SALVAGER API"


def test_health_check(client):
    response = client.get("/api/health")
    assert response.status_code == 200
    data = response.json()
    assert "status" in data
    assert "facilities_loaded" in data
    assert "model_loaded" in data


def test_analyze_valid_request(client, valid_request):
    response = client.post("/api/analyze", json=valid_request)
    
    assert response.status_code == 200
    data = response.json()
    
    assert data["success"] == True
    assert "matches" in data
    assert "input_summary" in data
    assert "processing_time_ms" in data
    
    assert data["input_summary"]["description"] == valid_request["description"]
    assert data["input_summary"]["quantity_tons_month"] == valid_request["quantity"]


def test_analyze_short_description(client):
    response = client.post("/api/analyze", json={
        "description": "waste",
        "quantity": 15,
        "location": "bangalore"
    })
    
    assert response.status_code == 422


def test_analyze_invalid_quantity(client):
    response = client.post("/api/analyze", json={
        "description": "Pharmaceutical waste from manufacturing",
        "quantity": -5,
        "location": "bangalore"
    })
    
    assert response.status_code == 422


def test_analyze_invalid_location(client):
    response = client.post("/api/analyze", json={
        "description": "Pharmaceutical waste from manufacturing",
        "quantity": 15,
        "location": "mumbai"
    })
    
    assert response.status_code == 422


def test_demo_scenario(client):
    response = client.post("/api/demo")
    
    assert response.status_code == 200
    data = response.json()
    assert data["success"] == True


def test_statistics(client):
    response = client.get("/api/stats")
    
    assert response.status_code == 200
    data = response.json()
    assert "total_facilities" in data


def test_response_time(client, valid_request):
    import time
    
    start = time.time()
    response = client.post("/api/analyze", json=valid_request)
    duration = time.time() - start
    
    assert response.status_code == 200
    assert duration < 3.0, f"Response took {duration:.2f}s, should be < 3s"


def test_concurrent_requests(client, valid_request):
    import concurrent.futures
    
    def make_request():
        return client.post("/api/analyze", json=valid_request)
    
    with concurrent.futures.ThreadPoolExecutor(max_workers=5) as executor:
        futures = [executor.submit(make_request) for _ in range(5)]
        results = [f.result() for f in futures]
    
    assert all(r.status_code == 200 for r in results)


def test_output_matches_contract(client, valid_request):
    response = client.post("/api/analyze", json=valid_request)
    data = response.json()
    
    assert set(data.keys()) == {
        "success", "input_summary", "matches", 
        "total_found", "processing_time_ms"
    }


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])