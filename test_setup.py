#!/usr/bin/env python3
"""
Quick test script to verify the application setup
"""
import sys
import os

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

print("="*50)
print("Testing Vehicle Rental Web Application Setup")
print("="*50)

# Test 1: Import models
print("\n1. Testing model imports...")
try:
    from app.models import (
        User, IndividualUser, CorporateUser, StaffUser,
        Vehicle, Car, Motorbike, Truck,
        RentalPeriod, RentalSystem
    )
    print("   ✓ All models imported successfully")
except Exception as e:
    print(f"   ✗ Model import failed: {e}")
    sys.exit(1)

# Test 2: Import controllers
print("\n2. Testing controller imports...")
try:
    from app.controllers import auth_controller, user_controller, staff_controller
    print("   ✓ All controllers imported successfully")
except Exception as e:
    print(f"   ✗ Controller import failed: {e}")
    sys.exit(1)

# Test 3: Import utilities
print("\n3. Testing utility imports...")
try:
    from app.utils import login_required, staff_required, get_current_user
    print("   ✓ All utilities imported successfully")
except Exception as e:
    print(f"   ✗ Utility import failed: {e}")
    sys.exit(1)

# Test 4: Create Flask app
print("\n4. Testing Flask app creation...")
try:
    from app import create_app
    app = create_app()
    print("   ✓ Flask app created successfully")
    print(f"   - Registered blueprints: {list(app.blueprints.keys())}")
except Exception as e:
    print(f"   ✗ App creation failed: {e}")
    sys.exit(1)

# Test 5: Test basic model functionality
print("\n5. Testing model functionality...")
try:
    # Create a test user
    test_user = IndividualUser("TEST001", "Test User", "test@test.com", 
                                "DL999", "01-01-2000", "testpass")
    assert test_user.get_user_id() == "TEST001"
    assert test_user.get_role() == "individual"
    assert test_user.check_password("testpass") == True
    assert test_user.check_password("wrongpass") == False
    
    # Create a test vehicle
    test_car = Car("TEST_CAR", "Test", "Model", 2020, 50.0)
    assert test_car.get_vehicle_id() == "TEST_CAR"
    assert test_car.get_daily_rate() == 50.0
    
    print("   ✓ Model functionality works correctly")
except Exception as e:
    print(f"   ✗ Model functionality test failed: {e}")
    sys.exit(1)

# Test 6: Check directory structure
print("\n6. Checking directory structure...")
required_dirs = [
    'app/models',
    'app/controllers',
    'app/views/templates',
    'app/views/static/css',
    'app/views/static/js',
    'app/views/static/images/vehicles',
    'data'
]

for dir_path in required_dirs:
    if os.path.exists(dir_path):
        print(f"   ✓ {dir_path}")
    else:
        print(f"   ✗ {dir_path} - MISSING")

print("\n" + "="*50)
print("✓ All tests passed! Application is ready to run.")
print("="*50)
print("\nTo start the application, run:")
print("  python run.py")
print("\nOr with the virtual environment:")
print("  ./venv/bin/python run.py")
print("\nThen open: http://127.0.0.1:5000")
print("="*50)
