import re
from typing import Optional, Tuple
from datetime import datetime


def normalize_size(size_input) -> Optional[int]:
    """
    Normalize size input to integer square feet.
    Handles: "10,000", 10000, "15,500 sf", "12000"
    """
    if size_input is None:
        return None
    
    # Convert to string and remove common suffixes
    size_str = str(size_input).strip().lower()
    size_str = re.sub(r'\s*(sf|sqft|sq\.?\s*ft\.?)\s*$', '', size_str)
    
    # Remove commas and whitespace
    size_str = re.sub(r'[,\s]', '', size_str)
    
    try:
        return int(float(size_str))
    except (ValueError, TypeError):
        return None


def normalize_rent(rent_input, size_sqft: Optional[int] = None) -> Optional[float]:
    """
    Normalize rent to $/SF.
    Handles: "$34/SF", "34", "$45000/mo", "45000/mo", "$36", "$28 / sf"
    """
    if rent_input is None:
        return None
    
    rent_str = str(rent_input).strip().lower()
    
    # Check for "not provided" or invalid values
    if rent_str in ["not provided", "n/a", "na", "null", ""]:
        return None
    
    # Remove currency symbols and whitespace
    rent_str = re.sub(r'[\$,\s]', '', rent_str)
    
    # Check if it's already in $/SF format
    if '/sf' in rent_str or '/sqft' in rent_str or '/sq' in rent_str:
        rent_str = re.sub(r'/\s*(sf|sqft|sq\.?\s*ft\.?)', '', rent_str)
        try:
            return float(rent_str)
        except ValueError:
            return None
    
    # Check if it's monthly rent (needs size to convert)
    if '/mo' in rent_str or '/month' in rent_str:
        rent_str = re.sub(r'/\s*(mo|month)', '', rent_str)
        try:
            monthly_rent = float(rent_str)
            if size_sqft and size_sqft > 0:
                # Convert monthly rent to annual, then to per SF
                annual_rent = monthly_rent * 12
                return round(annual_rent / size_sqft, 2)
            return None
        except ValueError:
            return None
    
    # Assume it's $/SF if it's just a number and we have size
    # Otherwise, if no size, assume it's $/SF
    try:
        rent_value = float(rent_str)
        # If we have size and the number seems too large for $/SF, assume monthly
        if size_sqft and size_sqft > 0 and rent_value > 1000:
            # Likely monthly rent
            annual_rent = rent_value * 12
            return round(annual_rent / size_sqft, 2)
        return rent_value
    except ValueError:
        return None


def normalize_lease_type(lease_type_input) -> str:
    """
    Normalize lease type to: NNN, GROSS, MODIFIED, or UNKNOWN
    """
    if not lease_type_input:
        return "UNKNOWN"
    
    lease_str = str(lease_type_input).strip().upper()
    
    # Remove common variations
    lease_str = re.sub(r'\s+', ' ', lease_str)
    
    # Check for NNN variations
    if lease_str in ["NNN", "TRIPLE NET", "TRIPLE-NET", "3N"]:
        return "NNN"
    
    # Check for GROSS variations
    if lease_str in ["GROSS", "GROSS LEASE", "FULL SERVICE"]:
        return "GROSS"
    
    # Check for MODIFIED variations
    if lease_str in ["MODIFIED", "MODIFIED GROSS", "MOD GROSS", "MODIFIED-GROSS"]:
        return "MODIFIED"
    
    return "UNKNOWN"


def parse_address(address_input) -> Tuple[Optional[str], Optional[str], Optional[str], Optional[str]]:
    """
    Parse address into street, city, state, zip.
    Returns: (street, city, state, zip_code)
    """
    if not address_input:
        return (None, None, None, None)
    
    address = str(address_input).strip()
    
    # Try to extract zip code (5 digits, possibly with -4 extension)
    zip_match = re.search(r'\b(\d{5}(?:-\d{4})?)\b', address)
    zip_code = zip_match.group(1) if zip_match else None
    
    # Remove zip from address for further parsing
    if zip_code:
        address = re.sub(r'\b' + re.escape(zip_code) + r'\b', '', address).strip()
    
    # Common state abbreviations
    states = [
        'AL', 'AK', 'AZ', 'AR', 'CA', 'CO', 'CT', 'DE', 'FL', 'GA',
        'HI', 'ID', 'IL', 'IN', 'IA', 'KS', 'KY', 'LA', 'ME', 'MD',
        'MA', 'MI', 'MN', 'MS', 'MO', 'MT', 'NE', 'NV', 'NH', 'NJ',
        'NM', 'NY', 'NC', 'ND', 'OH', 'OK', 'OR', 'PA', 'RI', 'SC',
        'SD', 'TN', 'TX', 'UT', 'VT', 'VA', 'WA', 'WV', 'WI', 'WY'
    ]
    
    # Try to find state (2-letter abbreviation, usually at end before zip)
    state = None
    state_match = re.search(r'\b(' + '|'.join(states) + r')\b', address, re.IGNORECASE)
    if state_match:
        state = state_match.group(1).upper()
        # Remove state from address
        address = re.sub(r'\b' + re.escape(state_match.group(1)) + r'\b', '', address, flags=re.IGNORECASE).strip()
    
    # Split by comma to get parts
    parts = [p.strip() for p in address.split(',')]
    
    if len(parts) >= 2:
        # Usually: street, city, [state]
        street = parts[0]
        city = parts[1] if len(parts) > 1 else None
    elif len(parts) == 1:
        # Try to split by last space or common patterns
        # For addresses like "742 King Rd, San Jose CA"
        words = parts[0].split()
        if len(words) >= 3:
            # Try to find city (usually capitalized words at end)
            # Simple heuristic: take last 1-2 capitalized words as city
            street = ' '.join(words[:-2]) if len(words) > 2 else parts[0]
            city = ' '.join(words[-2:]) if len(words) >= 2 else words[-1]
        else:
            street = parts[0]
            city = None
    else:
        street = address
        city = None
    
    # Clean up
    street = street.strip() if street else None
    city = city.strip() if city else None
    
    return (street, city, state, zip_code)


def normalize_date(date_input) -> Optional[datetime.date]:
    """
    Parse date string to date object.
    Handles: "2024-02-01", "2024/02/01", etc.
    """
    if not date_input:
        return None
    
    date_str = str(date_input).strip()
    
    # Try common formats
    formats = ["%Y-%m-%d", "%Y/%m/%d", "%m/%d/%Y", "%d/%m/%Y"]
    
    for fmt in formats:
        try:
            return datetime.strptime(date_str, fmt).date()
        except ValueError:
            continue
    
    return None


def normalize_term_months(term_input) -> Optional[int]:
    """
    Normalize term to integer months.
    """
    if term_input is None:
        return None
    
    try:
        return int(float(str(term_input)))
    except (ValueError, TypeError):
        return None

