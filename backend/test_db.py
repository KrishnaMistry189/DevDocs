from supabase_client import get_supabase_client

try:
    supabase = get_supabase_client()
    
    # Check api_documents table
    try:
        result = supabase.table('api_documents').select('id').limit(1).execute()
        print("[OK] api_documents table exists")
    except Exception as e:
        print(f"[ERROR] api_documents table error: {e}")
    
    # Check api_chunks table
    try:
        result = supabase.table('api_chunks').select('id').limit(1).execute()
        print("[OK] api_chunks table exists")
    except Exception as e:
        print(f"[ERROR] api_chunks table error: {e}")
    
    # Check storage bucket
    try:
        buckets = supabase.storage.list_buckets()
        print(f"[OK] Storage buckets: {[b.name for b in buckets]}")
    except Exception as e:
        print(f"[ERROR] Storage error: {e}")
        
except Exception as e:
    print(f"[ERROR] Connection error: {e}")



