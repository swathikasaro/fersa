import sys
import requests

def test_azure_d365_auth(tenant_id, client_id, client_secret, resource):
    """
    Tests Azure AD Server-to-Server authentication for D365 FO.
    """
    print(f"--- FERSA ERP CREDENTIAL TESTER ---")
    print(f"Tenant ID: {tenant_id}")
    print(f"Client ID: {client_id}")
    print(f"Resource / Env URL: {resource}\n")
    
    auth_url = f"https://login.microsoftonline.com/{tenant_id}/oauth2/token"
    
    payload = {
        "grant_type": "client_credentials",
        "client_id": client_id,
        "client_secret": client_secret,
        "resource": resource
    }
    
    print("Initiating Authentication Request...")
    try:
        response = requests.post(auth_url, data=payload)
        
        if response.status_code == 200:
            token_data = response.json()
            print("\n✅ SUCCESS: Connection established!")
            print("Access Token Acquired.")
            print(f"Token Type: {token_data.get('token_type')}")
            print(f"Expires In: {token_data.get('expires_in')} seconds")
            print("\nYour credentials are valid and ready to be stored in the .env file.")
        else:
            print("\n❌ ERROR: Authentication Failed.")
            print(f"Status Code: {response.status_code}")
            print(f"Response: {response.text}")
            print("\nPlease double-check your Tenant ID, Client ID, and Client Secret.")

    except Exception as e:
        print(f"\n❌ CRITICAL ERROR: Network failure or script error.")
        print(str(e))

if __name__ == "__main__":
    print("Please enter your Azure Application Credentials.")
    t_id = input("1. Tenant (Directory) ID: ").strip()
    c_id = input("2. Application (Client) ID: ").strip()
    c_secret = input("3. Client Secret value: ").strip()
    
    # Environment URL (the Resource URI for the token request)
    d365_url = "https://fersa-uat.sandbox.operations.dynamics.com"
    
    test_azure_d365_auth(t_id, c_id, c_secret, d365_url)
