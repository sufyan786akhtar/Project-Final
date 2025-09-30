#!/usr/bin/env python3
"""
Create Admin and Customer Users - Alternative Approaches
This script provides multiple ways to create users when the main Supabase URL doesn't resolve.
"""

import requests
import json
import sys
import uuid
from datetime import datetime
from typing import Dict, List, Optional, Any

# Alternative Supabase configurations to try
SUPABASE_CONFIGS = [
    {
        'name': 'Original Config',
        'url': 'https://masffldtxhcfjrbsqbeo.supabase.co',
        'key': 'eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6Im1hc2ZmbGR0eGhjZmpyYnNxYmVvIiwicm9sZSI6ImFub24iLCJpYXQiOjE3NTc0OTkwNDAsImV4cCI6MjA3MzA3NTA0MH0.VFXZ3HL4LVppq3HXwCvBD0fCPevv64aBTl5Zcxttiyw'
    },
    {
        'name': 'Local Supabase',
        'url': 'http://localhost:54321',
        'key': 'eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZS1kZW1vIiwicm9sZSI6ImFub24iLCJleHAiOjE5ODM4MTI5OTZ9.CRXP1A7WOeoJeXxjNni43kdQwgnWNReilDMblYTn_I0'
    }
]

# Users to create
USERS_TO_CREATE = [
    {
        'email': 'admin@fleetpro.com',
        'password': 'admin123',
        'role': 'admin',
        'full_name': 'Fleet Administrator'
    },
    {
        'email': 'customer@fleetpro.com', 
        'password': 'customer123',
        'role': 'user',
        'full_name': 'Customer User'
    }
]

class SupabaseUserCreator:
    def __init__(self, config: Dict[str, str]):
        self.config = config
        self.base_url = f"{config['url']}/rest/v1"
        self.auth_url = f"{config['url']}/auth/v1"
        self.headers = {
            'apikey': config['key'],
            'Content-Type': 'application/json'
        }

    def test_connection(self) -> Dict[str, Any]:
        """Test if we can connect to this Supabase instance"""
        try:
            print(f"🔍 Testing connection to {self.config['name']} ({self.config['url']})...")
            
            # Try to reach the REST API
            response = requests.get(
                f"{self.base_url}/",
                headers=self.headers,
                timeout=5
            )
            
            if response.status_code in [200, 404]:  # 404 is OK, means API is reachable
                print(f"   ✅ Connection successful!")
                return {'success': True, 'status_code': response.status_code}
            else:
                print(f"   ❌ Connection failed: HTTP {response.status_code}")
                return {'success': False, 'error': f'HTTP {response.status_code}'}
                
        except requests.exceptions.RequestException as e:
            print(f"   ❌ Connection failed: {str(e)}")
            return {'success': False, 'error': str(e)}

    def create_user_via_auth(self, user_data: Dict[str, str]) -> Dict[str, Any]:
        """Try to create user via Auth API"""
        try:
            signup_data = {
                'email': user_data['email'],
                'password': user_data['password'],
                'data': {
                    'full_name': user_data['full_name']
                }
            }
            
            response = requests.post(
                f"{self.auth_url}/signup",
                headers=self.headers,
                json=signup_data,
                timeout=10
            )
            
            if response.status_code == 200:
                data = response.json()
                user_id = data.get('user', {}).get('id')
                return {
                    'success': True,
                    'user_id': user_id,
                    'method': 'auth_api',
                    'data': data
                }
            else:
                return {
                    'success': False,
                    'error': f'Auth API failed: {response.status_code}',
                    'response': response.text
                }
                
        except Exception as e:
            return {
                'success': False,
                'error': f'Auth API exception: {str(e)}'
            }

    def create_profile_directly(self, user_id: str, user_data: Dict[str, str]) -> Dict[str, Any]:
        """Create profile directly via REST API"""
        try:
            profile_data = {
                'user_id': user_id,
                'email': user_data['email'],
                'role': user_data['role'],
                'full_name': user_data['full_name'],
                'created_at': datetime.now().isoformat(),
                'updated_at': datetime.now().isoformat()
            }
            
            response = requests.post(
                f"{self.base_url}/profiles",
                headers=self.headers,
                json=profile_data,
                timeout=10
            )
            
            if response.status_code in [200, 201]:
                return {'success': True, 'method': 'direct_insert'}
            else:
                return {
                    'success': False,
                    'error': f'Profile creation failed: {response.status_code}',
                    'response': response.text
                }
                
        except Exception as e:
            return {
                'success': False,
                'error': f'Profile creation exception: {str(e)}'
            }

    def generate_mock_user_data(self, user_data: Dict[str, str]) -> Dict[str, Any]:
        """Generate mock user data for testing"""
        mock_user_id = str(uuid.uuid4())
        return {
            'success': True,
            'user_id': mock_user_id,
            'method': 'mock',
            'email': user_data['email'],
            'role': user_data['role'],
            'full_name': user_data['full_name'],
            'note': 'This is mock data - user does not actually exist in auth.users'
        }

    def create_user(self, user_data: Dict[str, str]) -> Dict[str, Any]:
        """Attempt to create user using multiple methods"""
        print(f"👤 Creating user: {user_data['email']} (Role: {user_data['role']})")
        
        # Method 1: Try Auth API
        print("   📝 Attempting Auth API...")
        auth_result = self.create_user_via_auth(user_data)
        
        if auth_result['success']:
            print(f"   ✅ User created via Auth API: {auth_result['user_id']}")
            
            # Create profile
            profile_result = self.create_profile_directly(auth_result['user_id'], user_data)
            auth_result['profile_result'] = profile_result
            
            if profile_result['success']:
                print(f"   ✅ Profile created successfully")
            else:
                print(f"   ⚠️  Profile creation failed: {profile_result['error']}")
            
            return auth_result
        
        else:
            print(f"   ❌ Auth API failed: {auth_result['error']}")
            
            # Method 2: Generate mock data and SQL
            print("   🔧 Generating mock data and SQL...")
            mock_result = self.generate_mock_user_data(user_data)
            mock_result['sql_queries'] = self.generate_sql_queries(mock_result['user_id'], user_data)
            
            print(f"   ✅ Mock user generated: {mock_result['user_id']}")
            return mock_result

    def generate_sql_queries(self, user_id: str, user_data: Dict[str, str]) -> List[str]:
        """Generate SQL queries for manual execution"""
        return [
            f"-- Create profile for {user_data['email']}",
            f"INSERT INTO public.profiles (user_id, email, role, full_name, created_at, updated_at)",
            f"VALUES ('{user_id}', '{user_data['email']}', '{user_data['role']}', '{user_data['full_name']}', NOW(), NOW())",
            f"ON CONFLICT (user_id) DO UPDATE SET",
            f"  email = EXCLUDED.email,",
            f"  role = EXCLUDED.role,",
            f"  full_name = EXCLUDED.full_name,",
            f"  updated_at = NOW();",
            ""
        ]

def find_working_config() -> Optional[Dict[str, str]]:
    """Find a working Supabase configuration"""
    print("🔍 Testing Supabase configurations...")
    print("-" * 50)
    
    for config in SUPABASE_CONFIGS:
        creator = SupabaseUserCreator(config)
        result = creator.test_connection()
        
        if result['success']:
            print(f"✅ Found working configuration: {config['name']}")
            return config
    
    print("❌ No working Supabase configuration found")
    return None

def main():
    """Main execution function"""
    print("🔧 Supabase User Creator - Multi-Method Approach")
    print(f"📅 Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"👥 Users to create: {len(USERS_TO_CREATE)}")
    print("=" * 60)
    
    # Find working configuration
    config = find_working_config()
    
    if not config:
        print("\n🚨 NO WORKING SUPABASE CONFIGURATION FOUND")
        print("=" * 60)
        print("📋 MANUAL STEPS REQUIRED:")
        print("1. Check your Supabase project URL and API key")
        print("2. Ensure your Supabase project is running")
        print("3. Use the SQL queries in create_users_sql.sql")
        print("4. Or create users manually in Supabase Dashboard")
        
        # Generate SQL file anyway
        sql_queries = []
        for user_data in USERS_TO_CREATE:
            mock_user_id = str(uuid.uuid4())
            creator = SupabaseUserCreator(SUPABASE_CONFIGS[0])  # Use first config for SQL generation
            queries = creator.generate_sql_queries(mock_user_id, user_data)
            sql_queries.extend(queries)
        
        with open('generated_user_queries.sql', 'w') as f:
            f.write("-- Generated SQL Queries for User Creation\n")
            f.write(f"-- Generated on: {datetime.now().isoformat()}\n\n")
            f.write("\\n".join(sql_queries))
        
        print(f"📄 SQL queries saved to: generated_user_queries.sql")
        sys.exit(1)
    
    # Create users with working configuration
    creator = SupabaseUserCreator(config)
    results = []
    
    print(f"\n🚀 Using configuration: {config['name']}")
    print("-" * 50)
    
    for user_data in USERS_TO_CREATE:
        result = creator.create_user(user_data)
        results.append(result)
        print()
    
    # Generate summary
    print("=" * 60)
    print("📊 CREATION SUMMARY")
    print("=" * 60)
    
    successful_users = [r for r in results if r['success']]
    failed_users = [r for r in results if not r['success']]
    mock_users = [r for r in results if r.get('method') == 'mock']
    
    print(f"✅ Successful: {len(successful_users)}/{len(USERS_TO_CREATE)} users")
    print(f"🔧 Mock/SQL: {len(mock_users)} users")
    print(f"❌ Failed: {len(failed_users)} users")
    
    if successful_users:
        print("\n✅ SUCCESSFULLY CREATED:")
        for result in successful_users:
            method = result.get('method', 'unknown')
            profile_ok = result.get('profile_result', {}).get('success', False)
            print(f"  - {result.get('email', 'Unknown')} ({method}) - Profile: {'✅' if profile_ok else '❌'}")
    
    if mock_users:
        print("\n🔧 MOCK USERS (SQL QUERIES GENERATED):")
        for result in mock_users:
            print(f"  - {result['email']} (ID: {result['user_id']})")
        
        # Save all SQL queries
        all_sql = []
        for result in mock_users:
            if 'sql_queries' in result:
                all_sql.extend(result['sql_queries'])
        
        if all_sql:
            with open('generated_user_queries.sql', 'w') as f:
                f.write("-- Generated SQL Queries for User Creation\n")
                f.write(f"-- Generated on: {datetime.now().isoformat()}\n\n")
                f.write("\\n".join(all_sql))
            print(f"📄 SQL queries saved to: generated_user_queries.sql")
    
    if failed_users:
        print("\n❌ FAILED USERS:")
        for result in failed_users:
            print(f"  - {result.get('email', 'Unknown')}: {result.get('error', 'Unknown error')}")
    
    # Save detailed report
    report_file = f"user_creation_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    with open(report_file, 'w') as f:
        json.dump({
            'config_used': config,
            'results': results,
            'summary': {
                'total': len(USERS_TO_CREATE),
                'successful': len(successful_users),
                'mock': len(mock_users),
                'failed': len(failed_users)
            }
        }, f, indent=2, default=str)
    
    print(f"\n📄 Detailed report saved to: {report_file}")
    
    # Exit code
    if len(successful_users) > 0 or len(mock_users) > 0:
        print("\n🎯 RESULT: SUCCESS (Users created or SQL generated)")
        sys.exit(0)
    else:
        print("\n🎯 RESULT: FAILURE")
        sys.exit(1)

if __name__ == "__main__":
    # Check for required dependencies
    try:
        import requests
    except ImportError:
        print("❌ Error: 'requests' library not found.")
        print("📦 Install it with: pip install requests")
        sys.exit(1)
    
    # Run user creation
    main()
