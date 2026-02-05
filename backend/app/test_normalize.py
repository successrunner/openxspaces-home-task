"""
Comprehensive test file for normalization logic.
Run with: pytest app/test_normalize.py -v
Or: python3 app/test_normalize.py
"""

import sys
import pytest
from datetime import date
from app.normalize import (
    normalize_size,
    normalize_rent,
    normalize_lease_type,
    parse_address,
    normalize_date,
    normalize_term_months
)


class TestNormalizeSize:
    """Comprehensive tests for size normalization."""
    
    def test_basic_formats(self):
        """Test basic size formats."""
        assert normalize_size("10,000") == 10000
        assert normalize_size(10000) == 10000
        assert normalize_size("12000") == 12000
        assert normalize_size(12000) == 12000
    
    def test_with_suffixes(self):
        """Test sizes with various suffixes."""
        assert normalize_size("15,500 sf") == 15500
        assert normalize_size("10,000 sqft") == 10000
        assert normalize_size("5000 sq. ft.") == 5000
        assert normalize_size("8000 SF") == 8000
    
    def test_edge_cases(self):
        """Test edge cases."""
        assert normalize_size("invalid") is None
        assert normalize_size("") is None
        assert normalize_size(None) is None
        assert normalize_size("0") == 0
        assert normalize_size(0) == 0
    
    def test_whitespace_handling(self):
        """Test handling of whitespace."""
        assert normalize_size(" 10,000 ") == 10000
        assert normalize_size("10 000") == 10000
        assert normalize_size("10,000.5") == 10000  # Should truncate to int
    
    def test_large_numbers(self):
        """Test large numbers."""
        assert normalize_size("1,000,000") == 1000000
        assert normalize_size("500000") == 500000


class TestNormalizeRent:
    """Comprehensive tests for rent normalization."""
    
    def test_per_square_foot_formats(self):
        """Test $/SF formats."""
        assert normalize_rent("$34/SF", 10000) == 34.0
        assert normalize_rent("34/SF", 10000) == 34.0
        assert normalize_rent("$28 / sf", 5000) == 28.0
        assert normalize_rent("$52", 10000) == 52.0
        assert normalize_rent("52", 10000) == 52.0
    
    def test_monthly_rent_conversion(self):
        """Test monthly rent to $/SF conversion."""
        # 45000/month * 12 / 10000 sqft = 54 $/SF
        assert normalize_rent("45000/mo", 10000) == 54.0
        assert normalize_rent("$45,000/mo", 10000) == 54.0
        assert normalize_rent("36000/month", 12000) == 36.0  # 36000 * 12 / 12000
    
    def test_edge_cases(self):
        """Test edge cases."""
        assert normalize_rent("not provided", 10000) is None
        assert normalize_rent("n/a", 10000) is None
        assert normalize_rent("", 10000) is None
        assert normalize_rent(None, 10000) is None
    
    def test_high_value_assumed_monthly(self):
        """Test that high values are assumed to be monthly."""
        # Value > 1000 without /mo should be treated as monthly if size available
        assert normalize_rent("50000", 10000) == 60.0  # 50000 * 12 / 10000
    
    def test_without_size(self):
        """Test rent normalization without size."""
        # Without size, can't convert monthly to $/SF
        assert normalize_rent("45000/mo", None) is None
        # But $/SF format should still work
        assert normalize_rent("$34/SF", None) == 34.0
    
    def test_whitespace_handling(self):
        """Test handling of whitespace."""
        assert normalize_rent(" $ 34 / SF ", 10000) == 34.0
        assert normalize_rent(" 34 ", 10000) == 34.0


class TestNormalizeLeaseType:
    """Comprehensive tests for lease type normalization."""
    
    def test_nnn_variations(self):
        """Test NNN lease type variations."""
        assert normalize_lease_type("triple net") == "NNN"
        assert normalize_lease_type("NNN") == "NNN"
        assert normalize_lease_type("nnn") == "NNN"
        assert normalize_lease_type("TRIPLE NET") == "NNN"
        assert normalize_lease_type("triple-net") == "NNN"
        assert normalize_lease_type("3N") == "NNN"
    
    def test_gross_variations(self):
        """Test GROSS lease type variations."""
        assert normalize_lease_type("gross") == "GROSS"
        assert normalize_lease_type("GROSS") == "GROSS"
        assert normalize_lease_type("Gross Lease") == "GROSS"
        assert normalize_lease_type("FULL SERVICE") == "GROSS"
    
    def test_modified_variations(self):
        """Test MODIFIED lease type variations."""
        assert normalize_lease_type("Modified Gross") == "MODIFIED"
        assert normalize_lease_type("MODIFIED") == "MODIFIED"
        assert normalize_lease_type("mod gross") == "MODIFIED"
        assert normalize_lease_type("modified-gross") == "MODIFIED"
    
    def test_unknown_cases(self):
        """Test unknown lease types."""
        assert normalize_lease_type("unknown") == "UNKNOWN"
        assert normalize_lease_type("") == "UNKNOWN"
        assert normalize_lease_type(None) == "UNKNOWN"
        assert normalize_lease_type("invalid type") == "UNKNOWN"


class TestParseAddress:
    """Comprehensive tests for address parsing."""
    
    def test_standard_format(self):
        """Test standard address format."""
        street, city, state, zip_code = parse_address("1200 NW 7th Ave, Miami, FL 33136")
        assert street == "1200 NW 7th Ave"
        assert city == "Miami"
        assert state == "FL"
        assert zip_code == "33136"
    
    def test_without_zip(self):
        """Test address without zip code."""
        street, city, state, zip_code = parse_address("123 Main St, Austin, TX")
        assert city == "Austin"
        assert state == "TX"
        assert zip_code is None
    
    def test_alternative_format(self):
        """Test alternative address format."""
        street, city, state, zip_code = parse_address("742 King Rd, San Jose CA 95112")
        assert city == "San Jose"
        assert state == "CA"
        assert zip_code == "95112"
    
    def test_edge_cases(self):
        """Test edge cases."""
        street, city, state, zip_code = parse_address("")
        assert street is None or street == ""
        assert city is None
        assert state is None
        
        street, city, state, zip_code = parse_address(None)
        assert street is None
        assert city is None
    
    def test_various_states(self):
        """Test parsing with various states."""
        test_cases = [
            ("123 Main St, New York, NY 10001", "NY"),
            ("456 Oak Ave, Los Angeles, CA 90001", "CA"),
            ("789 Pine St, Chicago, IL 60601", "IL"),
        ]
        for addr, expected_state in test_cases:
            _, _, state, _ = parse_address(addr)
            assert state == expected_state
    
    def test_zip_code_variations(self):
        """Test zip code with and without extension."""
        _, _, _, zip_code = parse_address("123 Main St, City, ST 12345")
        assert zip_code == "12345"
        
        _, _, _, zip_code = parse_address("123 Main St, City, ST 12345-6789")
        assert zip_code == "12345-6789"


class TestNormalizeDate:
    """Comprehensive tests for date normalization."""
    
    def test_iso_format(self):
        """Test ISO date format."""
        assert normalize_date("2024-02-01") == date(2024, 2, 1)
        assert normalize_date("2023-12-25") == date(2023, 12, 25)
    
    def test_slash_format(self):
        """Test slash-separated date format."""
        assert normalize_date("2024/02/01") == date(2024, 2, 1)
        assert normalize_date("02/01/2024") == date(2024, 2, 1)
    
    def test_edge_cases(self):
        """Test edge cases."""
        assert normalize_date("invalid") is None
        assert normalize_date("") is None
        assert normalize_date(None) is None
        assert normalize_date("2024-13-01") is None  # Invalid month
    
    def test_various_formats(self):
        """Test various date formats."""
        assert normalize_date("2024-01-15") == date(2024, 1, 15)
        assert normalize_date("2024/01/15") == date(2024, 1, 15)


class TestNormalizeTermMonths:
    """Comprehensive tests for term normalization."""
    
    def test_integer_input(self):
        """Test integer input."""
        assert normalize_term_months(60) == 60
        assert normalize_term_months(120) == 120
        assert normalize_term_months(0) == 0
    
    def test_string_input(self):
        """Test string input."""
        assert normalize_term_months("60") == 60
        assert normalize_term_months("120") == 120
        assert normalize_term_months("36.5") == 36  # Should truncate
    
    def test_edge_cases(self):
        """Test edge cases."""
        assert normalize_term_months("invalid") is None
        assert normalize_term_months("") is None
        assert normalize_term_months(None) is None
    
    def test_whitespace(self):
        """Test handling of whitespace."""
        assert normalize_term_months(" 60 ") == 60


# Standalone test runner for direct execution
def run_all_tests():
    """Run all tests and print results."""
    print("Running comprehensive normalization tests...\n")
    
    test_classes = [
        TestNormalizeSize,
        TestNormalizeRent,
        TestNormalizeLeaseType,
        TestParseAddress,
        TestNormalizeDate,
        TestNormalizeTermMonths,
    ]
    
    passed = 0
    failed = 0
    
    for test_class in test_classes:
        test_instance = test_class()
        for method_name in dir(test_instance):
            if method_name.startswith("test_"):
                try:
                    method = getattr(test_instance, method_name)
                    method()
                    passed += 1
                    print(f"✓ {test_class.__name__}.{method_name}")
                except AssertionError as e:
                    failed += 1
                    print(f"✗ {test_class.__name__}.{method_name}: {e}")
                except Exception as e:
                    failed += 1
                    print(f"✗ {test_class.__name__}.{method_name}: Unexpected error: {e}")
    
    print(f"\n{'='*50}")
    print(f"Tests passed: {passed}")
    if failed > 0:
        print(f"Tests failed: {failed}")
        sys.exit(1)
    else:
        print("✅ All tests passed!")
        sys.exit(0)


if __name__ == "__main__":
    print("Running normalization tests...\n")
    try:
        test_normalize_size()
        test_normalize_rent()
        test_normalize_lease_type()
        test_parse_address()
        test_normalize_date()
        test_normalize_term_months()
        print("\n✅ All tests passed!")
        sys.exit(0)
    except AssertionError as e:
        print(f"\n❌ Test failed: {e}")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ Unexpected error: {e}")
        sys.exit(1)

