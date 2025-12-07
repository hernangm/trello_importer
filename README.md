# Trello Card Importer

A Python script to import cards from a JSON file into a Trello list. Supports bulk import of cards with descriptions, labels, checklists, and comments.

## Features

- Import multiple cards from a JSON file to a Trello list
- Support for card descriptions, labels, checklists, and comments
- Secure credential management via text file
- Command-line parameter overrides for credentials
- Input validation for API parameters
- Rate limiting to respect Trello API limits

## Prerequisites

- Python 3.6 or higher
- pip (Python package installer)

## Installation

1. Clone or download this repository

2. Install required Python packages:
```bash
pip install json5 requests
```

## Configuration

### Setting up Credentials

1. Copy the example secrets file:
```bash
cp secrets.example.txt secrets.txt
```

2. Edit `secrets.txt` and fill in your Trello credentials:
```
API_KEY=your_api_key_here
TOKEN=your_token_here
LIST_ID=your_target_list_id_here
```

### Getting Trello Credentials

- **API Key**: Visit https://trello.com/app-key to get your API key
- **Token**: Click the "Token" link on the API key page to generate a token
- **List ID**:
  1. Open your Trello board in a browser
  2. Open a card in the target list
  3. Add `.json` to the URL and press Enter
  4. Find the `idList` value in the JSON response

## Usage

### Basic Usage

Import cards from a JSON file using credentials from `secrets.txt`:

```bash
python import_to_trello.py path/to/your/file.json
```

### Command-Line Options

Override credentials with command-line arguments:

```bash
# Override API key and token
python import_to_trello.py data.json --api-key YOUR_KEY --token YOUR_TOKEN

# Override only the list ID (useful for importing to different lists)
python import_to_trello.py data.json --list-id DIFFERENT_LIST_ID

# Override all credentials
python import_to_trello.py data.json --api-key KEY --token TOKEN --list-id LIST
```

### Get Help

```bash
python import_to_trello.py --help
```

## JSON File Format

The input JSON file should follow this structure:

```json
{
  "lists": [
    {
      "name": "Backlog",
      "cards": [
        {
          "name": "Card Title",
          "desc": "Card description goes here",
          "labels": ["Label1", "Label2"],
          "checklists": [
            {
              "name": "Checklist Name",
              "items": ["Item 1", "Item 2", "Item 3"]
            }
          ],
          "comments": [
            "This is a comment",
            "This is another comment"
          ]
        }
      ]
    }
  ]
}
```

### Field Descriptions

- **lists**: Array of list objects
  - **name**: Must include a list named "Backlog" (case-insensitive)
  - **cards**: Array of card objects to import
    - **name**: (Required) Card title
    - **desc**: (Optional) Card description
    - **labels**: (Optional) Array of label names that exist on the target board
    - **checklists**: (Optional) Array of checklist objects
      - **name**: Checklist title
      - **items**: Array of checklist item text
    - **comments**: (Optional) Array of comment text strings

## Validation

The script validates:
- All credentials are at least 10 characters long
- Credentials contain only valid characters (alphanumeric and underscores)
- The secrets file exists and is properly formatted
- Required fields are present in the JSON file

## Security

- **Never commit** `secrets.txt` or `config.py` to version control
- Both files are included in `.gitignore` by default
- Use command-line arguments only in secure environments
- Keep your API key and token confidential

## Error Handling

The script will:
- Exit with an error if credentials are missing or invalid
- Skip labels that don't exist on the target board (with a warning)
- Raise an error if the "Backlog" list is not found in the JSON
- Display HTTP errors if Trello API requests fail

## Rate Limiting

The script includes a 0.5-second delay between card imports to respect Trello's API rate limits.

## Troubleshooting

### "Secrets file not found"
- Ensure `secrets.txt` exists in the same directory as the script
- Copy `secrets.example.txt` to `secrets.txt` and fill in your credentials

### "Label not found on board"
- The label name in your JSON doesn't match any labels on your Trello board
- Create the label in Trello first, or remove it from the JSON

### "Validation errors"
- Check that your credentials are correctly formatted
- Ensure all credentials are at least 10 characters long

### HTTP 401 Unauthorized
- Your API key or token is invalid
- Generate a new token from https://trello.com/app-key

### HTTP 404 Not Found
- The LIST_ID is incorrect
- Verify the list ID from a card's JSON (add `.json` to a card URL)

## Files

- `import_to_trello.py` - Main script
- `config.py` - Configuration loader (auto-generated, not committed)
- `secrets.txt` - Your credentials (not committed)
- `secrets.example.txt` - Template for secrets file
- `config.example.py` - Alternative Python-based config template
- `.gitignore` - Excludes sensitive files from version control

## License

This project is provided as-is for personal or commercial use.

## Contributing

Feel free to submit issues or pull requests for improvements.
