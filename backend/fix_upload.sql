-- Fix RLS policies to allow service role to insert documents on behalf of users

-- Drop existing INSERT policy
DROP POLICY IF EXISTS "Users can insert their own documents" ON api_documents;

-- Recreate with service role support
CREATE POLICY "Users can insert their own documents" ON api_documents
    FOR INSERT WITH CHECK (
        auth.uid() = user_id OR 
        auth.jwt() ->> 'role' = 'service_role'
    );

-- Also update chunks policy to allow service role
DROP POLICY IF EXISTS "Service role can manage all chunks" ON api_chunks;

CREATE POLICY "Service role can manage all chunks" ON api_chunks
    FOR ALL USING (auth.jwt() ->> 'role' = 'service_role');



