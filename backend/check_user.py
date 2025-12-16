from supabase_client import get_supabase_client
import os

try:
    supabase = get_supabase_client()
    
    # Try to query auth.users - this might not be directly accessible
    # Instead, let's check if we can see any users via the API
    print("Checking backend Supabase connection...")
    print(f"SUPABASE_URL: {os.getenv('SUPABASE_URL')}")
    print(f"Service Role Key present: {bool(os.getenv('SUPABASE_SERVICE_ROLE_KEY'))}")
    
    # Check api_documents table to see if we can access it
    result = supabase.table('api_documents').select('*').limit(5).execute()
    print(f"[OK] Can access api_documents table, found {len(result.data)} documents")
    
    # Check if the user can be retrieved via auth admin API
    print("\n[INFO] Note: auth.users is managed by Supabase Auth and")
    print("[INFO] foreign key constraint means user must sign in first")
    
except Exception as e:
    print(f"[ERROR] {e}")



