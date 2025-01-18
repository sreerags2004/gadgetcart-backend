import requests
from fastapi import HTTPException
from config import OKTA_OAUTH_URL, OKTA_API_TOKEN, OKTA_BASE_URL, CLIENT_ID, CLIENT_SECRET, REDIRECT_URI

HEADERS = {
    "Authorization": OKTA_API_TOKEN,
    "Content-Type": "application/json"
}

# Function to create a user in Okta
def create_user_in_okta(user_data: dict):
    url = f"{OKTA_BASE_URL}/users"
    payload = {
        "profile": {
            "firstName": user_data["firstName"],
            "lastName": user_data["lastName"],
            "email": user_data["email"],
            "login": user_data["username"]
        },
        "credentials": {
            "password": {
                "value": user_data["password"]
            }
        }
    }

    response = requests.post(url, json=payload, headers=HEADERS)

    if response.status_code == 200:
        return response.json()
    else:
        raise HTTPException(status_code=response.status_code, detail=response.json())

# Function to assign the user to a group in Okta
def assign_user_to_group(user_id: str, group_id: str):
    url = f"{OKTA_BASE_URL}/groups/{group_id}/users/{user_id}"
    response = requests.put(url, headers=HEADERS)

    if response.status_code == 204:
        return {"message": "User successfully assigned to the group"}
    else:
        raise HTTPException(status_code=response.status_code, detail=response.json())

# Function to exchange authorization code for tokens
def exchange_authorization_code(code: str, redirect_uri:str =REDIRECT_URI):
    payload = {
        "grant_type": "authorization_code",
        "client_id": CLIENT_ID,
        "client_secret": CLIENT_SECRET,
        "redirect_uri": redirect_uri,
        "code": code,
        "pkce": "true"
    }

    response = requests.post(OKTA_OAUTH_URL, data=payload, headers={"Content-Type": "application/x-www-form-urlencoded"})

    if response.status_code == 200:
        return response.json()
    else:
        raise HTTPException(status_code=response.status_code, detail=response.json())

# Function to log out the user from Okta
def logout_user_from_okta(user_id: str):
    url = f"{OKTA_BASE_URL}/users/{user_id}/sessions"
    response = requests.delete(url, headers=HEADERS)

    if response.status_code == 204:
        return {"message": "User successfully logged out"}
    else:
        raise HTTPException(status_code=response.status_code, detail=response.json())


def get_user_data(userid):
    url = f"{OKTA_BASE_URL}/users/{userid}"
    response = requests.request('GET', url, headers=HEADERS)
    if response.status_code == 200:
        return response
    else:
        raise HTTPException(status_code=response.status_code, detail=response.json())