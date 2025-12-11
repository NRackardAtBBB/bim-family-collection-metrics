# BIM Family Collection Metrics

This project automates the management of BIM (Building Information Modeling) family collections. It includes tools for scanning directories to track file movements and using AI to propose standardized names for Revit families.

## Features

- **File Scanner**: Scans specified "Old" and "New" directories to identify moved or renamed families.
- **Notion Integration**: Syncs family data with a Notion database, updating locations and status.
- **GuardianDB Integration**: Connects to a SQL database (Guardian) to cross-reference family data.
- **AI Renamer**: Uses Anthropic's Claude to propose standardized names for families based on a defined naming convention.

## Project Structure

```
├── main.py                 # Entry point for the File Scanner and Location Updater
├── propose_names.py        # Entry point for the AI Renamer
├── src/                    # Core application logic
│   ├── config.py           # Configuration and environment variable management
│   ├── scanner.py          # File scanning logic
│   ├── guardian.py         # SQL Database interaction
│   ├── notion_integration.py # Notion API interaction
│   ├── ai_renamer.py       # AI renaming logic
│   ├── logger.py           # Logging configuration
│   └── PROMPT.MD           # System prompt and rules for AI renaming
├── tests/                  # Test scripts
│   ├── test_ai.py          # Tests for AI connection and renaming
│   └── test_notion.py      # Tests for Notion API connection
├── tools/                  # Diagnostic and utility scripts
│   ├── diagnose.py         # Checks ODBC drivers and Notion client
│   ├── get_database_properties.py # Inspects Notion database schema
│   └── inspect_schema.py   # Inspects SQL database schema
├── logs/                   # Application logs
└── requirements.txt        # Python dependencies
```

## Setup

1.  **Clone the repository.**
2.  **Install dependencies:**
    ```bash
    pip install -r requirements.txt
    ```
3.  **Configure Environment Variables:**
    Create a `.env` file in the root directory with the following variables:

    ```ini
    # SQL Database Configuration
    SQL_SERVER=your_server
    SQL_DATABASE=your_database
    SQL_USERNAME=your_username
    SQL_PASSWORD=your_password
    SQL_DRIVER={ODBC Driver 17 for SQL Server}

    # Notion Configuration
    NOTION_API_KEY=your_notion_api_key
    NOTION_DATABASE_ID=your_notion_database_id

    # Anthropic Configuration (for AI Renamer)
    ANTHROPIC_API_KEY=your_anthropic_api_key

    # Directory Configuration (Comma-separated paths)
    OLD_DIRECTORIES=C:\Path\To\Old\Lib,C:\Another\Old\Lib
    NEW_DIRECTORIES=C:\Path\To\New\Lib
    ```

## Usage

### 1. Scan and Update Locations
Run the main script to scan directories and update the Notion database with current file locations.

```bash
python main.py
```

### 2. Propose New Names (AI)
Run the renaming script to fetch families from Notion that need renaming and generate proposals using AI.

```bash
python propose_names.py
```

The naming rules are defined in `src/PROMPT.MD`.

## Testing & Diagnostics

- **Test Notion Connection:**
    ```bash
    python tests/test_notion.py
    ```
- **Test AI Connection:**
    ```bash
    python tests/test_ai.py
    ```
- **Diagnose Environment (ODBC/Notion):**
    ```bash
    python tools/diagnose.py
    ```
