#!/usr/bin/env python3
"""
Neat Pulse Room Location Updater

A tool to manage room locations in Neat Pulse.
- List all locations
- Export rooms to CSV
- Update room locations from CSV
"""

import csv
import os
import sys
import time
from pathlib import Path

import requests
from dotenv import load_dotenv
from ratelimit import limits, sleep_and_retry
from tabulate import tabulate

# Load environment variables
load_dotenv()

# Configuration
ORG_ID = os.getenv("ORG_ID")
API_KEY = os.getenv("API_KEY")
BASE_URL = "https://api.pulse.neat.no/v1"

# Rate limiting: 20 requests per second
CALLS_PER_SECOND = 20
ONE_SECOND = 1


def get_headers():
    """Return headers for API requests."""
    return {
        "Authorization": f"Bearer {API_KEY}",
        "Content-Type": "application/json",
        "Accept": "application/json"
    }


def check_config():
    """Verify environment variables are set."""
    if not ORG_ID:
        print("Error: ORG_ID not set in .env file")
        sys.exit(1)
    if not API_KEY:
        print("Error: API_KEY not set in .env file")
        sys.exit(1)


@sleep_and_retry
@limits(calls=CALLS_PER_SECOND, period=ONE_SECOND)
def api_request(method, endpoint, json_data=None):
    """Make a rate-limited API request."""
    url = f"{BASE_URL}/orgs/{ORG_ID}{endpoint}"

    try:
        if method == "GET":
            response = requests.get(url, headers=get_headers(), timeout=30)
        elif method == "PUT":
            response = requests.put(url, headers=get_headers(), json=json_data, timeout=30)
        else:
            raise ValueError(f"Unsupported method: {method}")

        response.raise_for_status()
        return response.json() if response.text else {}

    except requests.exceptions.HTTPError as e:
        print(f"HTTP Error: {e}")
        print(f"Response: {e.response.text if e.response else 'No response'}")
        return None
    except requests.exceptions.RequestException as e:
        print(f"Request Error: {e}")
        return None


def list_locations():
    """List all locations in the organization."""
    print("\nFetching locations...")

    data = api_request("GET", "/locations")

    if data is None:
        print("Failed to fetch locations.")
        return

    # Handle different response formats
    locations = data if isinstance(data, list) else data.get("data", data.get("locations", []))

    if not locations:
        print("No locations found.")
        return

    # Prepare table data
    table_data = []
    for loc in locations:
        loc_id = loc.get("id") or loc.get("locationId")
        loc_name = loc.get("name") or loc.get("locationName", "N/A")
        table_data.append([loc_name, loc_id])

    # Sort by name
    table_data.sort(key=lambda x: x[0].lower() if x[0] else "")

    print("\n" + tabulate(table_data, headers=["Location Name", "Location ID"], tablefmt="grid"))
    print(f"\nTotal locations: {len(table_data)}")


def get_rooms():
    """Get all rooms and export to CSV."""
    print("\nFetching rooms...")

    data = api_request("GET", "/rooms")

    if data is None:
        print("Failed to fetch rooms.")
        return

    # Handle different response formats
    rooms = data if isinstance(data, list) else data.get("data", data.get("rooms", []))

    if not rooms:
        print("No rooms found.")
        return

    # Generate filename with timestamp
    timestamp = time.strftime("%Y%m%d_%H%M%S")
    filename = f"rooms_{timestamp}.csv"

    # Write CSV
    with open(filename, "w", newline="", encoding="utf-8") as csvfile:
        writer = csv.writer(csvfile)
        writer.writerow(["Room Name", "Room ID", "Location ID"])

        for room in rooms:
            room_id = room.get("id") or room.get("roomId")
            room_name = room.get("name") or room.get("roomName", "")
            # Leave Location ID blank for user to fill in
            writer.writerow([room_name, room_id, ""])

    print(f"\nExported {len(rooms)} rooms to: {filename}")
    print("\nNext steps:")
    print("1. Open the CSV file")
    print("2. Fill in the 'Location ID' column for rooms you want to update")
    print("3. Run option 3 to update the locations")


def find_csv_files():
    """Find all CSV files in the current directory."""
    csv_files = list(Path(".").glob("*.csv"))
    return sorted(csv_files, key=lambda x: x.stat().st_mtime, reverse=True)


def update_locations():
    """Update room locations from a CSV file."""
    csv_files = find_csv_files()

    if not csv_files:
        print("\nNo CSV files found in the current directory.")
        print("Run option 2 first to generate a rooms CSV.")
        return

    # Display CSV files
    print("\nAvailable CSV files:")
    for i, f in enumerate(csv_files, 1):
        mod_time = time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(f.stat().st_mtime))
        print(f"  {i}. {f.name} (modified: {mod_time})")

    # Get user selection
    while True:
        try:
            choice = input("\nSelect CSV file number (or 'q' to cancel): ").strip()
            if choice.lower() == 'q':
                return

            idx = int(choice) - 1
            if 0 <= idx < len(csv_files):
                selected_file = csv_files[idx]
                break
            else:
                print("Invalid selection. Please try again.")
        except ValueError:
            print("Please enter a valid number.")

    print(f"\nProcessing: {selected_file.name}")

    # Read CSV and process updates
    success_count = 0
    fail_count = 0
    failed_rooms = []
    skipped_count = 0

    with open(selected_file, "r", newline="", encoding="utf-8") as csvfile:
        reader = csv.DictReader(csvfile)

        # Validate headers
        required_headers = {"Room Name", "Room ID", "Location ID"}
        if not required_headers.issubset(set(reader.fieldnames or [])):
            print(f"Error: CSV must have headers: {', '.join(required_headers)}")
            return

        rows = list(reader)

    total_rows = len(rows)
    print(f"Found {total_rows} rows in CSV")

    for i, row in enumerate(rows, 1):
        room_name = row.get("Room Name", "").strip()
        room_id = row.get("Room ID", "").strip()
        location_id = row.get("Location ID", "").strip()

        # Skip rows without location ID
        if not location_id:
            skipped_count += 1
            continue

        if not room_id:
            print(f"  Skipping row {i}: Missing Room ID")
            skipped_count += 1
            continue

        # Validate IDs are numeric
        try:
            room_id_int = int(room_id)
            location_id_int = int(location_id)
        except ValueError:
            print(f"  Skipping row {i}: Invalid Room ID or Location ID (must be integers)")
            skipped_count += 1
            continue

        # Prepare update payload
        payload = {
            "locationId": location_id_int,
            "name": room_name
        }

        # Make API request
        print(f"  [{i}/{total_rows}] Updating room '{room_name}' (ID: {room_id})...", end=" ")

        result = api_request("PUT", f"/rooms/{room_id_int}", payload)

        if result is not None:
            print("OK")
            success_count += 1
        else:
            print("FAILED")
            fail_count += 1
            failed_rooms.append({"name": room_name, "id": room_id, "location_id": location_id})

    # Print summary
    print("\n" + "=" * 50)
    print("UPDATE SUMMARY")
    print("=" * 50)
    print(f"Total rows processed: {total_rows}")
    print(f"Successful updates:   {success_count}")
    print(f"Failed updates:       {fail_count}")
    print(f"Skipped (no loc ID):  {skipped_count}")

    if failed_rooms:
        print("\nFailed rooms:")
        for room in failed_rooms:
            print(f"  - {room['name']} (ID: {room['id']}, Location ID: {room['location_id']})")


def main_menu():
    """Display main menu and handle user input."""
    while True:
        print("\n" + "=" * 50)
        print("NEAT PULSE ROOM LOCATION UPDATER")
        print("=" * 50)
        print("\n1. List locations")
        print("2. Get rooms (export to CSV)")
        print("3. Update locations (from CSV)")
        print("4. Exit")

        choice = input("\nSelect an option (1-4): ").strip()

        if choice == "1":
            list_locations()
        elif choice == "2":
            get_rooms()
        elif choice == "3":
            update_locations()
        elif choice == "4":
            print("\nGoodbye!")
            sys.exit(0)
        else:
            print("\nInvalid option. Please select 1-4.")


def main():
    """Main entry point."""
    print("\nNeat Pulse Room Location Updater")
    print("-" * 35)

    check_config()
    print(f"Organization ID: {ORG_ID}")
    print("API Key: ****" + API_KEY[-4:] if len(API_KEY) > 4 else "****")

    main_menu()


if __name__ == "__main__":
    main()
