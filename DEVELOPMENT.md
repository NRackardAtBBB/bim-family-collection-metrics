## Overview

This script will automatically populate the [](https://www.notion.so/e561580beff2432395b0ef2db491dd6f?pvs=21) database (a Notion database) by scanning file directories and querying the Guardian database for usage metadata.

**Database Schema:**

- **Family Name** (Title): The name of the Revit family file
- **Category** (Select): The category/subdirectory where the family is stored
- **Current Location** (Text): Full file path in the old location
- **New Location** (Text): Full file path in the new location
- **File Size** (Text): Size of the family file
- **Project of Origin** (Text): Name of the model/project where the family was first/last loaded
- **User Loaded** (Text): Username of the person who loaded the family
- **Date Loaded** (Date): Timestamp when the family was loaded into the model
- **Review Status** (Select): Current review status (default: "Pending")
- **Comments** (Text): System-generated notes regarding duplicate sources or ambiguous matches

## Script Workflow

### 1. File Discovery and Matching

**Inputs:**

- `old_directories`: List of directory paths to scan (old location)
- `new_directories`: List of directory paths to scan (new location)

**Process:**

- Recursively scan all directories in `old_directories` for `.rfa` files
- For each `.rfa` file found in old location:
    - Extract the filename
    - Recursively search `new_directories` for a file with the same name
    - If found in both locations, add to processing queue

**Data Captured:**

- **Family Name**: Filename (without .rfa extension)
- **Current Location**: Full file path in old location
- **New Location**: Full file path in new location
- **Category**: Subdirectory name where the file exists in new location (immediate parent folder)
- **File Size**: File size from filesystem

### 2. Edge Case Handling

**One Old Family → Multiple New Families (Ambiguous Match)**

If a single file in the old location matches *multiple* files in the new location (e.g., `Old/Chair.rfa` matches both `New/Arch/Chair.rfa` and `New/Int/Chair.rfa`):

- Create a separate database entry for **each** match found in the new location.
- **Comments:** Set to "Ambiguous Match: Found [Count] copies in new locations."
- **Review Status:** Flag as "Pending" or "Warning" for manual review.

**Multiple Old Families → One New Family (Redundant Source)**

If the same file exists in multiple old locations but matches a single new file (e.g., `Old/Lib1/Chair.rfa` and `Old/Lib2/Chair.rfa` both match `New/Chair.rfa`):

- Create a separate database entry for **each** old file instance to preserve its unique history (origin, user, date).
- **Comments:** Set to "Duplicate Source: Also found in [Other Old Location]" (requires pre-scanning or post-processing to identify duplicates).

### 3. Guardian Database Query

**Goal:** Extract "Family Load" events to determine Project of Origin, User, and Date.

**Connection Details:**

- **Server**: [`guardiantech-us-east.database.windows.net`](http://guardiantech-us-east.database.windows.net)
- **Database**: `guardian-backstage-us-east-shared-BPXH`
- **Authentication**: Use appropriate credentials (e.g., Azure AD or SQL Login).

**Relevant Tables & Schema:**

- **`dbo.UserEvents_725`** (Events): User actions (CommandName, EventDate, Username).
- **`dbo.UserEvents_AddedElements_725`** (Added Elements): Details on elements added (FamilyName, CategoryName).
- **`dbo.ProjectSession_725`** (Sessions): Links events/changes to projects.
- **`dbo.ProjectFeedProjects_725`** (Projects): Project metadata (ProjectName).
- **`dbo.SubFamilyChangeRecordsV2_725`** (Family Source Info): **Crucial for path matching.** Contains `FamilyFilePath` and `FamilyNameInMainProject`.
- **`dbo.ChangesetV2_725`** (Changeset Info): Links changes to sessions.

**Query Logic (Strategy B - Family Sources):**

Since we have the file path from Step 1, we will use **Strategy B** to match the specific file source.

1. **Select**: Family Name, File Path, Project Name, User, Date.
2. **From**: `dbo.SubFamilyChangeRecordsV2_725` (alias `sfcr`).
3. **Join**:
    - `dbo.ChangesetV2_725` (alias `cs`) on `sfcr.ChangesetId = cs.ChangesetId`.
    - `dbo.ProjectSession_725` (alias `ps`) on `cs.ProjectSessionGuid = ps.ProjectSessionId`.
    - `dbo.ProjectFeedProjects_725` (alias `pfp`) on `ps.ProjectGuid = pfp.ProjectCookieGuid`.
4. **Filter**: `sfcr.FamilyFilePath` = [Current Location Path]

**Backup Logic (Strategy A - User Actions):**

If no path match is found, fallback to searching by Family Name using `UserEvents` and `AddedElements` to find general usage statistics.

### 4. Notion API Integration

**Setup Requirements:**

1. **Create Integration:** Go to [`https://www.notion.so/my-integrations`](https://www.notion.so/my-integrations), create a new internal integration, and copy the "Internal Integration Secret" (API Key).
2. **Share Database:** Open the [](https://www.notion.so/e561580beff2432395b0ef2db491dd6f?pvs=21) database in Notion, click the `...` menu, select "Connections", and add your new integration.
3. **Get Database ID:** Copy the database ID from the URL (the 32-character string between the workspace name and the `?`).

**Python Implementation:**

- **Library:** `pip install notion-client`
- **Initialization:**

```python
from notion_client import Client
notion = Client(auth=config["notion"]["api_key"])
```

- **Create Page Logic:**

```python
def create_family_entry(data):
    notion.pages.create(
        parent={"database_id": config["notion"]["database_id"]},
        properties={
            "Family Name": {"title": [{"text": {"content": data["filename"]}}]},
            "Category": {"select": {"name": data["category"]}},
            "Current Location": {"rich_text": [{"text": {"content": data["old_path"]}}]},
            "New Location": {"rich_text": [{"text": {"content": data["new_path"]}}]},
            "File Size": {"rich_text": [{"text": {"content": data["size"]}}]},
            "Project of Origin": {"rich_text": [{"text": {"content": data["project"]}}]},
            "User Loaded": {"rich_text": [{"text": {"content": data["user"]}}]},
            "Date Loaded": {"date": {"start": data["date"]}},
            "Review Status": {"select": {"name": data["status"]}},
            "Comments": {"rich_text": [{"text": {"content": data["comments"]}}]}
        }
    )
```

## Implementation Notes

### Error Handling

- Log families found in old location but not in new location
- Log families with no Guardian database records
- Handle file permission errors
- Validate file paths exist before writing to Notion

### Batch Processing

- Consider batch size for Notion API calls (avoid rate limits)
- Implement progress logging
- Option to do a dry run (preview without writing)

## Configuration File Structure

```python
config = {
    "old_directories": [
        "//server/path/to/old/families",
        "//server/path/to/old/families2"
    ],
    "new_directories": [
        "//server/path/to/new/families"
    ],
    "guardian_db": {
        "server": "[guardiantech-us-east.database.windows.net](http://guardiantech-us-east.database.windows.net)",
        "database": "guardian-backstage-us-east-shared-BPXH",
        "query_strategy_b": "SELECT sfcr.FamilyNameInMainProject, pfp.ProjectName, sfcr.TransactionDate FROM dbo.SubFamilyChangeRecordsV2_725 sfcr JOIN ... WHERE sfcr.FamilyFilePath = ?"
    },
    "notion": {
        "api_key": "secret_...",
        "database_id": "..."
    }
}
```

## Next Steps

- [ ]  Verify access to [`guardiantech-us-east.database.windows.net`](http://guardiantech-us-east.database.windows.net)
- [ ]  Set up Python environment with required libraries (notion-client, pathlib, pyodbc/pymssql)
- [ ]  Create configuration file with actual directory paths
- [ ]  Implement file scanning logic
- [ ]  Implement Guardian database query logic (Strategy B first)
- [ ]  Implement Notion API integration
- [ ]  Test with small sample dataset
- [ ]  Run full population script