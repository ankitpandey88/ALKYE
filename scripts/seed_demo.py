import argparse
import requests
import sys

BASE_URL = "http://127.0.0.1:8000"


def seed_users():
    print("Seeding users (Admin and James Bond)...")
    try:
        response = requests.post(f"{BASE_URL}/dev/seed/users")
        response.raise_for_status()
        print("Success:", response.json())
    except requests.exceptions.RequestException as e:
        print(f"Error seeding users: {e}")
        sys.exit(1)


def main():
    parser = argparse.ArgumentParser(
        description="Seed demo data for FastAPI assignment."
    )
    parser.add_argument("--reset", action="store_true", help="Reset/seed the data")
    args = parser.parse_args()

    if args.reset:
        seed_users()
    else:
        print("Run with --reset to seed data.")


if __name__ == "__main__":
    main()
