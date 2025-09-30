# Route Profit Analyzer - Supabase Database ER Diagram

## Database Schema Overview

This document provides an Entity-Relationship (ER) diagram for the Route Profit Analyzer Supabase database.

## Tables and Relationships

### 1. **auth.users** (Supabase Built-in)
- **Primary Key**: `id` (UUID)
- **Description**: Supabase authentication table
- **Key Fields**: `id`, `email`, `created_at`

### 2. **profiles**
- **Primary Key**: `id` (UUID)
- **Foreign Keys**: 
  - `user_id` → `auth.users(id)` (One-to-One)
- **Description**: Extended user profile information
- **Fields**:
  - `id` (UUID, PK)
  - `user_id` (UUID, FK, UNIQUE)
  - `role` (user_role ENUM: 'admin', 'user')
  - `full_name` (TEXT)
  - `email` (TEXT)
  - `created_at` (TIMESTAMPTZ)
  - `updated_at` (TIMESTAMPTZ)

### 3. **customers**
- **Primary Key**: `id` (UUID)
- **Unique Keys**: `customer_id` (TEXT)
- **Description**: Customer master data
- **Fields**:
  - `id` (UUID, PK)
  - `customer_id` (TEXT, UNIQUE)
  - `customer_name_code` (TEXT)
  - `customer_name` (TEXT)
  - `created_at` (TIMESTAMPTZ)

### 4. **suppliers**
- **Primary Key**: `id` (UUID)
- **Unique Keys**: `supplier_id` (TEXT)
- **Description**: Supplier/Transport provider master data
- **Fields**:
  - `id` (UUID, PK)
  - `supplier_id` (TEXT, UNIQUE)
  - `supplier_name_code` (TEXT)
  - `supplier_name` (TEXT)
  - `created_at` (TIMESTAMPTZ)

### 5. **vehicles**
- **Primary Key**: `id` (UUID)
- **Unique Keys**: `vehicle_no` (TEXT)
- **Description**: Vehicle master data
- **Fields**:
  - `id` (UUID, PK)
  - `vehicle_no` (TEXT, UNIQUE)
  - `vehicle_type` (TEXT)
  - `minimum_kms_per_day` (INTEGER)
  - `created_at` (TIMESTAMPTZ)

### 6. **trips** (Central Transaction Table)
- **Primary Key**: `id` (UUID)
- **Foreign Keys**:
  - `user_id` → `auth.users(id)` (Many-to-One)
  - `customer_id` → `customers(customer_id)` (Many-to-One)
  - `supplier_id` → `suppliers(supplier_id)` (Many-to-One)
  - `vehicle_no` → `vehicles(vehicle_no)` (Many-to-One)
- **Unique Keys**: `booking_id` (TEXT)
- **Description**: Main logistics trip transaction data
- **Fields**:
  - `id` (UUID, PK)
  - `user_id` (UUID, FK)
  - `booking_id` (TEXT, UNIQUE)
  - `trip_type` (TEXT, CHECK: 'Market' | 'Regular')
  - `booking_date` (DATE)
  - `vehicle_no` (TEXT, FK)
  - `customer_id` (TEXT, FK)
  - `supplier_id` (TEXT, FK)
  - Location & GPS data fields
  - Financial fields (`fuel_cost`, `revenue`, `profit`)
  - Timing & tracking fields
  - Driver information
  - `created_at`, `updated_at` (TIMESTAMPTZ)

## ER Diagram (Visual Representation)

```
┌─────────────────┐       ┌─────────────────┐
│   auth.users    │       │    profiles     │
│                 │       │                 │
│ • id (PK)       │◄──────┤ • id (PK)       │
│ • email         │  1:1  │ • user_id (FK)  │
│ • created_at    │       │ • role          │
└─────────────────┘       │ • full_name     │
         │                │ • email         │
         │                │ • created_at    │
         │                │ • updated_at    │
         │                └─────────────────┘
         │
         │ 1:M
         ▼
┌─────────────────┐
│     trips       │
│                 │
│ • id (PK)       │
│ • user_id (FK)  │◄─────────────────────────┐
│ • booking_id    │                          │
│ • trip_type     │                          │
│ • booking_date  │                          │
│ • vehicle_no(FK)│◄──────┐                  │
│ • customer_id   │◄───┐  │                  │
│ • supplier_id   │◄─┐ │  │                  │
│ • origin_loc    │  │ │  │                  │
│ • dest_loc      │  │ │  │                  │
│ • fuel_cost     │  │ │  │                  │
│ • revenue       │  │ │  │                  │
│ • profit        │  │ │  │                  │
│ • created_at    │  │ │  │                  │
│ • updated_at    │  │ │  │                  │
└─────────────────┘  │ │  │                  │
                     │ │  │                  │
        M:1          │ │  │ M:1              │
┌─────────────────┐  │ │  │                  │
│   suppliers     │  │ │  │                  │
│                 │  │ │  │                  │
│ • id (PK)       │  │ │  │                  │
│ • supplier_id   │──┘ │  │                  │
│ • supplier_name │    │  │                  │
│ • created_at    │    │  │                  │
└─────────────────┘    │  │                  │
                       │  │                  │
        M:1            │  │ M:1              │
┌─────────────────┐    │  │                  │
│   customers     │    │  │                  │
│                 │    │  │                  │
│ • id (PK)       │    │  │                  │
│ • customer_id   │────┘  │                  │
│ • customer_name │       │                  │
│ • created_at    │       │                  │
└─────────────────┘       │                  │
                          │                  │
        M:1               │                  │
┌─────────────────┐       │                  │
│    vehicles     │       │                  │
│                 │       │                  │
│ • id (PK)       │       │                  │
│ • vehicle_no    │───────┘                  │
│ • vehicle_type  │                          │
│ • min_kms_day   │                          │
│ • created_at    │                          │
└─────────────────┘                          │
                                             │
                                             │
                    Row Level Security       │
┌─────────────────┐    Policies             │
│    Functions    │                         │
│                 │                         │
│ • get_user_role │─────────────────────────┘
│   (user_uuid)   │
│                 │
└─────────────────┘

┌─────────────────┐
│     Enums       │
│                 │
│ • user_role     │
│   - admin       │
│   - user        │
└─────────────────┘
```

## Key Relationships Summary

1. **auth.users ←→ profiles** (1:1)
   - Each authenticated user has exactly one profile

2. **auth.users ←→ trips** (1:M)
   - Users can create multiple trips

3. **customers ←→ trips** (1:M)
   - Each customer can have multiple trips

4. **suppliers ←→ trips** (1:M)
   - Each supplier can handle multiple trips

5. **vehicles ←→ trips** (1:M)
   - Each vehicle can be used for multiple trips

## Security Features

- **Row Level Security (RLS)** enabled on all tables
- **Role-based access control** with admin/user roles
- **Custom security policies** for data access
- **Automatic profile creation** trigger on user signup
- **Timestamp triggers** for audit trails

## Business Logic

The `trips` table serves as the central transaction table that connects:
- Users (who create trips)
- Customers (who request transportation)
- Suppliers (who provide transportation services)
- Vehicles (used for transportation)

This design supports comprehensive logistics tracking with profit analysis capabilities.
