# Neat Pulse Room Location Updater

A Python tool to manage room locations in Neat Pulse. Allows you to:
- List all locations in your organization
- Export rooms to a CSV file
- Bulk update room locations from a CSV file

## Prerequisites

- Python 3.8 or higher
- Neat Pulse API key
- Organization ID from Neat Pulse

## Installation

### Mac

1. Open Terminal

2. Navigate to the project folder:
   ```bash
   cd /path/to/pulseRoomLocationUpdate
   ```

3. Create a virtual environment:
   ```bash
   python3 -m venv venv
   ```

4. Activate the virtual environment:
   ```bash
   source venv/bin/activate
   ```

5. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

6. Create your environment file:
   ```bash
   cp .env.example .env
   ```

7. Edit the `.env` file with your credentials:
   ```bash
   nano .env
   ```
   Or use any text editor to add your `ORG_ID` and `API_KEY`.

### Windows (PC)

1. Open Command Prompt or PowerShell

2. Navigate to the project folder:
   ```cmd
   cd C:\path\to\pulseRoomLocationUpdate
   ```

3. Create a virtual environment:
   ```cmd
   python -m venv venv
   ```

4. Activate the virtual environment:

   **Command Prompt:**
   ```cmd
   venv\Scripts\activate.bat
   ```

   **PowerShell:**
   ```powershell
   venv\Scripts\Activate.ps1
   ```

   > If you get a PowerShell execution policy error, run:
   > ```powershell
   > Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
   > ```

5. Install dependencies:
   ```cmd
   pip install -r requirements.txt
   ```

6. Create your environment file:
   ```cmd
   copy .env.example .env
   ```

7. Edit the `.env` file with Notepad or any text editor:
   ```cmd
   notepad .env
   ```
   Add your `ORG_ID` and `API_KEY`.

## Configuration

Edit the `.env` file with your Neat Pulse credentials:

```
ORG_ID=your_organization_id_here
API_KEY=your_api_key_here
```

## Usage

### Running the Tool

**Mac:**
```bash
python3 updateLocations.py
```

**Windows:**
```cmd
python updateLocations.py
```

### Menu Options

#### Option 1: List Locations
Displays a table of all locations in your organization with their names and IDs. Use this to find the Location IDs you need for updating rooms.

#### Option 2: Get Rooms (Export to CSV)
Fetches all rooms from your organization and exports them to a CSV file named `rooms_YYYYMMDD_HHMMSS.csv`. The CSV contains:
- Room Name
- Room ID
- Location ID (blank - fill this in)

#### Option 3: Update Locations (from CSV)
1. Shows all CSV files in the current directory
2. Select the CSV file you prepared
3. The tool updates each room with the new location ID
4. Displays a summary of successful and failed updates

### Workflow Example

1. **Run the tool and select Option 1** to list all locations and note the Location IDs you need.

2. **Select Option 2** to export all rooms to a CSV file.

3. **Edit the CSV file** in Excel, Google Sheets, or any spreadsheet application:
   - Fill in the "Location ID" column for rooms you want to update
   - Optionally update the "Room Name" column to rename rooms
   - Leave "Location ID" blank for rooms you don't want to change

4. **Save the CSV file** (keep it in CSV format).

5. **Run Option 3** and select your edited CSV file to apply the updates.

## Rate Limiting

The tool automatically limits API requests to 20 per second to comply with API rate limits.

## Troubleshooting

### "ORG_ID not set" or "API_KEY not set" error
- Ensure you created the `.env` file from `.env.example`
- Verify the file contains valid values (no extra spaces or quotes around values)

### "Failed to fetch" errors
- Verify your API key is valid and has the correct permissions
- Check your internet connection
- Ensure the ORG_ID matches your organization

### CSV file not found
- Make sure the CSV file is in the same directory as the script
- Run Option 2 first to generate a rooms CSV

### PowerShell execution policy error (Windows)
Run this command to allow script execution:
```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

## File Structure

```
pulseRoomLocationUpdate/
├── updateLocations.py    # Main script
├── requirements.txt      # Python dependencies
├── .env.example          # Example environment file
├── .env                  # Your configuration (create this)
├── README.md             # This file
└── rooms_*.csv           # Generated room export files
```

## License

Internal use only.
