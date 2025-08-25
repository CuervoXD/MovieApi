from supabase import create_client, Client

def get_supabase_client() -> Client:
    supabase_url = "https://db.kwrprvnfrzncbnzwssfw.supabase.co"
    supabase_key = "xXyBpgBzUt0LOTmB"
    return create_client(supabase_url, supabase_key)