#!/bin/bash

# Test runner script for backend
# Usage: ./run_tests.sh [test_file]

echo "Running backend tests..."
echo "======================"

# Check if pytest is installed
if ! command -v pytest &> /dev/null; then
    echo "pytest not found. Installing test dependencies..."
    pip install -r requirements.txt
fi

# Run specific test file or all tests
if [ -z "$1" ]; then
    echo "Running all tests..."
    pytest app/ -v --tb=short
else
    echo "Running tests in $1..."
    pytest "$1" -v --tb=short
fi

echo ""
echo "Tests completed!"

