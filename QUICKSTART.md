# Quick Start Guide

Get up and running with the SC2 replay parser in 5 minutes!

## Step 1: Setup (1 minute)

```bash
# Activate virtual environment
source venv/bin/activate

# Verify installation
python test_parser.py
```

You should see: ✅ All tests passed!

## Step 2: Get Replays (2-3 minutes)

### Quick Option: Use Your Own Replays

If you play SC2, copy some replays from your game folder:

**Mac**:
```bash
cp ~/Library/Application\ Support/Blizzard/StarCraft\ II/Accounts/*/*/Replays/Multiplayer/*.SC2Replay replays/
```

**Windows** (in PowerShell):
```powershell
Copy-Item "$env:USERPROFILE\Documents\StarCraft II\Accounts\*\*\Replays\Multiplayer\*.SC2Replay" replays\
```

**Linux**:
```bash
cp ~/.wine/drive_c/users/*/My\ Documents/StarCraft\ II/Accounts/*/*/Replays/Multiplayer/*.SC2Replay replays/
```

### Manual Option: Download Pro Replays

1. Go to https://spawningtool.com/replays/
2. Filter for TvZ, Master+ league
3. Download 5-10 replays to test
4. Save them to `replays/` directory

See [MANUAL_DOWNLOAD_GUIDE.md](MANUAL_DOWNLOAD_GUIDE.md) for more options.

## Step 3: Parse Replays (1 minute)

Parse all replays and create dataset:

```bash
python replay_parser.py replays/ replays_dataset.json
```

Test with a single replay first:

```bash
python replay_parser.py replays/your_first_replay.SC2Replay
```

## Step 4: Validate Results (1 minute)

Check that extracted data looks good:

```bash
python validate_dataset.py replays_dataset.json
```

## Expected Output

You should see:
- Statistics about your dataset (number of replays, average game length, etc.)
- Validation results (clean replays, warnings, issues)
- ✅ Dataset looks good!

## What's in the Dataset?

Your `replays_dataset.json` now contains:
- Player names and races
- Game winners and matchups
- Worker counts at 4, 6, and 8 minutes
- First expansion timings
- Tech building timings (Barracks, Factory, Pool, etc.)

## Example Output

```json
{
  "basic_info": {
    "players": [
      {"name": "Maru", "race": "Terran", "result": "Win"},
      {"name": "Dark", "race": "Zerg", "result": "Loss"}
    ],
    "winner": "Maru",
    "matchup": "TvZ",
    "game_length": "0:14:23"
  },
  "worker_counts": {
    "Maru": {"4min": 44, "6min": 58, "8min": 66},
    "Dark": {"4min": 46, "6min": 66, "8min": 75}
  },
  "expansion_timings": {
    "Maru": {"first_expansion": "03:45"},
    "Dark": {"first_expansion": "02:15"}
  },
  "tech_timings": {
    "Maru": {
      "Barracks": "01:12",
      "Factory": "03:30",
      "Starport": "05:45"
    }
  }
}
```

## Next Steps

### Build Your Dataset

For a good RAG system, aim for **50-100 replays**. The more diverse your dataset:
- Different maps
- Different strategies (bio, mech, various Zerg styles)
- Different skill levels
- Different game lengths

The better your strategy advisor will be!

### Explore the Data

Use the dataset to:
- Analyze common build order timings
- Compare winning vs losing strategies
- Find correlations between worker counts and outcomes
- Identify optimal tech timings

### Move to Phase 2

Once you have a solid dataset (50+ validated replays):
1. Set up vector database (ChromaDB, Pinecone, etc.)
2. Create embeddings of strategic patterns
3. Implement RAG query system
4. Build strategy recommendation engine

## Troubleshooting

### "No replays found"
- Check that `.SC2Replay` files are in the `replays/` directory
- Make sure file extension is exactly `.SC2Replay` (case-sensitive on Mac/Linux)

### "Error loading replay"
- Some replays may be corrupted or from incompatible game versions
- The parser will skip bad replays and continue with others
- Aim for recent replays (last 1-2 years)

### "Worker counts are None"
- This can happen with very old replays or short games
- The validator will flag these as warnings
- They can be filtered out if needed

### Need Help?
- Check the full README.md for detailed documentation
- See MANUAL_DOWNLOAD_GUIDE.md for replay sources
- Review example output in replays_dataset.json

## Summary

You now have:
- ✅ Working replay parser
- ✅ Dataset of extracted strategic features
- ✅ Validation tools to ensure data quality
- ✅ Foundation for building the RAG system

**You're ready to start building the strategy advisor!** 🎮
