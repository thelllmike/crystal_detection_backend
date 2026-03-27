from supabase import Client, create_client
from app.config import SUPABASE_URL, SUPABASE_KEY, SUPABASE_SERVICE_KEY

# Used for auth verification (anon key)
supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)

# Used for DB operations — bypasses RLS (service role key)
supabase_admin: Client = create_client(SUPABASE_URL, SUPABASE_SERVICE_KEY)
