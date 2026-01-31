"""Google OAuth2 authentication module."""

import os
import pickle
import logging
from google.auth.transport.requests import Request
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build

# Gmail API scopes - for login we mainly need userinfo, but using existing generic scopes from gmail-agent is fine for now if we want to expand later.
# Actually, for just "Login with Gmail", we technically only need 'openid' or 'email'. 
# But the user asked to "use gmail for authentication", implying re-using the logic. 
# Let's use read-only gmail scope to be safe and potentially useful later, or just profile.
# For simplicity and strictly following "use gmail for auth", I will use the same scopes or a subset.
# Let's use a minimal scope for identity: userinfo.email and openid
SCOPES = [
    'https://www.googleapis.com/auth/userinfo.email',
    'openid'
]

def authenticate_user(credentials_path: str = 'credentials.json', token_path: str = 'token.json'):
    """
    Authenticate user via Google OAuth2.
    Returns the user's email address if successful, None otherwise.
    """
    creds = None
    
    # 1. Load existing token
    if os.path.exists(token_path):
        try:
            with open(token_path, 'rb') as token:
                creds = pickle.load(token)
        except Exception as e:
            print(f"Error loading token: {e}")
            creds = None
            
    # 2. Refresh or Login
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            try:
                creds.refresh(Request())
            except Exception as e:
                print(f"Token refresh failed: {e}")
                creds = None
        
        if not creds:
            if not os.path.exists(credentials_path):
                raise FileNotFoundError(f"Credentials file not found at {credentials_path}")
                
            flow = InstalledAppFlow.from_client_secrets_file(credentials_path, SCOPES)
            # Run local server for auth
            creds = flow.run_local_server(port=0)
            
            # Save token
            with open(token_path, 'wb') as token:
                pickle.dump(creds, token)
                
    # 3. Verify Identity (Get Email)
    try:
        service = build('oauth2', 'v2', credentials=creds)
        user_info = service.userinfo().get().execute()
        return user_info.get('email')
    except Exception as e:
        print(f"Failed to get user info: {e}")
        return None
