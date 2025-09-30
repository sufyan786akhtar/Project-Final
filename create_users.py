#!/usr/bin/env python3
"""
Create Admin and Customer Users in Supabase
This script creates test users with their profiles in the Supabase database.
"""

import requests
import json
import sys
from datetime import datetime
from typing import Dict, Optional, Any

# Supabase configuration
SUPABASE_URL = "https://masffldtxhcfjrbsqbeo.supabase.co"
SUPABASE_ANON_KEY = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6Im1hc2ZmbGR0eGhjZmpyYnNxYmVvIiwicm9sZSI6ImFub24iLCJpYXQiOjE3NTc0OTkwNDAsImV4cCI6MjA3MzA3NTA0MH0.VFXZ3HL4LVppq3HXwCvBD0fCPevv64aBTl5Zcxttiyw"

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
    def __init__(self):
        self.base_url = f"{SUPABASE_URL}/rest/v1"
        self.auth_url = f"{SUPABASE_URL}/auth/v1"
        self.headers = {
            'apikey': SUPABASE_ANON_KEY,
            'Content-Type': 'application/json'
        }

    def create_user(self, user_data: Dict[str, str]) -> Dict[str, Any]:
        """Create a user via Supabase Auth API"""
        print(f"🔧 Creating user: {user_data['email']}")
        
        try:
            # Sign up user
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
            
            print(f"   Signup response status: {response.status_code}")
            
            if response.status_code == 200:
                data = response.json()
                user_id = data.get('user', {}).get('id')
                
                if user_id:
                    print(f"   ✅ User created successfully with ID: {user_id}")
                    
                    # Create/update profile
                    profile_result = self.create_profile(user_id, user_data)
                    
                    return {
                        'success': True,
                        'user_id': user_id,
                        'email': user_data['email'],
                        'profile_created': profile_result['success'],
                        'message': f"User {user_data['email']} created successfully",
                        'data': data
                    }
                else:
                    return {
                        'success': False,
                        'error': 'No user ID returned',
                        'response': data
                    }
            
            elif response.status_code == 422:
                # User might already exist
                error_data = response.json()
                if 'already registered' in str(error_data).lower():
                    print(f"   ⚠️  User already exists, attempting to get existing user...")
                    return self.handle_existing_user(user_data)
                else:
                    return {
                        'success': False,
                        'error': f'Signup failed: {error_data}',
                        'status_code': response.status_code
                    }
            
            else:
                return {
                    'success': False,
                    'error': f'Signup failed with status {response.status_code}',
                    'response': response.text
                }
                
        except Exception as e:
            return {
                'success': False,
                'error': f'Exception during user creation: {str(e)}'
            }

    def handle_existing_user(self, user_data: Dict[str, str]) -> Dict[str, Any]:
        """Handle case where user already exists"""
        try:
            # Try to sign in to get user ID
            signin_data = {
                'email': user_data['email'],
                'password': user_data['password']
            }
            
            response = requests.post(
                f"{self.auth_url}/token?grant_type=password",
                headers=self.headers,
                json=signin_data,
                timeout=10
            )
            
            if response.status_code == 200:
                data = response.json()
                user_id = data.get('user', {}).get('id')
                
                if user_id:
                    print(f"   ✅ Found existing user with ID: {user_id}")
                    
                    # Update profile to ensure correct role
                    profile_result = self.create_profile(user_id, user_data, update_existing=True)
                    
                    return {
                        'success': True,
                        'user_id': user_id,
                        'email': user_data['email'],
                        'profile_updated': profile_result['success'],
                        'message': f"Existing user {user_data['email']} found and profile updated",
                        'existing_user': True
                    }
            
            return {
                'success': False,
                'error': 'Could not authenticate existing user',
                'status_code': response.status_code
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': f'Exception handling existing user: {str(e)}'
            }

    def create_profile(self, user_id: str, user_data: Dict[str, str], update_existing: bool = False) -> Dict[str, Any]:
        """Create or update user profile"""
        try:
            profile_data = {
                'user_id': user_id,
                'email': user_data['email'],
                'role': user_data['role'],
                'full_name': user_data['full_name'],
                'created_at': datetime.now().isoformat(),
                'updated_at': datetime.now().isoformat()
            }
            
            if update_existing:
                # Try to update existing profile
                print(f"   🔄 Updating profile for user: {user_id}")
                
                # First check if profile exists
                check_response = requests.get(
                    f"{self.base_url}/profiles?user_id=eq.{user_id}&select=*",
                    headers=self.headers,
                    timeout=10
                )
                
                if check_response.status_code == 200:
                    existing_profiles = check_response.json()
                    
                    if existing_profiles:
                        # Update existing profile
                        update_data = {
                            'role': user_data['role'],
                            'full_name': user_data['full_name'],
                            'updated_at': datetime.now().isoformat()
                        }
                        
                        response = requests.patch(
                            f"{self.base_url}/profiles?user_id=eq.{user_id}",
                            headers=self.headers,
                            json=update_data,
                            timeout=10
                        )
                        
                        if response.status_code in [200, 204]:
                            print(f"   ✅ Profile updated successfully")
                            return {'success': True, 'action': 'updated'}
                        else:
                            print(f"   ❌ Profile update failed: {response.status_code}")
                            return {'success': False, 'error': f'Update failed: {response.text}'}
            
            # Create new profile
            print(f"   📝 Creating profile for user: {user_id}")
            
            response = requests.post(
                f"{self.base_url}/profiles",
                headers=self.headers,
                json=profile_data,
                timeout=10
            )
            
            if response.status_code in [200, 201]:
                print(f"   ✅ Profile created successfully")
                return {'success': True, 'action': 'created'}
            else:
                print(f"   ❌ Profile creation failed: {response.status_code}")
                print(f"   Response: {response.text}")
                return {'success': False, 'error': f'Profile creation failed: {response.text}'}
                
        except Exception as e:
            return {'success': False, 'error': f'Exception during profile creation: {str(e)}'}

    def verify_user_and_profile(self, user_id: str, email: str) -> Dict[str, Any]:
        """Verify that user and profile were created correctly"""
        try:
            # Check profile
            response = requests.get(
                f"{self.base_url}/profiles?user_id=eq.{user_id}&select=*",
                headers=self.headers,
                timeout=10
            )
            
            if response.status_code == 200:
                profiles = response.json()
                if profiles:
                    profile = profiles[0]
                    return {
                        'success': True,
                        'profile_exists': True,
                        'profile': {
                            'id': profile.get('id'),
                            'user_id': profile.get('user_id'),
                            'email': profile.get('email'),
                            'role': profile.get('role'),
                            'full_name': profile.get('full_name')
                        }
                    }
                else:
                    return {
                        'success': False,
                        'profile_exists': False,
                        'error': 'No profile found'
                    }
            else:
                return {
                    'success': False,
                    'error': f'Profile verification failed: {response.status_code}'
                }
                
        except Exception as e:
            return {
                'success': False,
                'error': f'Exception during verification: {str(e)}'
            }

    def create_all_users(self):
        """Create all users and their profiles"""
        print("🚀 Starting user creation process...")
        print("=" * 60)
        
        results = []
        
        for user_data in USERS_TO_CREATE:
            print(f"\n👤 Processing user: {user_data['email']} (Role: {user_data['role']})")
            print("-" * 40)
            
            # Create user
            result = self.create_user(user_data)
            
            if result['success']:
                user_id = result['user_id']
                
                # Verify creation
                verification = self.verify_user_and_profile(user_id, user_data['email'])
                result['verification'] = verification
                
                if verification['success']:
                    print(f"   ✅ Verification successful")
                    print(f"   📊 Profile details: {verification['profile']}")
                else:
                    print(f"   ⚠️  Verification failed: {verification.get('error', 'Unknown error')}")
            
            else:
                print(f"   ❌ User creation failed: {result.get('error', 'Unknown error')}")
            
            results.append(result)
        
        # Summary
        print("\n" + "=" * 60)
        print("📊 CREATION SUMMARY")
        print("=" * 60)
        
        successful_users = [r for r in results if r['success']]
        failed_users = [r for r in results if not r['success']]
        
        print(f"✅ Successfully processed: {len(successful_users)}/{len(USERS_TO_CREATE)} users")
        print(f"❌ Failed: {len(failed_users)} users")
        
        if successful_users:
            print("\n✅ SUCCESSFUL USERS:")
            for result in successful_users:
                status = "Updated" if result.get('existing_user') else "Created"
                print(f"  - {result['email']} ({status})")
                if result.get('verification', {}).get('success'):
                    profile = result['verification']['profile']
                    print(f"    Role: {profile['role']}, Name: {profile['full_name']}")
        
        if failed_users:
            print("\n❌ FAILED USERS:")
            for result in failed_users:
                print(f"  - {result.get('email', 'Unknown')}: {result.get('error', 'Unknown error')}")
        
        print(f"\n🎯 RESULT: {'SUCCESS' if len(failed_users) == 0 else 'PARTIAL SUCCESS' if len(successful_users) > 0 else 'FAILURE'}")
        
        return results

def main():
    """Main execution function"""
    print("🔧 Supabase User Creator")
    print(f"📅 Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"🌐 Database: {SUPABASE_URL}")
    print(f"👥 Users to create: {len(USERS_TO_CREATE)}")
    
    creator = SupabaseUserCreator()
    results = creator.create_all_users()
    
    # Save results to file
    report_file = f"user_creation_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    with open(report_file, 'w') as f:
        json.dump(results, f, indent=2, default=str)
    
    print(f"\n📄 Detailed report saved to: {report_file}")
    
    # Exit with appropriate code
    successful_count = len([r for r in results if r['success']])
    sys.exit(0 if successful_count == len(USERS_TO_CREATE) else 1)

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
