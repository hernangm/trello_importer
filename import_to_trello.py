import json5
import requests
import sys
import time
import argparse
from config import API_KEY, TOKEN, LIST_ID

# ============================
# CONFIGURATION
# ============================

TRELLO_BASE_URL = "https://api.trello.com/1"

# Global variables that can be overridden by command-line arguments
api_key = API_KEY
token = TOKEN
list_id = LIST_ID

# ============================
# HELPERS
# ============================

def get_board_labels():
    """Fetch all labels from the board to map label names to IDs."""
    # First get the board ID from the list
    url = f"{TRELLO_BASE_URL}/lists/{list_id}/board"
    params = {"key": api_key, "token": token}
    response = requests.get(url, params=params)
    response.raise_for_status()
    board_id = response.json()["id"]

    # Get all labels for the board
    url = f"{TRELLO_BASE_URL}/boards/{board_id}/labels"
    response = requests.get(url, params=params)
    response.raise_for_status()
    return response.json()


def create_card(card_name, card_desc, label_ids=None):
    url = f"{TRELLO_BASE_URL}/cards"
    params = {
        "key": api_key,
        "token": token,
        "idList": list_id,
        "name": card_name,
        "desc": card_desc
    }

    if label_ids:
        params["idLabels"] = ",".join(label_ids)

    response = requests.post(url, params=params)
    response.raise_for_status()
    return response.json()["id"]


def create_checklist(card_id, checklist):
    url = f"{TRELLO_BASE_URL}/checklists"
    params = {
        "key": api_key,
        "token": token,
        "idCard": card_id,
        "name": checklist["name"]
    }

    response = requests.post(url, params=params)
    response.raise_for_status()
    checklist_id = response.json()["id"]

    for item in checklist.get("items", []):
        item_url = f"{TRELLO_BASE_URL}/checklists/{checklist_id}/checkItems"
        item_params = {
            "key": api_key,
            "token": token,
            "name": item
        }
        requests.post(item_url, params=item_params).raise_for_status()


def create_comment(card_id, comment_text):
    url = f"{TRELLO_BASE_URL}/cards/{card_id}/actions/comments"
    params = {
        "key": api_key,
        "token": token,
        "text": comment_text
    }

    response = requests.post(url, params=params)
    response.raise_for_status()


# ============================
# MAIN IMPORT FUNCTION
# ============================

def import_cards(json_file_path):
    print(f"\n{'='*60}")
    print(f"Starting import from: {json_file_path}")
    print(f"{'='*60}\n")

    # Load JSON file
    print("📄 Loading JSON file...")
    with open(json_file_path, "r", encoding="utf-8") as f:
        data = json5.load(f)
    print("✓ JSON file loaded successfully\n")

    # Find backlog list
    print("🔍 Searching for 'Backlog' list...")
    backlog = None
    for lst in data["lists"]:
        if lst["name"].lower() == "backlog":
            backlog = lst
            break

    if not backlog:
        raise ValueError("Backlog list not found in JSON file.")

    total_cards = len(backlog["cards"])
    print(f"✓ Found {total_cards} card(s) to import\n")

    # Fetch board labels once
    print("🏷️  Fetching board labels...")
    board_labels = get_board_labels()
    label_map = {label["name"]: label["id"] for label in board_labels if label.get("name")}
    print(f"✓ Found {len(label_map)} label(s) on board\n")

    print(f"{'='*60}")
    print("Starting card import...")
    print(f"{'='*60}\n")

    # Import cards with progress tracking
    for idx, card in enumerate(backlog["cards"], 1):
        print(f"[{idx}/{total_cards}] Creating card: '{card['name']}'")

        # Map label names to IDs
        label_ids = []
        labels_to_add = card.get("labels", [])
        if labels_to_add:
            print(f"  ├─ Labels: {len(labels_to_add)} requested")
            for label_name in labels_to_add:
                if label_name in label_map:
                    label_ids.append(label_map[label_name])
                else:
                    print(f"  │  ⚠️  Warning: Label '{label_name}' not found, skipping")
            if label_ids:
                print(f"  │  ✓ Added {len(label_ids)} label(s)")

        # Create the card
        card_id = create_card(
            card_name=card["name"],
            card_desc=card.get("desc", ""),
            label_ids=label_ids
        )
        print(f"  ├─ ✓ Card created (ID: {card_id})")

        # Create checklists if present
        checklists = card.get("checklists", [])
        if checklists:
            print(f"  ├─ Checklists: {len(checklists)}")
            for checklist in checklists:
                create_checklist(card_id, checklist)
                item_count = len(checklist.get("items", []))
                print(f"  │  ✓ Added '{checklist['name']}' with {item_count} item(s)")

        # Create comments if present
        comments = card.get("comments", [])
        if comments:
            print(f"  ├─ Comments: {len(comments)}")
            for comment in comments:
                create_comment(card_id, comment)
            print(f"  │  ✓ Added {len(comments)} comment(s)")

        print(f"  └─ ✓ Card '{card['name']}' completed\n")

        # Avoid Trello rate limits
        time.sleep(0.5)

    print(f"{'='*60}")
    print(f"✓ Successfully imported {total_cards} card(s)!")
    print(f"{'='*60}\n")


# ============================
# VALIDATION
# ============================

def validate_parameters(key, tok, lst_id):
    """Validate API parameters."""
    errors = []

    if not key or len(key) < 10:
        errors.append("API_KEY must be at least 10 characters")

    if not tok or len(tok) < 10:
        errors.append("TOKEN must be at least 10 characters")

    if not lst_id or len(lst_id) < 10:
        errors.append("LIST_ID must be at least 10 characters")

    # Basic format validation
    if key and not key.replace('_', '').isalnum():
        errors.append("API_KEY contains invalid characters")

    if tok and not tok.replace('_', '').isalnum():
        errors.append("TOKEN contains invalid characters")

    if lst_id and not lst_id.isalnum():
        errors.append("LIST_ID contains invalid characters")

    if errors:
        print("Validation errors:")
        for error in errors:
            print(f"  - {error}")
        sys.exit(1)


# ============================
# ENTRY POINT
# ============================

def parse_arguments():
    """Parse command-line arguments."""
    parser = argparse.ArgumentParser(
        description='Import cards from JSON file to Trello',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog='''
Examples:
  %(prog)s data.json
  %(prog)s data.json --api-key YOUR_KEY --token YOUR_TOKEN
  %(prog)s data.json --list-id ALTERNATE_LIST_ID
        '''
    )

    parser.add_argument(
        'json_file',
        help='Path to the JSON file containing cards to import'
    )

    parser.add_argument(
        '--api-key',
        help='Trello API key (overrides secrets.txt)',
        default=None
    )

    parser.add_argument(
        '--token',
        help='Trello API token (overrides secrets.txt)',
        default=None
    )

    parser.add_argument(
        '--list-id',
        help='Trello list ID (overrides secrets.txt)',
        default=None
    )

    return parser.parse_args()


if __name__ == "__main__":
    args = parse_arguments()

    # Override global variables with command-line arguments if provided
    if args.api_key:
        api_key = args.api_key
        print("Using API key from command-line argument")

    if args.token:
        token = args.token
        print("Using token from command-line argument")

    if args.list_id:
        list_id = args.list_id
        print("Using list ID from command-line argument")

    # Validate all parameters
    validate_parameters(api_key, token, list_id)

    # Import cards
    import_cards(args.json_file)
