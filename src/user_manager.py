import json
import os

USERS_FILE = "users.json"
REQUESTS_FILE = "requests.json"


def load_users():
    if not os.path.exists(USERS_FILE):
        return []
    with open(USERS_FILE, "r") as f:
        return json.load(f)


def save_users(users):
    with open(USERS_FILE, "w") as f:
        json.dump(users, f, indent=4)


def load_requests():
    if not os.path.exists(REQUESTS_FILE):
        return []
    with open(REQUESTS_FILE, "r") as f:
        return json.load(f)


def save_requests(requests):
    with open(REQUESTS_FILE, "w") as f:
        json.dump(requests, f, indent=4)


def is_authorized(email):
    users = load_users()
    return email in users


def request_access(email):
    requests = load_requests()
    if email not in requests:
        requests.append(email)
        save_requests(requests)
        return True
    return False


def approve_user(email):
    # Add to users
    users = load_users()
    if email not in users:
        users.append(email)
        save_users(users)

    # Remove from requests
    remove_request(email)


def deny_user(email):
    remove_request(email)


def remove_request(email):
    requests = load_requests()
    if email in requests:
        requests.remove(email)
        save_requests(requests)
