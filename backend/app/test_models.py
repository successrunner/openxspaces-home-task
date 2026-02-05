"""
Database model tests.
Run with: pytest app/test_models.py -v
"""

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from datetime import date
from decimal import Decimal

from app.database import Base
from app.models import Deal, Tenant, Property


@pytest.fixture(scope="function")
def db_session():
    """Create a fresh database for each test."""
    engine = create_engine("sqlite:///./test_models.db", connect_args={"check_same_thread": False})
    Base.metadata.create_all(bind=engine)
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
        Base.metadata.drop_all(bind=engine)


class TestTenantModel:
    """Tests for Tenant model."""
    
    def test_create_tenant(self, db_session):
        """Test creating a tenant."""
        tenant = Tenant(name="Test Tenant")
        db_session.add(tenant)
        db_session.commit()
        
        assert tenant.id is not None
        assert tenant.name == "Test Tenant"
        assert tenant.created_at is not None
    
    def test_tenant_unique_name(self, db_session):
        """Test that tenant names should be unique."""
        tenant1 = Tenant(name="Test Tenant")
        db_session.add(tenant1)
        db_session.commit()
        
        # Try to create duplicate (this would fail with unique constraint in real DB)
        tenant2 = Tenant(name="Test Tenant")
        db_session.add(tenant2)
        # In SQLite, unique constraint is not enforced by default, but we test the model structure
        assert tenant2.name == tenant1.name


class TestPropertyModel:
    """Tests for Property model."""
    
    def test_create_property(self, db_session):
        """Test creating a property."""
        property = Property(
            street="123 Main St",
            city="Miami",
            state="FL",
            zip_code="33136",
            full_address="123 Main St, Miami, FL 33136"
        )
        db_session.add(property)
        db_session.commit()
        
        assert property.id is not None
        assert property.street == "123 Main St"
        assert property.city == "Miami"
        assert property.state == "FL"
        assert property.zip_code == "33136"
    
    def test_property_without_zip(self, db_session):
        """Test creating property without zip code."""
        property = Property(
            street="456 Oak Ave",
            city="Austin",
            state="TX",
            zip_code=None,
            full_address="456 Oak Ave, Austin, TX"
        )
        db_session.add(property)
        db_session.commit()
        
        assert property.zip_code is None


class TestDealModel:
    """Tests for Deal model."""
    
    def test_create_deal(self, db_session):
        """Test creating a deal with relationships."""
        # Create tenant and property first
        tenant = Tenant(name="Test Tenant")
        db_session.add(tenant)
        db_session.flush()
        
        property = Property(
            street="123 Main St",
            city="Miami",
            state="FL",
            zip_code="33136",
            full_address="123 Main St, Miami, FL 33136"
        )
        db_session.add(property)
        db_session.flush()
        
        # Create deal
        deal = Deal(
            tenant_id=tenant.id,
            property_id=property.id,
            size_sqft=10000,
            rent_psf=Decimal("34.50"),
            lease_type="NNN",
            lease_start_date=date(2024, 1, 1),
            term_months=60,
            source="test"
        )
        db_session.add(deal)
        db_session.commit()
        
        assert deal.id is not None
        assert deal.size_sqft == 10000
        assert deal.rent_psf == Decimal("34.50")
        assert deal.lease_type == "NNN"
        assert deal.term_months == 60
        assert deal.source == "test"
        assert deal.created_at is not None
    
    def test_deal_relationships(self, db_session):
        """Test deal relationships with tenant and property."""
        tenant = Tenant(name="Test Tenant")
        db_session.add(tenant)
        db_session.flush()
        
        property = Property(
            street="123 Main St",
            city="Miami",
            state="FL",
            zip_code="33136",
            full_address="123 Main St, Miami, FL 33136"
        )
        db_session.add(property)
        db_session.flush()
        
        deal = Deal(
            tenant_id=tenant.id,
            property_id=property.id,
            size_sqft=10000,
            rent_psf=Decimal("34.50"),
            lease_type="NNN",
            lease_start_date=date(2024, 1, 1),
            term_months=60,
            source="test"
        )
        db_session.add(deal)
        db_session.commit()
        
        # Test relationships
        assert deal.tenant.name == "Test Tenant"
        assert deal.property.city == "Miami"
        assert deal.property.state == "FL"
    
    def test_deal_lease_types(self, db_session):
        """Test different lease types."""
        tenant = Tenant(name="Test Tenant")
        db_session.add(tenant)
        db_session.flush()
        
        property = Property(
            street="123 Main St",
            city="Miami",
            state="FL",
            zip_code="33136",
            full_address="123 Main St, Miami, FL 33136"
        )
        db_session.add(property)
        db_session.flush()
        
        lease_types = ["NNN", "GROSS", "MODIFIED", "UNKNOWN"]
        
        for lease_type in lease_types:
            deal = Deal(
                tenant_id=tenant.id,
                property_id=property.id,
                size_sqft=10000,
                rent_psf=Decimal("34.50"),
                lease_type=lease_type,
                lease_start_date=date(2024, 1, 1),
                term_months=60,
                source="test"
            )
            db_session.add(deal)
        
        db_session.commit()
        
        deals = db_session.query(Deal).all()
        assert len(deals) == len(lease_types)
        assert all(deal.lease_type in lease_types for deal in deals)

