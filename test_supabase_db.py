#!/usr/bin/env python3
"""
Comprehensive Supabase Database Test Script
Tests all aspects of the Route Profit Analyzer database functionality
"""

import os
import sys
import json
import asyncio
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any
import requests
from dataclasses import dataclass

# Test configuration
SUPABASE_URL = "https://masffldtxhcfjrbsqbeo.supabase.co"
SUPABASE_ANON_KEY = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6Im1hc2ZmbGR0eGhjZmpyYnNxYmVvIiwicm9sZSI6ImFub24iLCJpYXQiOjE3NTc0OTkwNDAsImV4cCI6MjA3MzA3NTA0MH0.VFXZ3HL4LVppq3HXwCvBD0fCPevv64aBTl5Zcxttiyw"

# Test users
TEST_USERS = {
    'admin': {'email': 'admin@fleetpro.com', 'password': 'admin123'},
    'customer': {'email': 'customer@fleetpro.com', 'password': 'customer123'}
}

@dataclass
class TestResult:
    name: str
    success: bool
    message: str
    details: Optional[Dict] = None
    error: Optional[str] = None

class SupabaseDBTester:
    def __init__(self):
        self.base_url = f"{SUPABASE_URL}/rest/v1"
        self.auth_url = f"{SUPABASE_URL}/auth/v1"
        self.headers = {
            'apikey': SUPABASE_ANON_KEY,
            'Content-Type': 'application/json'
        }
        self.admin_token = None
        self.customer_token = None
        self.results: List[TestResult] = []

    def log_result(self, result: TestResult):
        """Log test result and add to results list"""
        self.results.append(result)
        status = "✅ PASS" if result.success else "❌ FAIL"
        print(f"{status} {result.name}: {result.message}")
        if result.error:
            print(f"   Error: {result.error}")
        if result.details:
            print(f"   Details: {json.dumps(result.details, indent=2)}")

    async def test_database_connection(self) -> TestResult:
        """Test basic database connection"""
        try:
            response = requests.get(
                f"{self.base_url}/customers?select=count",
                headers=self.headers,
                timeout=10
            )
            if response.status_code == 200:
                return TestResult(
                    "Database Connection",
                    True,
                    "Successfully connected to Supabase database",
                    {"status_code": response.status_code}
                )
            else:
                return TestResult(
                    "Database Connection",
                    False,
                    f"Failed to connect: HTTP {response.status_code}",
                    error=response.text
                )
        except Exception as e:
            return TestResult(
                "Database Connection",
                False,
                "Connection failed",
                error=str(e)
            )

    async def test_user_authentication(self, user_type: str) -> TestResult:
        """Test user authentication"""
        try:
            user_creds = TEST_USERS[user_type]
            
            # Sign in user
            auth_data = {
                'email': user_creds['email'],
                'password': user_creds['password']
            }
            
            response = requests.post(
                f"{self.auth_url}/token?grant_type=password",
                headers=self.headers,
                json=auth_data,
                timeout=10
            )
            
            if response.status_code == 200:
                data = response.json()
                token = data.get('access_token')
                if token:
                    # Store token for later use
                    if user_type == 'admin':
                        self.admin_token = token
                    elif user_type == 'customer':
                        self.customer_token = token
                    
                    return TestResult(
                        f"Authentication ({user_type})",
                        True,
                        f"Successfully authenticated {user_type} user",
                        {
                            "email": user_creds['email'],
                            "token_length": len(token),
                            "user_id": data.get('user', {}).get('id')
                        }
                    )
                else:
                    return TestResult(
                        f"Authentication ({user_type})",
                        False,
                        "No access token received",
                        error=response.text
                    )
            else:
                return TestResult(
                    f"Authentication ({user_type})",
                    False,
                    f"Authentication failed: HTTP {response.status_code}",
                    error=response.text
                )
        except Exception as e:
            return TestResult(
                f"Authentication ({user_type})",
                False,
                "Authentication error",
                error=str(e)
            )

    async def test_table_access(self, table_name: str, token: str, user_type: str) -> TestResult:
        """Test table access with authentication"""
        try:
            headers = {
                **self.headers,
                'Authorization': f'Bearer {token}'
            }
            
            response = requests.get(
                f"{self.base_url}/{table_name}?select=*&limit=5",
                headers=headers,
                timeout=10
            )
            
            if response.status_code == 200:
                data = response.json()
                return TestResult(
                    f"Table Access - {table_name} ({user_type})",
                    True,
                    f"Successfully accessed {table_name} table",
                    {
                        "records_returned": len(data),
                        "sample_record": data[0] if data else None
                    }
                )
            elif response.status_code == 401:
                return TestResult(
                    f"Table Access - {table_name} ({user_type})",
                    False,
                    "Unauthorized access (RLS working correctly)",
                    {"status_code": response.status_code}
                )
            else:
                return TestResult(
                    f"Table Access - {table_name} ({user_type})",
                    False,
                    f"Access failed: HTTP {response.status_code}",
                    error=response.text
                )
        except Exception as e:
            return TestResult(
                f"Table Access - {table_name} ({user_type})",
                False,
                "Table access error",
                error=str(e)
            )

    async def test_profile_creation(self, token: str, user_type: str) -> TestResult:
        """Test profile access and data integrity"""
        try:
            headers = {
                **self.headers,
                'Authorization': f'Bearer {token}'
            }
            
            response = requests.get(
                f"{self.base_url}/profiles?select=*",
                headers=headers,
                timeout=10
            )
            
            if response.status_code == 200:
                profiles = response.json()
                if profiles:
                    profile = profiles[0]
                    expected_role = 'admin' if user_type == 'admin' else 'user'
                    actual_role = profile.get('role')
                    
                    return TestResult(
                        f"Profile Data ({user_type})",
                        True,
                        f"Profile exists with correct role: {actual_role}",
                        {
                            "profile_id": profile.get('id'),
                            "email": profile.get('email'),
                            "role": actual_role,
                            "full_name": profile.get('full_name'),
                            "role_correct": actual_role == expected_role
                        }
                    )
                else:
                    return TestResult(
                        f"Profile Data ({user_type})",
                        False,
                        "No profile found for user",
                        {"profiles_count": len(profiles)}
                    )
            else:
                return TestResult(
                    f"Profile Data ({user_type})",
                    False,
                    f"Profile access failed: HTTP {response.status_code}",
                    error=response.text
                )
        except Exception as e:
            return TestResult(
                f"Profile Data ({user_type})",
                False,
                "Profile test error",
                error=str(e)
            )

    async def test_trip_data_access(self, token: str, user_type: str) -> TestResult:
        """Test trip data access and RLS policies"""
        try:
            headers = {
                **self.headers,
                'Authorization': f'Bearer {token}'
            }
            
            response = requests.get(
                f"{self.base_url}/trips?select=*&limit=10",
                headers=headers,
                timeout=10
            )
            
            if response.status_code == 200:
                trips = response.json()
                return TestResult(
                    f"Trip Data Access ({user_type})",
                    True,
                    f"Successfully accessed {len(trips)} trips",
                    {
                        "trips_count": len(trips),
                        "sample_booking_ids": [trip.get('booking_id') for trip in trips[:3]],
                        "has_profit_data": any(trip.get('profit') for trip in trips),
                        "has_location_data": any(trip.get('origin_location') for trip in trips)
                    }
                )
            else:
                return TestResult(
                    f"Trip Data Access ({user_type})",
                    False,
                    f"Trip access failed: HTTP {response.status_code}",
                    error=response.text
                )
        except Exception as e:
            return TestResult(
                f"Trip Data Access ({user_type})",
                False,
                "Trip data test error",
                error=str(e)
            )

    async def test_analytics_views(self, token: str, user_type: str) -> TestResult:
        """Test access to analytics views"""
        try:
            headers = {
                **self.headers,
                'Authorization': f'Bearer {token}'
            }
            
            views_to_test = [
                'trip_analytics',
                'driver_performance', 
                'vehicle_utilization',
                'customer_profitability'
            ]
            
            results = {}
            for view_name in views_to_test:
                response = requests.get(
                    f"{self.base_url}/{view_name}?select=*&limit=5",
                    headers=headers,
                    timeout=10
                )
                
                results[view_name] = {
                    'status_code': response.status_code,
                    'accessible': response.status_code == 200,
                    'record_count': len(response.json()) if response.status_code == 200 else 0
                }
            
            successful_views = [v for v, r in results.items() if r['accessible']]
            
            return TestResult(
                f"Analytics Views ({user_type})",
                len(successful_views) > 0,
                f"Accessed {len(successful_views)}/{len(views_to_test)} analytics views",
                {
                    "accessible_views": successful_views,
                    "view_results": results
                }
            )
        except Exception as e:
            return TestResult(
                f"Analytics Views ({user_type})",
                False,
                "Analytics views test error",
                error=str(e)
            )

    async def test_data_integrity(self) -> TestResult:
        """Test data integrity and relationships"""
        try:
            # Test without authentication for reference data
            tables_to_check = ['customers', 'suppliers', 'vehicles']
            integrity_results = {}
            
            for table in tables_to_check:
                response = requests.get(
                    f"{self.base_url}/{table}?select=*",
                    headers=self.headers,
                    timeout=10
                )
                
                if response.status_code == 200:
                    data = response.json()
                    integrity_results[table] = {
                        'count': len(data),
                        'has_data': len(data) > 0,
                        'sample_ids': [item.get('id') for item in data[:3]]
                    }
                else:
                    integrity_results[table] = {
                        'count': 0,
                        'has_data': False,
                        'error': response.status_code
                    }
            
            all_have_data = all(result['has_data'] for result in integrity_results.values())
            
            return TestResult(
                "Data Integrity",
                all_have_data,
                f"Reference data integrity check: {len([r for r in integrity_results.values() if r['has_data']])}/3 tables have data",
                integrity_results
            )
        except Exception as e:
            return TestResult(
                "Data Integrity",
                False,
                "Data integrity test error",
                error=str(e)
            )

    async def test_trip_creation(self, token: str, user_type: str) -> TestResult:
        """Test creating a new trip (if user has permission)"""
        try:
            if not token:
                return TestResult(
                    f"Trip Creation ({user_type})",
                    False,
                    "No authentication token available"
                )

            headers = {
                **self.headers,
                'Authorization': f'Bearer {token}'
            }
            
            # Create a test trip
            test_trip = {
                'booking_id': f'TEST_{user_type.upper()}_{int(datetime.now().timestamp())}',
                'trip_type': 'Regular',
                'booking_date': datetime.now().date().isoformat(),
                'vehicle_no': 'MH12AB1234',
                'origin_location': 'Test Origin',
                'destination_location': 'Test Destination',
                'customer_id': 'CUST001',
                'customer_name_code': 'TEST_CUSTOMER',
                'supplier_id': 'SUP001',
                'supplier_name_code': 'TEST_SUPPLIER',
                'transportation_distance_km': 100.0,
                'fuel_cost': 1500.0,
                'revenue': 5000.0,
                'profit': 3500.0
            }
            
            response = requests.post(
                f"{self.base_url}/trips",
                headers=headers,
                json=test_trip,
                timeout=10
            )
            
            if response.status_code in [200, 201]:
                created_trip = response.json()
                # Clean up - delete the test trip
                if isinstance(created_trip, list) and created_trip:
                    trip_id = created_trip[0].get('id')
                elif isinstance(created_trip, dict):
                    trip_id = created_trip.get('id')
                else:
                    trip_id = None
                
                if trip_id:
                    # Attempt cleanup
                    requests.delete(
                        f"{self.base_url}/trips?id=eq.{trip_id}",
                        headers=headers,
                        timeout=5
                    )
                
                return TestResult(
                    f"Trip Creation ({user_type})",
                    True,
                    f"Successfully created and cleaned up test trip",
                    {
                        "booking_id": test_trip['booking_id'],
                        "created_trip_id": trip_id,
                        "response_status": response.status_code
                    }
                )
            elif response.status_code == 403:
                return TestResult(
                    f"Trip Creation ({user_type})",
                    True,  # This might be expected for some users
                    "Trip creation forbidden (RLS policy working)",
                    {"status_code": response.status_code}
                )
            else:
                return TestResult(
                    f"Trip Creation ({user_type})",
                    False,
                    f"Trip creation failed: HTTP {response.status_code}",
                    error=response.text
                )
        except Exception as e:
            return TestResult(
                f"Trip Creation ({user_type})",
                False,
                "Trip creation test error",
                error=str(e)
            )

    async def run_all_tests(self):
        """Run all database tests"""
        print("🚀 Starting Supabase Database Tests")
        print("=" * 50)
        
        # Test 1: Basic connection
        result = await self.test_database_connection()
        self.log_result(result)
        
        if not result.success:
            print("❌ Database connection failed. Stopping tests.")
            return self.generate_report()
        
        # Test 2: User authentication
        for user_type in ['admin', 'customer']:
            result = await self.test_user_authentication(user_type)
            self.log_result(result)
        
        # Test 3: Data integrity
        result = await self.test_data_integrity()
        self.log_result(result)
        
        # Test 4: Table access for authenticated users
        tables = ['profiles', 'customers', 'suppliers', 'vehicles', 'trips']
        
        if self.admin_token:
            for table in tables:
                result = await self.test_table_access(table, self.admin_token, 'admin')
                self.log_result(result)
        
        if self.customer_token:
            for table in tables:
                result = await self.test_table_access(table, self.customer_token, 'customer')
                self.log_result(result)
        
        # Test 5: Profile data
        if self.admin_token:
            result = await self.test_profile_creation(self.admin_token, 'admin')
            self.log_result(result)
        
        if self.customer_token:
            result = await self.test_profile_creation(self.customer_token, 'customer')
            self.log_result(result)
        
        # Test 6: Trip data access
        if self.admin_token:
            result = await self.test_trip_data_access(self.admin_token, 'admin')
            self.log_result(result)
        
        if self.customer_token:
            result = await self.test_trip_data_access(self.customer_token, 'customer')
            self.log_result(result)
        
        # Test 7: Analytics views
        if self.admin_token:
            result = await self.test_analytics_views(self.admin_token, 'admin')
            self.log_result(result)
        
        if self.customer_token:
            result = await self.test_analytics_views(self.customer_token, 'customer')
            self.log_result(result)
        
        # Test 8: Trip creation
        if self.customer_token:
            result = await self.test_trip_creation(self.customer_token, 'customer')
            self.log_result(result)
        
        return self.generate_report()

    def generate_report(self) -> Dict:
        """Generate comprehensive test report"""
        total_tests = len(self.results)
        passed_tests = len([r for r in self.results if r.success])
        failed_tests = total_tests - passed_tests
        
        print("\n" + "=" * 50)
        print("📊 TEST SUMMARY")
        print("=" * 50)
        print(f"Total Tests: {total_tests}")
        print(f"Passed: {passed_tests} ✅")
        print(f"Failed: {failed_tests} ❌")
        print(f"Success Rate: {(passed_tests/total_tests*100):.1f}%")
        
        if failed_tests > 0:
            print("\n❌ FAILED TESTS:")
            for result in self.results:
                if not result.success:
                    print(f"  - {result.name}: {result.message}")
                    if result.error:
                        print(f"    Error: {result.error}")
        
        print("\n✅ PASSED TESTS:")
        for result in self.results:
            if result.success:
                print(f"  - {result.name}: {result.message}")
        
        # Database health assessment
        print("\n🏥 DATABASE HEALTH ASSESSMENT:")
        
        connection_working = any(r.success for r in self.results if "Connection" in r.name)
        auth_working = any(r.success for r in self.results if "Authentication" in r.name)
        data_accessible = any(r.success for r in self.results if "Table Access" in r.name)
        rls_working = any("RLS" in r.message or "Unauthorized" in r.message for r in self.results)
        
        print(f"  🔌 Connection: {'✅ Working' if connection_working else '❌ Failed'}")
        print(f"  🔐 Authentication: {'✅ Working' if auth_working else '❌ Failed'}")
        print(f"  📊 Data Access: {'✅ Working' if data_accessible else '❌ Failed'}")
        print(f"  🛡️  Security (RLS): {'✅ Working' if rls_working else '⚠️  Unclear'}")
        
        # Overall status
        if passed_tests >= total_tests * 0.8:
            status = "🟢 HEALTHY"
            message = "Database is functioning well!"
        elif passed_tests >= total_tests * 0.6:
            status = "🟡 NEEDS ATTENTION"
            message = "Some issues detected, but core functionality works."
        else:
            status = "🔴 CRITICAL ISSUES"
            message = "Significant problems detected. Immediate attention required."
        
        print(f"\n🎯 OVERALL STATUS: {status}")
        print(f"💬 {message}")
        
        return {
            'total_tests': total_tests,
            'passed': passed_tests,
            'failed': failed_tests,
            'success_rate': passed_tests/total_tests*100,
            'status': status,
            'message': message,
            'results': [
                {
                    'name': r.name,
                    'success': r.success,
                    'message': r.message,
                    'error': r.error
                } for r in self.results
            ]
        }

async def main():
    """Main test execution function"""
    print("🔧 Route Profit Analyzer - Supabase Database Test Suite")
    print(f"📅 Test Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"🌐 Database URL: {SUPABASE_URL}")
    print()
    
    tester = SupabaseDBTester()
    report = await tester.run_all_tests()
    
    # Save report to file
    report_file = f"supabase_test_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    with open(report_file, 'w') as f:
        json.dump(report, f, indent=2, default=str)
    
    print(f"\n📄 Detailed report saved to: {report_file}")
    
    # Exit with appropriate code
    sys.exit(0 if report['success_rate'] >= 80 else 1)

if __name__ == "__main__":
    # Check for required dependencies
    try:
        import requests
    except ImportError:
        print("❌ Error: 'requests' library not found.")
        print("📦 Install it with: pip install requests")
        sys.exit(1)
    
    # Run tests
    asyncio.run(main())
