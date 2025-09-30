-- =====================================================
-- FINAL USER AND PROFILE CREATION QUERIES
-- =====================================================
-- Generated on: 2025-09-23
-- Use these queries in your Supabase Dashboard SQL Editor

-- =====================================================
-- STEP 1: Create Users via Supabase Dashboard
-- =====================================================
-- Go to Authentication > Users in your Supabase Dashboard
-- Click "Add User" and create these users:

-- ADMIN USER:
-- Email: admin@fleetpro.com
-- Password: admin123
-- User Metadata: {"full_name": "Fleet Administrator"}

-- CUSTOMER USER:
-- Email: customer@fleetpro.com
-- Password: customer123
-- User Metadata: {"full_name": "Customer User"}

-- =====================================================
-- STEP 2: Get the actual User IDs
-- =====================================================
-- After creating users in the dashboard, run this to get their UUIDs:
SELECT 
  id,
  email,
  raw_user_meta_data->>'full_name' as full_name,
  created_at
FROM auth.users 
WHERE email IN ('admin@fleetpro.com', 'customer@fleetpro.com')
ORDER BY email;

-- =====================================================
-- STEP 3: Create Profiles (Replace UUIDs with real ones)
-- =====================================================

-- Create Admin Profile
-- Replace 'REPLACE_WITH_ADMIN_UUID' with the actual UUID from Step 2
INSERT INTO public.profiles (
  user_id,
  email,
  role,
  full_name,
  created_at,
  updated_at
) VALUES (
  'REPLACE_WITH_ADMIN_UUID',
  'admin@fleetpro.com',
  'admin',
  'Fleet Administrator',
  NOW(),
  NOW()
) ON CONFLICT (user_id) DO UPDATE SET
  email = EXCLUDED.email,
  role = EXCLUDED.role,
  full_name = EXCLUDED.full_name,
  updated_at = NOW();

-- Create Customer Profile
-- Replace 'REPLACE_WITH_CUSTOMER_UUID' with the actual UUID from Step 2
INSERT INTO public.profiles (
  user_id,
  email,
  role,
  full_name,
  created_at,
  updated_at
) VALUES (
  'REPLACE_WITH_CUSTOMER_UUID',
  'customer@fleetpro.com',
  'user',
  'Customer User',
  NOW(),
  NOW()
) ON CONFLICT (user_id) DO UPDATE SET
  email = EXCLUDED.email,
  role = EXCLUDED.role,
  full_name = EXCLUDED.full_name,
  updated_at = NOW();

-- =====================================================
-- STEP 4: Verify Creation
-- =====================================================
-- Run this to verify profiles were created correctly:
SELECT 
  p.id,
  p.user_id,
  p.email,
  p.role,
  p.full_name,
  p.created_at,
  u.email as auth_email
FROM public.profiles p
LEFT JOIN auth.users u ON p.user_id = u.id
WHERE p.email IN ('admin@fleetpro.com', 'customer@fleetpro.com')
ORDER BY p.role DESC;

-- =====================================================
-- ALTERNATIVE: If you already have the UUIDs
-- =====================================================
-- If you somehow know the exact UUIDs, you can use these example queries:
-- (These are randomly generated UUIDs - replace with your actual ones)

/*
-- Example with mock UUIDs (DO NOT USE AS-IS):
INSERT INTO public.profiles (user_id, email, role, full_name, created_at, updated_at)
VALUES 
  ('c02456d6-a26b-46eb-9381-0977c5546408', 'admin@fleetpro.com', 'admin', 'Fleet Administrator', NOW(), NOW()),
  ('40259de1-edd3-48fc-9c18-46fbba43cd99', 'customer@fleetpro.com', 'user', 'Customer User', NOW(), NOW())
ON CONFLICT (user_id) DO UPDATE SET
  email = EXCLUDED.email,
  role = EXCLUDED.role,
  full_name = EXCLUDED.full_name,
  updated_at = NOW();
*/

-- =====================================================
-- TROUBLESHOOTING
-- =====================================================
-- If you get errors, check:
-- 1. Users exist in auth.users table
-- 2. UUIDs are correct (copy-paste from Step 2 results)
-- 3. Profiles table exists and has correct schema
-- 4. user_role enum exists with 'admin' and 'user' values

-- Check if user_role enum exists:
SELECT enumlabel 
FROM pg_enum e 
JOIN pg_type t ON e.enumtypid = t.oid 
WHERE t.typname = 'user_role';

-- Check profiles table schema:
SELECT column_name, data_type, is_nullable
FROM information_schema.columns
WHERE table_name = 'profiles' AND table_schema = 'public'
ORDER BY ordinal_position;
