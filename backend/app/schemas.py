from pydantic import BaseModel
from typing import Optional, List
from datetime import date, datetime
from decimal import Decimal


class RawDealInput(BaseModel):
    tenant: str
    address: str
    size: Optional[str] = None
    rent: Optional[str] = None
    lease_type: Optional[str] = None
    start_date: Optional[str] = None
    term_months: Optional[str] = None
    source: str


class ImportError(BaseModel):
    index: int
    error: str


class ImportResponse(BaseModel):
    imported: int
    skipped: int
    errors: List[ImportError]


class DealResponse(BaseModel):
    id: int
    tenant: str
    street: str
    city: str
    state: str
    zip_code: Optional[str]
    size_sqft: int
    rent_psf: Decimal
    lease_type: str
    lease_start_date: date
    term_months: int
    source: str
    created_at: datetime

    class Config:
        from_attributes = True


class DealFilterParams(BaseModel):
    city: Optional[str] = None
    state: Optional[str] = None
    min_sqft: Optional[int] = None
    max_sqft: Optional[int] = None
    min_rent_psf: Optional[float] = None
    max_rent_psf: Optional[float] = None
    lease_type: Optional[str] = None
    search: Optional[str] = None
    page: int = 1
    page_size: int = 20
    sort_by: Optional[str] = "created_at"  # rent, size, created_at
    sort_order: Optional[str] = "desc"  # asc, desc


class DealListResponse(BaseModel):
    deals: List[DealResponse]
    total: int
    page: int
    page_size: int
    total_pages: int


class LeaseTypeBreakdown(BaseModel):
    lease_type: str
    count: int


class MarketSummaryResponse(BaseModel):
    city: str
    state: str
    deal_count: int
    avg_rent_psf: Optional[float]
    median_rent_psf: Optional[float]
    lease_type_breakdown: List[LeaseTypeBreakdown]

