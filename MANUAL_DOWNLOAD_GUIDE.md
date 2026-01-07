# Manual Replay Download Guide

The spawningtool.com API currently returns 403 errors, so you'll need to download replays manually.

## Method 1: spawningtool.com (Recommended)

1. Visit https://spawningtool.com/replays/
2. Use filters to find pro TvZ replays:
   - Click "Filters"
   - Set Matchup: "TvZ" or "ZvT"
   - Set League: "Master" or "Grandmaster"
   - Set Game Version: Latest patch
3. Click on individual replays and download them
4. Save all `.SC2Replay` files to the `replays/` directory

**Target**: Download 50-100 replays for a good dataset

## Method 2: sc2replays.com

1. Visit https://sc2replays.com/
2. Browse or search for professional replays
3. Filter by:
   - Terran vs Zerg matchup
   - High-level players
   - Recent patches
4. Download and save to `replays/` directory

## Method 3: Use Your Own Replays

If you play StarCraft 2, you can use your own replays:

**Windows**: `C:\Users\[YourUsername]\Documents\StarCraft II\Accounts\[AccountID]\[RegionID]\Replays\Multiplayer\`

**Mac**: `~/Library/Application Support/Blizzard/StarCraft II/Accounts/[AccountID]/[RegionID]/Replays/Multiplayer/`

**Linux**: `~/.wine/drive_c/users/[username]/My Documents/StarCraft II/Accounts/[AccountID]/[RegionID]/Replays/Multiplayer/`

Copy `.SC2Replay` files to the `replays/` directory.

## Method 4: Professional Tournament Replays

Search for:
- GSL (Global StarCraft League) replay packs
- IEM (Intel Extreme Masters) replays
- DreamHack replays
- ESL replays

These are often released publicly after tournaments.

## After Downloading

Once you have replays in the `replays/` directory:

1. Parse them:
   ```bash
   python replay_parser.py replays/ replays_dataset.json
   ```

2. Validate the dataset:
   ```bash
   python validate_dataset.py replays_dataset.json
   ```

## Quick Test with a Single Replay

To test the parser with just one replay:

1. Download any single `.SC2Replay` file
2. Place it in `replays/` directory
3. Run:
   ```bash
   python replay_parser.py replays/your_replay.SC2Replay
   ```

This will print the extracted features to the console so you can verify it's working.
