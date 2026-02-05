from fastapi import FastAPI, Depends, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from sqlalchemy import and_, or_, func, desc, asc
from typing import List, Optional
from decimal import Decimal
import statistics

from app.database import get_db, engine, Base
from app.models import Deal, Tenant, Property
from app.schemas import (
    RawDealInput,
    ImportResponse,
    ImportError,
    DealResponse,
    DealFilterParams,
    DealListResponse,
    MarketSummaryResponse,
    LeaseTypeBreakdown
)
from app.normalize import (
    normalize_size,
    normalize_rent,
    normalize_lease_type,
    parse_address,
    normalize_date,
    normalize_term_months
)

# Create tables
Base.metadata.create_all(bind=engine)

app = FastAPI(title="Deal Intake & Explorer API")

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


def get_or_create_tenant(db: Session, tenant_name: str) -> Tenant:
    """Get existing tenant or create new one."""
    tenant = db.query(Tenant).filter(Tenant.name == tenant_name).first()
    if not tenant:
        tenant = Tenant(name=tenant_name)
        db.add(tenant)
        db.commit()
        db.refresh(tenant)
    return tenant


def get_or_create_property(
    db: Session, street: str, city: str, state: str, zip_code: Optional[str]
) -> Property:
    """Get existing property or create new one."""
    # Build full address for matching
    full_address = f"{street}, {city}, {state}"
    if zip_code:
        full_address += f" {zip_code}"
    
    # Try to find existing property
    property = db.query(Property).filter(
        and_(
            Property.street == street,
            Property.city == city,
            Property.state == state
        )
    ).first()
    
    if not property:
        property = Property(
            street=street,
            city=city,
            state=state,
            zip_code=zip_code,
            full_address=full_address
        )
        db.add(property)
        db.commit()
        db.refresh(property)
    return property


def check_duplicate(
    db: Session, tenant_id: int, property_id: int, start_date: date
) -> bool:
    """Check if a deal with same tenant, property, and start date already exists."""
    existing = db.query(Deal).filter(
        and_(
            Deal.tenant_id == tenant_id,
            Deal.property_id == property_id,
            Deal.lease_start_date == start_date
        )
    ).first()
    return existing is not None


@app.post("/deals/import", response_model=ImportResponse)
async def import_deals(deals: List[RawDealInput], db: Session = Depends(get_db)):
    """
    Import raw deal data, normalize it, and store in database.
    Returns counts of imported/skipped records and any errors.
    """
    imported = 0
    skipped = 0
    errors = []
    
    for idx, raw_deal in enumerate(deals):
        try:
            # Normalize fields
            size_sqft = normalize_size(raw_deal.size)
            if not size_sqft or size_sqft <= 0:
                errors.append(ImportError(index=idx, error="Invalid or missing size"))
                skipped += 1
                continue
            
            rent_psf = normalize_rent(raw_deal.rent, size_sqft)
            if not rent_psf or rent_psf <= 0:
                errors.append(ImportError(index=idx, error="Invalid or missing rent"))
                skipped += 1
                continue
            
            lease_type = normalize_lease_type(raw_deal.lease_type)
            lease_start_date = normalize_date(raw_deal.start_date)
            if not lease_start_date:
                errors.append(ImportError(index=idx, error="Invalid or missing start_date"))
                skipped += 1
                continue
            
            term_months = normalize_term_months(raw_deal.term_months)
            if not term_months or term_months <= 0:
                errors.append(ImportError(index=idx, error="Invalid or missing term_months"))
                skipped += 1
                continue
            
            # Parse address
            street, city, state, zip_code = parse_address(raw_deal.address)
            if not street or not city or not state:
                errors.append(ImportError(index=idx, error="Invalid or incomplete address"))
                skipped += 1
                continue
            
            # Validate tenant name
            if not raw_deal.tenant or not raw_deal.tenant.strip():
                errors.append(ImportError(index=idx, error="Missing tenant name"))
                skipped += 1
                continue
            
            # Get or create tenant and property
            tenant = get_or_create_tenant(db, raw_deal.tenant.strip())
            property = get_or_create_property(db, street, city, state, zip_code)
            
            # Check for duplicates
            if check_duplicate(db, tenant.id, property.id, lease_start_date):
                errors.append(ImportError(index=idx, error="Duplicate deal (same tenant, property, start date)"))
                skipped += 1
                continue
            
            # Create deal
            deal = Deal(
                tenant_id=tenant.id,
                property_id=property.id,
                size_sqft=size_sqft,
                rent_psf=Decimal(str(rent_psf)),
                lease_type=lease_type,
                lease_start_date=lease_start_date,
                term_months=term_months,
                source=raw_deal.source or "unknown"
            )
            
            db.add(deal)
            db.commit()
            imported += 1
            
        except Exception as e:
            errors.append(ImportError(index=idx, error=f"Unexpected error: {str(e)}"))
            skipped += 1
            db.rollback()
            continue
    
    return ImportResponse(imported=imported, skipped=skipped, errors=errors)


@app.get("/deals", response_model=DealListResponse)
async def get_deals(
    city: Optional[str] = Query(None),
    state: Optional[str] = Query(None),
    min_sqft: Optional[int] = Query(None),
    max_sqft: Optional[int] = Query(None),
    min_rent_psf: Optional[float] = Query(None),
    max_rent_psf: Optional[float] = Query(None),
    lease_type: Optional[str] = Query(None),
    search: Optional[str] = Query(None),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    sort_by: Optional[str] = Query("created_at"),
    sort_order: Optional[str] = Query("desc"),
    db: Session = Depends(get_db)
):
    """
    Get deals with filtering, pagination, and sorting.
    """
    query = db.query(Deal).join(Property).join(Tenant)
    
    # Apply filters
    if city:
        query = query.filter(Property.city.ilike(f"%{city}%"))
    if state:
        query = query.filter(Property.state.ilike(f"%{state}%"))
    if min_sqft:
        query = query.filter(Deal.size_sqft >= min_sqft)
    if max_sqft:
        query = query.filter(Deal.size_sqft <= max_sqft)
    if min_rent_psf:
        query = query.filter(Deal.rent_psf >= min_rent_psf)
    if max_rent_psf:
        query = query.filter(Deal.rent_psf <= max_rent_psf)
    if lease_type:
        query = query.filter(Deal.lease_type == lease_type.upper())
    if search:
        search_filter = or_(
            Tenant.name.ilike(f"%{search}%"),
            Property.street.ilike(f"%{search}%"),
            Property.city.ilike(f"%{search}%"),
            Property.full_address.ilike(f"%{search}%")
        )
        query = query.filter(search_filter)
    
    # Get total count
    total = query.count()
    
    # Apply sorting
    sort_column = None
    if sort_by == "rent":
        sort_column = Deal.rent_psf
    elif sort_by == "size":
        sort_column = Deal.size_sqft
    elif sort_by == "created_at":
        sort_column = Deal.created_at
    
    if sort_column:
        if sort_order == "asc":
            query = query.order_by(asc(sort_column))
        else:
            query = query.order_by(desc(sort_column))
    else:
        query = query.order_by(desc(Deal.created_at))
    
    # Apply pagination
    offset = (page - 1) * page_size
    deals = query.offset(offset).limit(page_size).all()
    
    # Convert to response format
    deal_responses = []
    for deal in deals:
        deal_responses.append(DealResponse(
            id=deal.id,
            tenant=deal.tenant.name,
            street=deal.property.street,
            city=deal.property.city,
            state=deal.property.state,
            zip_code=deal.property.zip_code,
            size_sqft=deal.size_sqft,
            rent_psf=deal.rent_psf,
            lease_type=deal.lease_type,
            lease_start_date=deal.lease_start_date,
            term_months=deal.term_months,
            source=deal.source,
            created_at=deal.created_at
        ))
    
    total_pages = (total + page_size - 1) // page_size
    
    return DealListResponse(
        deals=deal_responses,
        total=total,
        page=page,
        page_size=page_size,
        total_pages=total_pages
    )


@app.get("/analytics/market-summary", response_model=MarketSummaryResponse)
async def get_market_summary(
    city: str = Query(...),
    state: str = Query(...),
    min_sqft: Optional[int] = Query(None),
    max_sqft: Optional[int] = Query(None),
    db: Session = Depends(get_db)
):
    """
    Get market summary statistics for a given city/state.
    """
    query = db.query(Deal).join(Property).filter(
        Property.city.ilike(f"%{city}%"),
        Property.state.ilike(f"%{state}%")
    )
    
    if min_sqft:
        query = query.filter(Deal.size_sqft >= min_sqft)
    if max_sqft:
        query = query.filter(Deal.size_sqft <= max_sqft)
    
    deals = query.all()
    
    deal_count = len(deals)
    
    # Calculate rent statistics
    rents = [float(deal.rent_psf) for deal in deals if deal.rent_psf]
    avg_rent_psf = statistics.mean(rents) if rents else None
    median_rent_psf = statistics.median(rents) if rents else None
    
    # Lease type breakdown
    lease_type_counts = {}
    for deal in deals:
        lease_type = deal.lease_type
        lease_type_counts[lease_type] = lease_type_counts.get(lease_type, 0) + 1
    
    breakdown = [
        LeaseTypeBreakdown(lease_type=lt, count=count)
        for lt, count in lease_type_counts.items()
    ]
    
    return MarketSummaryResponse(
        city=city,
        state=state,
        deal_count=deal_count,
        avg_rent_psf=round(avg_rent_psf, 2) if avg_rent_psf else None,
        median_rent_psf=round(median_rent_psf, 2) if median_rent_psf else None,
        lease_type_breakdown=breakdown
    )


@app.get("/")
async def root():
    return {"message": "Deal Intake & Explorer API"}

