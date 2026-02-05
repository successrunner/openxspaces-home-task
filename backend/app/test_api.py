"""
Integration tests for API endpoints.
Run with: pytest app/test_api.py -v
"""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.database import Base, get_db
from app.main import app
from decimal import Decimal

# Create test database
SQLALCHEMY_DATABASE_URL = "sqlite:///./test.db"
engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


@pytest.fixture(scope="function")
def db_session():
    """Create a fresh database for each test."""
    Base.metadata.create_all(bind=engine)
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()
        Base.metadata.drop_all(bind=engine)


@pytest.fixture(scope="function")
def client(db_session):
    """Create a test client with database override."""
    def override_get_db():
        try:
            yield db_session
        finally:
            pass
    
    app.dependency_overrides[get_db] = override_get_db
    yield TestClient(app)
    app.dependency_overrides.clear()


@pytest.fixture
def sample_deals():
    """Sample deal data for testing."""
    return [
        {
            "tenant": "Test Tenant 1",
            "address": "123 Main St, Miami, FL 33136",
            "size": "10,000",
            "rent": "$34/SF",
            "lease_type": "triple net",
            "start_date": "2024-02-01",
            "term_months": 60,
            "source": "test"
        },
        {
            "tenant": "Test Tenant 2",
            "address": "456 Oak Ave, Austin, TX 78701",
            "size": 8500,
            "rent": "45000/mo",
            "lease_type": "gross",
            "start_date": "2023-11-15",
            "term_months": 48,
            "source": "test"
        }
    ]


class TestImportEndpoint:
    """Tests for POST /deals/import endpoint."""
    
    def test_import_valid_deals(self, client, sample_deals):
        """Test importing valid deals."""
        response = client.post("/deals/import", json=sample_deals)
        assert response.status_code == 200
        data = response.json()
        assert data["imported"] == 2
        assert data["skipped"] == 0
        assert len(data["errors"]) == 0
    
    def test_import_with_invalid_data(self, client):
        """Test importing deals with invalid data."""
        invalid_deals = [
            {
                "tenant": "Test Tenant",
                "address": "123 Main St, Miami, FL 33136",
                "size": "invalid",
                "rent": "$34/SF",
                "lease_type": "NNN",
                "start_date": "2024-02-01",
                "term_months": 60,
                "source": "test"
            },
            {
                "tenant": "",
                "address": "456 Oak Ave, Austin, TX 78701",
                "size": 8500,
                "rent": "45000/mo",
                "lease_type": "gross",
                "start_date": "2023-11-15",
                "term_months": 48,
                "source": "test"
            }
        ]
        response = client.post("/deals/import", json=invalid_deals)
        assert response.status_code == 200
        data = response.json()
        assert data["imported"] == 0
        assert data["skipped"] == 2
        assert len(data["errors"]) == 2
    
    def test_import_duplicate_deal(self, client, sample_deals):
        """Test that duplicate deals are skipped."""
        # Import first time
        response = client.post("/deals/import", json=sample_deals)
        assert response.status_code == 200
        assert response.json()["imported"] == 2
        
        # Import again (duplicates)
        response = client.post("/deals/import", json=sample_deals)
        assert response.status_code == 200
        data = response.json()
        assert data["imported"] == 0
        assert data["skipped"] == 2
        assert any("Duplicate" in err["error"] for err in data["errors"])
    
    def test_import_missing_required_fields(self, client):
        """Test importing deals with missing required fields."""
        incomplete_deals = [
            {
                "tenant": "Test Tenant",
                "address": "123 Main St, Miami, FL 33136",
                # Missing size, rent, etc.
            }
        ]
        response = client.post("/deals/import", json=incomplete_deals)
        assert response.status_code == 200
        data = response.json()
        assert data["imported"] == 0
        assert data["skipped"] >= 1
    
    def test_import_empty_array(self, client):
        """Test importing empty array."""
        response = client.post("/deals/import", json=[])
        assert response.status_code == 200
        data = response.json()
        assert data["imported"] == 0
        assert data["skipped"] == 0


class TestGetDealsEndpoint:
    """Tests for GET /deals endpoint."""
    
    def test_get_deals_empty(self, client):
        """Test getting deals when database is empty."""
        response = client.get("/deals")
        assert response.status_code == 200
        data = response.json()
        assert data["total"] == 0
        assert len(data["deals"]) == 0
    
    def test_get_deals_with_data(self, client, sample_deals):
        """Test getting deals after importing."""
        # Import deals first
        client.post("/deals/import", json=sample_deals)
        
        # Get deals
        response = client.get("/deals")
        assert response.status_code == 200
        data = response.json()
        assert data["total"] == 2
        assert len(data["deals"]) == 2
    
    def test_filter_by_city(self, client, sample_deals):
        """Test filtering deals by city."""
        client.post("/deals/import", json=sample_deals)
        
        response = client.get("/deals?city=Miami")
        assert response.status_code == 200
        data = response.json()
        assert data["total"] == 1
        assert data["deals"][0]["city"] == "Miami"
    
    def test_filter_by_state(self, client, sample_deals):
        """Test filtering deals by state."""
        client.post("/deals/import", json=sample_deals)
        
        response = client.get("/deals?state=TX")
        assert response.status_code == 200
        data = response.json()
        assert data["total"] == 1
        assert data["deals"][0]["state"] == "TX"
    
    def test_filter_by_min_sqft(self, client, sample_deals):
        """Test filtering deals by minimum square feet."""
        client.post("/deals/import", json=sample_deals)
        
        response = client.get("/deals?min_sqft=9000")
        assert response.status_code == 200
        data = response.json()
        assert all(deal["size_sqft"] >= 9000 for deal in data["deals"])
    
    def test_filter_by_max_sqft(self, client, sample_deals):
        """Test filtering deals by maximum square feet."""
        client.post("/deals/import", json=sample_deals)
        
        response = client.get("/deals?max_sqft=9000")
        assert response.status_code == 200
        data = response.json()
        assert all(deal["size_sqft"] <= 9000 for deal in data["deals"])
    
    def test_filter_by_lease_type(self, client, sample_deals):
        """Test filtering deals by lease type."""
        client.post("/deals/import", json=sample_deals)
        
        response = client.get("/deals?lease_type=NNN")
        assert response.status_code == 200
        data = response.json()
        assert all(deal["lease_type"] == "NNN" for deal in data["deals"])
    
    def test_search_functionality(self, client, sample_deals):
        """Test free-text search."""
        client.post("/deals/import", json=sample_deals)
        
        response = client.get("/deals?search=Test Tenant 1")
        assert response.status_code == 200
        data = response.json()
        assert data["total"] >= 1
        assert any("Test Tenant 1" in deal["tenant"] for deal in data["deals"])
    
    def test_pagination(self, client, sample_deals):
        """Test pagination."""
        # Create more deals
        many_deals = sample_deals * 5  # 10 deals total
        client.post("/deals/import", json=many_deals)
        
        # First page
        response = client.get("/deals?page=1&page_size=5")
        assert response.status_code == 200
        data = response.json()
        assert len(data["deals"]) == 5
        assert data["page"] == 1
        assert data["total_pages"] == 2
        
        # Second page
        response = client.get("/deals?page=2&page_size=5")
        assert response.status_code == 200
        data = response.json()
        assert len(data["deals"]) == 5
        assert data["page"] == 2
    
    def test_sorting_by_rent(self, client, sample_deals):
        """Test sorting deals by rent."""
        client.post("/deals/import", json=sample_deals)
        
        response = client.get("/deals?sort_by=rent&sort_order=asc")
        assert response.status_code == 200
        data = response.json()
        rents = [deal["rent_psf"] for deal in data["deals"]]
        assert rents == sorted(rents)
    
    def test_sorting_by_size(self, client, sample_deals):
        """Test sorting deals by size."""
        client.post("/deals/import", json=sample_deals)
        
        response = client.get("/deals?sort_by=size&sort_order=desc")
        assert response.status_code == 200
        data = response.json()
        sizes = [deal["size_sqft"] for deal in data["deals"]]
        assert sizes == sorted(sizes, reverse=True)


class TestMarketSummaryEndpoint:
    """Tests for GET /analytics/market-summary endpoint."""
    
    def test_market_summary_empty(self, client):
        """Test market summary with no deals."""
        response = client.get("/analytics/market-summary?city=Miami&state=FL")
        assert response.status_code == 200
        data = response.json()
        assert data["deal_count"] == 0
        assert data["avg_rent_psf"] is None
        assert data["median_rent_psf"] is None
    
    def test_market_summary_with_data(self, client, sample_deals):
        """Test market summary with deals."""
        client.post("/deals/import", json=sample_deals)
        
        response = client.get("/analytics/market-summary?city=Miami&state=FL")
        assert response.status_code == 200
        data = response.json()
        assert data["deal_count"] == 1
        assert data["avg_rent_psf"] is not None
        assert data["median_rent_psf"] is not None
        assert len(data["lease_type_breakdown"]) > 0
    
    def test_market_summary_with_sqft_filter(self, client, sample_deals):
        """Test market summary with sqft filtering."""
        client.post("/deals/import", json=sample_deals)
        
        response = client.get("/analytics/market-summary?city=Miami&state=FL&min_sqft=5000")
        assert response.status_code == 200
        data = response.json()
        assert data["deal_count"] >= 0
    
    def test_market_summary_lease_type_breakdown(self, client, sample_deals):
        """Test that lease type breakdown is correct."""
        client.post("/deals/import", json=sample_deals)
        
        response = client.get("/analytics/market-summary?city=Miami&state=FL")
        assert response.status_code == 200
        data = response.json()
        
        # Check breakdown structure
        for breakdown in data["lease_type_breakdown"]:
            assert "lease_type" in breakdown
            assert "count" in breakdown
            assert breakdown["count"] > 0


class TestRootEndpoint:
    """Tests for root endpoint."""
    
    def test_root_endpoint(self, client):
        """Test root endpoint returns message."""
        response = client.get("/")
        assert response.status_code == 200
        data = response.json()
        assert "message" in data

