#!/usr/bin/env python3
"""
Comprehensive Super Admin CRUD Test Suite
Tests all CRUD operations including bulk upload functionality
"""

import requests
import json
import sys
import csv
import io
from datetime import datetime

# Configuration
BASE_URL = "http://localhost:8001"
SUPERADMIN_EMAIL = "admin@marketmindai.com"
SUPERADMIN_PASSWORD = "admin123"

class Colors:
    GREEN = '\033[92m'
    RED = '\033[91m'
    YELLOW = '\033[93m'
    BLUE = '\033[94m'
    END = '\033[0m'
    BOLD = '\033[1m'

def print_header(text):
    print(f"\n{Colors.BOLD}{Colors.BLUE}{'='*60}{Colors.END}")
    print(f"{Colors.BOLD}{Colors.BLUE}{text.center(60)}{Colors.END}")
    print(f"{Colors.BOLD}{Colors.BLUE}{'='*60}{Colors.END}\n")

def print_success(text):
    print(f"{Colors.GREEN}✅ {text}{Colors.END}")

def print_error(text):
    print(f"{Colors.RED}❌ {text}{Colors.END}")

def print_info(text):
    print(f"{Colors.YELLOW}ℹ️  {text}{Colors.END}")

def login_superadmin():
    """Login and get authentication token"""
    print_info("Logging in as Super Admin...")
    
    response = requests.post(
        f"{BASE_URL}/api/auth/login",
        json={
            "email": SUPERADMIN_EMAIL,
            "password": SUPERADMIN_PASSWORD
        }
    )
    
    if response.status_code == 200:
        data = response.json()
        token = data.get("access_token")
        print_success(f"Login successful! Token: {token[:20]}...")
        return token
    else:
        print_error(f"Login failed: {response.status_code} - {response.text}")
        sys.exit(1)

def get_headers(token):
    """Get request headers with auth token"""
    return {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json"
    }

def test_tools_crud(token):
    """Test Tools CRUD operations"""
    print_header("TESTING TOOLS CRUD OPERATIONS")
    headers = get_headers(token)
    test_results = []
    
    # 1. Test GET all tools
    print_info("Test 1: GET /api/superadmin/tools")
    response = requests.get(f"{BASE_URL}/api/superadmin/tools", headers=headers)
    if response.status_code == 200:
        tools = response.json()
        print_success(f"GET Tools - SUCCESS (Found {len(tools)} tools)")
        test_results.append(("GET Tools", True))
    else:
        print_error(f"GET Tools - FAILED: {response.status_code}")
        test_results.append(("GET Tools", False))
    
    # 2. Test CREATE tool
    print_info("Test 2: POST /api/superadmin/tools (Create)")
    test_tool_data = {
        "name": f"Test Tool {datetime.now().strftime('%Y%m%d%H%M%S')}",
        "description": "This is a test tool created by automated test",
        "short_description": "Test tool for CRUD testing",
        "url": "https://test-tool.example.com",
        "pricing_type": "free",
        "is_active": True,
        "is_featured": False,
        "category_ids": []
    }
    
    response = requests.post(
        f"{BASE_URL}/api/superadmin/tools",
        headers=headers,
        json=test_tool_data
    )
    
    if response.status_code == 200:
        result = response.json()
        tool_id = result.get("tool_id")
        print_success(f"CREATE Tool - SUCCESS (ID: {tool_id})")
        test_results.append(("CREATE Tool", True))
        
        # 3. Test UPDATE tool
        print_info(f"Test 3: PUT /api/superadmin/tools/{tool_id} (Update)")
        update_data = {
            "description": "Updated description for test tool",
            "is_featured": True
        }
        
        response = requests.put(
            f"{BASE_URL}/api/superadmin/tools/{tool_id}",
            headers=headers,
            json=update_data
        )
        
        if response.status_code == 200:
            print_success("UPDATE Tool - SUCCESS")
            test_results.append(("UPDATE Tool", True))
        else:
            print_error(f"UPDATE Tool - FAILED: {response.status_code}")
            test_results.append(("UPDATE Tool", False))
        
        # 4. Test DELETE tool
        print_info(f"Test 4: DELETE /api/superadmin/tools/{tool_id}")
        response = requests.delete(
            f"{BASE_URL}/api/superadmin/tools/{tool_id}",
            headers=headers
        )
        
        if response.status_code == 200:
            print_success("DELETE Tool - SUCCESS")
            test_results.append(("DELETE Tool", True))
        else:
            print_error(f"DELETE Tool - FAILED: {response.status_code}")
            test_results.append(("DELETE Tool", False))
    else:
        print_error(f"CREATE Tool - FAILED: {response.status_code}")
        test_results.append(("CREATE Tool", False))
        test_results.append(("UPDATE Tool", False))
        test_results.append(("DELETE Tool", False))
    
    return test_results

def test_bulk_upload(token):
    """Test Bulk Upload Tools functionality"""
    print_header("TESTING BULK UPLOAD TOOLS")
    headers = {
        "Authorization": f"Bearer {token}"
    }
    test_results = []
    
    # 1. Test GET CSV Template
    print_info("Test 1: GET /api/superadmin/tools/csv-template")
    response = requests.get(
        f"{BASE_URL}/api/superadmin/tools/csv-template",
        headers=headers
    )
    
    if response.status_code == 200:
        template = response.json()
        print_success("GET CSV Template - SUCCESS")
        print_info(f"Template headers: {template.get('headers')}")
        test_results.append(("GET CSV Template", True))
    else:
        print_error(f"GET CSV Template - FAILED: {response.status_code}")
        test_results.append(("GET CSV Template", False))
        return test_results
    
    # 2. Create test CSV file
    print_info("Test 2: Creating test CSV file")
    csv_data = io.StringIO()
    csv_writer = csv.writer(csv_data)
    
    # Write headers
    headers_list = [
        "name", "description", "short_description", "url", "logo_url",
        "pricing_type", "features", "pros", "cons", "is_active"
    ]
    csv_writer.writerow(headers_list)
    
    # Write test data rows
    timestamp = datetime.now().strftime('%Y%m%d%H%M%S')
    test_tools = [
        [
            f"Bulk Test Tool 1 {timestamp}",
            "Description for bulk test tool 1",
            "Short desc 1",
            "https://bulktest1.example.com",
            "https://example.com/logo1.png",
            "free",
            "Feature A;Feature B;Feature C",
            "Pro 1;Pro 2",
            "Con 1",
            "true"
        ],
        [
            f"Bulk Test Tool 2 {timestamp}",
            "Description for bulk test tool 2",
            "Short desc 2",
            "https://bulktest2.example.com",
            "https://example.com/logo2.png",
            "freemium",
            "Feature X;Feature Y",
            "Pro A;Pro B;Pro C",
            "Con A;Con B",
            "true"
        ]
    ]
    
    for tool in test_tools:
        csv_writer.writerow(tool)
    
    csv_content = csv_data.getvalue()
    print_success("Test CSV file created with 2 tools")
    
    # 3. Test Bulk Upload
    print_info("Test 3: POST /api/superadmin/tools/bulk-upload")
    
    files = {
        'file': ('test_tools.csv', csv_content, 'text/csv')
    }
    
    response = requests.post(
        f"{BASE_URL}/api/superadmin/tools/bulk-upload",
        headers={"Authorization": f"Bearer {token}"},
        files=files
    )
    
    if response.status_code == 200:
        result = response.json()
        print_success("Bulk Upload - SUCCESS")
        print_info(f"Message: {result.get('message')}")
        print_info(f"Created tools: {result.get('created_tools')}")
        if result.get('errors'):
            print_error(f"Errors: {result.get('errors')}")
        test_results.append(("Bulk Upload", True))
    else:
        print_error(f"Bulk Upload - FAILED: {response.status_code}")
        print_error(f"Response: {response.text}")
        test_results.append(("Bulk Upload", False))
    
    return test_results

def test_categories_crud(token):
    """Test Categories CRUD operations"""
    print_header("TESTING CATEGORIES CRUD")
    headers = get_headers(token)
    test_results = []
    
    # Test GET categories
    print_info("Test: GET /api/superadmin/categories")
    response = requests.get(f"{BASE_URL}/api/superadmin/categories", headers=headers)
    
    if response.status_code == 200:
        categories = response.json()
        print_success(f"GET Categories - SUCCESS (Found {len(categories)} categories)")
        test_results.append(("GET Categories", True))
    else:
        print_error(f"GET Categories - FAILED: {response.status_code}")
        test_results.append(("GET Categories", False))
    
    return test_results

def test_users_crud(token):
    """Test Users CRUD operations"""
    print_header("TESTING USERS CRUD")
    headers = get_headers(token)
    test_results = []
    
    # Test GET users
    print_info("Test: GET /api/superadmin/users")
    response = requests.get(f"{BASE_URL}/api/superadmin/users", headers=headers)
    
    if response.status_code == 200:
        users = response.json()
        print_success(f"GET Users - SUCCESS (Found {len(users)} users)")
        test_results.append(("GET Users", True))
    else:
        print_error(f"GET Users - FAILED: {response.status_code}")
        test_results.append(("GET Users", False))
    
    return test_results

def print_summary(all_results):
    """Print test summary"""
    print_header("TEST SUMMARY")
    
    total_tests = len(all_results)
    passed_tests = sum(1 for _, result in all_results if result)
    failed_tests = total_tests - passed_tests
    
    print(f"Total Tests: {total_tests}")
    print_success(f"Passed: {passed_tests}")
    if failed_tests > 0:
        print_error(f"Failed: {failed_tests}")
    else:
        print_success(f"Failed: {failed_tests}")
    
    print("\nDetailed Results:")
    for test_name, result in all_results:
        if result:
            print_success(f"{test_name}")
        else:
            print_error(f"{test_name}")
    
    success_rate = (passed_tests / total_tests * 100) if total_tests > 0 else 0
    print(f"\n{Colors.BOLD}Success Rate: {success_rate:.1f}%{Colors.END}\n")
    
    return failed_tests == 0

def main():
    """Main test execution"""
    print_header("SUPER ADMIN CRUD & BULK UPLOAD TEST SUITE")
    print_info(f"Target: {BASE_URL}")
    print_info(f"Testing as: {SUPERADMIN_EMAIL}")
    
    try:
        # Login
        token = login_superadmin()
        
        all_results = []
        
        # Run all tests
        all_results.extend(test_tools_crud(token))
        all_results.extend(test_bulk_upload(token))
        all_results.extend(test_categories_crud(token))
        all_results.extend(test_users_crud(token))
        
        # Print summary
        success = print_summary(all_results)
        
        if success:
            print(f"\n{Colors.BOLD}{Colors.GREEN}🎉 ALL TESTS PASSED! 🎉{Colors.END}\n")
            sys.exit(0)
        else:
            print(f"\n{Colors.BOLD}{Colors.RED}⚠️  SOME TESTS FAILED ⚠️{Colors.END}\n")
            sys.exit(1)
    
    except Exception as e:
        print_error(f"Test suite failed with error: {str(e)}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

if __name__ == "__main__":
    main()
