-- =====================================================
-- MANUAL USER AND PROFILE CREATION FOR SUPABASE
-- =====================================================
-- Since the Supabase project URL doesn't resolve, use these SQL queries
-- directly in your Supabase Dashboard SQL Editor

-- =====================================================
-- STEP 1: Create Users via Supabase Auth (Dashboard)
-- =====================================================
-- You need to create users through the Supabase Dashboard:
-- 1. Go to Authentication > Users in your Supabase Dashboard
-- 2. Click "Add User" and create these users manually:

-- ADMIN USER:
-- Email: admin@fleetpro.com
-- Password: admin123
-- User Metadata: {"full_name": "Fleet Administrator"}

-- CUSTOMER USER:
-- Email: customer@fleetpro.com  
-- Password: customer123
-- User Metadata: {"full_name": "Customer User"}

-- =====================================================
-- STEP 2: Get User IDs
-- =====================================================
-- After creating users in the dashboard, get their IDs:
SELECT 
  id,
  email,
  raw_user_meta_data->>'full_name' as full_name,
  created_at
FROM auth.users 
WHERE email IN ('admin@fleetpro.com', 'customer@fleetpro.com')
ORDER BY email;

-- =====================================================
-- STEP 3: Create/Update Profiles (Replace UUIDs)
-- =====================================================
-- Replace 'ADMIN_USER_UUID' and 'CUSTOMER_USER_UUID' with actual UUIDs from Step 2

-- Create Admin Profile
INSERT INTO public.profiles (
  user_id,
  email,
  role,
  full_name,
  created_at,
  updated_at
) VALUES (
  'ADMIN_USER_UUID',  -- Replace with actual admin user UUID
  'admin@fleetpro.com',
  'admin',
  'Fleet Administrator',
  NOW(),
  NOW()
) ON CONFLICT (user_id) 
DO UPDATE SET
  email = EXCLUDED.email,
  role = EXCLUDED.role,
  full_name = EXCLUDED.full_name,
  updated_at = NOW();

-- Create Customer Profile  
INSERT INTO public.profiles (
  user_id,
  email,
  role,
  full_name,
  created_at,
  updated_at
) VALUES (
  'CUSTOMER_USER_UUID',  -- Replace with actual customer user UUID
  'customer@fleetpro.com',
  'user',
  'Customer User',
  NOW(),
  NOW()
) ON CONFLICT (user_id)
DO UPDATE SET
  email = EXCLUDED.email,
  role = EXCLUDED.role,
  full_name = EXCLUDED.full_name,
  updated_at = NOW();

-- =====================================================
-- STEP 4: Verify Profile Creation
-- =====================================================
-- Check that profiles were created correctly
SELECT 
  p.id,
  p.user_id,
  p.email,
  p.role,
  p.full_name,
  p.created_at,
  u.email as auth_email,
  u.raw_user_meta_data->>'full_name' as auth_full_name
FROM public.profiles p
LEFT JOIN auth.users u ON p.user_id = u.id
WHERE p.email IN ('admin@fleetpro.com', 'customer@fleetpro.com')
ORDER BY p.role DESC;

-- =====================================================
-- ALTERNATIVE: Auto-Create Profiles with Function
-- =====================================================
-- If you want to automatically create profiles when users sign up,
-- create this trigger function:

CREATE OR REPLACE FUNCTION public.handle_new_user()
RETURNS TRIGGER
LANGUAGE plpgsql
SECURITY DEFINER
SET search_path = public
AS $$
DECLARE
  user_role text;
  user_full_name text;
BEGIN
  -- Determine role based on email
  IF NEW.email ILIKE '%admin%' THEN
    user_role := 'admin';
    user_full_name := COALESCE(NEW.raw_user_meta_data->>'full_name', 'Fleet Administrator');
  ELSE
    user_role := 'user';
    user_full_name := COALESCE(NEW.raw_user_meta_data->>'full_name', 'Customer User');
  END IF;

  -- Insert profile
  INSERT INTO public.profiles (
    user_id,
    email,
    role,
    full_name,
    created_at,
    updated_at
  ) VALUES (
    NEW.id,
    NEW.email,
    user_role::user_role,
    user_full_name,
    NOW(),
    NOW()
  );

  RETURN NEW;
END;
$$;

-- Create trigger to automatically create profiles
DROP TRIGGER IF EXISTS on_auth_user_created ON auth.users;
CREATE TRIGGER on_auth_user_created
  AFTER INSERT ON auth.users
  FOR EACH ROW EXECUTE PROCEDURE public.handle_new_user();

-- =====================================================
-- STEP 5: Test Authentication (Optional)
-- =====================================================
-- You can test if the profiles work correctly by checking
-- the get_user_role function:

-- Check if get_user_role function exists
SELECT EXISTS (
  SELECT 1 FROM pg_proc 
  WHERE proname = 'get_user_role'
);

-- If it exists, test it (replace with actual user UUIDs):
-- SELECT public.get_user_role('ADMIN_USER_UUID');
-- SELECT public.get_user_role('CUSTOMER_USER_UUID');

-- =====================================================
-- STEP 6: Grant Necessary Permissions
-- =====================================================
-- Ensure profiles table has correct RLS policies

-- Enable RLS
ALTER TABLE public.profiles ENABLE ROW LEVEL SECURITY;

-- Allow users to read their own profile
DROP POLICY IF EXISTS "Users can view own profile" ON public.profiles;
CREATE POLICY "Users can view own profile" ON public.profiles
  FOR SELECT USING (auth.uid() = user_id);

-- Allow users to update their own profile
DROP POLICY IF EXISTS "Users can update own profile" ON public.profiles;
CREATE POLICY "Users can update own profile" ON public.profiles
  FOR UPDATE USING (auth.uid() = user_id);

-- Allow admins to view all profiles
DROP POLICY IF EXISTS "Admins can view all profiles" ON public.profiles;
CREATE POLICY "Admins can view all profiles" ON public.profiles
  FOR SELECT USING (public.get_user_role(auth.uid()) = 'admin');

-- =====================================================
-- INSTRUCTIONS SUMMARY:
-- =====================================================
/*
1. Go to your Supabase Dashboard
2. Navigate to Authentication > Users
3. Create two users manually:
   - admin@fleetpro.com (password: admin123)
   - customer@fleetpro.com (password: customer123)
4. Go to SQL Editor
5. Run Step 2 query to get user UUIDs
6. Replace the UUIDs in Step 3 queries and run them
7. Run Step 4 to verify profiles were created
8. Optional: Run Step 5 to set up automatic profile creation
*/
