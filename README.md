# StarCraft 2 Strategy Advisor - Data Collection

This project parses StarCraft 2 replay files to extract strategic features for building a RAG-based strategy advisor.

## Phase 1: Data Collection & Processing

### Features Extracted

For each replay, the parser extracts:

- **Basic Info**: Player names, races, winner, matchup, game length, map name, date
- **Worker Counts**: Number of workers at 4min, 6min, and 8min marks
- **Expansion Timings**: When each player took their first expansion
- **Tech Timings**: When key tech buildings were constructed (Barracks, Factory, Starport, etc.)

### Project Structure

```
starcraftrag/
├── replay_parser.py        # Main replay parsing script
├── download_replays.py     # Download replays from spawningtool.com
├── validate_dataset.py     # Validate extracted data
├── replays/                # Directory for replay files
└── replays_dataset.json    # Output: extracted features
```

## Installation

1. Create and activate virtual environment:

```bash
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

2. Install dependencies:

```bash
pip install sc2reader
```

## Usage

### Option 1: Download Pro Replays

**Note**: The spawningtool.com API currently requires authentication or has access restrictions. Please use the **manual download method**:

**See [MANUAL_DOWNLOAD_GUIDE.md](MANUAL_DOWNLOAD_GUIDE.md) for detailed instructions.**

Quick links for manual downloads:
- https://spawningtool.com/replays/
- https://sc2replays.com/
- https://lotv.spawningtool.com/

**Target**: Download 50-100 TvZ replays from Master+ league games

### Option 2: Use Your Own Replays

Place your `.SC2Replay` files in the `replays/` directory.

### Parse Replays

Parse all replays in a directory:

```bash
python replay_parser.py replays/ replays_dataset.json
```

Parse a single replay:

```bash
python replay_parser.py replays/example.SC2Replay
```

### Validate Dataset

Check that extracted data makes sense:

```bash
python validate_dataset.py replays_dataset.json
```

The validator checks:
- Worker counts are within reasonable ranges
- Expansion timings are realistic
- Tech building timings are sensible
- Game lengths are valid
- Matchup filtering worked correctly

## Output Format

The dataset is saved as JSON with this structure:

```json
[
  {
    "basic_info": {
      "file_name": "12345.SC2Replay",
      "game_length": "0:12:34",
      "game_length_seconds": 754,
      "map_name": "Goldenaura LE",
      "game_date": "2024-01-15T10:30:00",
      "players": [
        {"name": "Player1", "race": "Terran", "result": "Win"},
        {"name": "Player2", "race": "Zerg", "result": "Loss"}
      ],
      "winner": "Player1",
      "matchup": "TvZ"
    },
    "worker_counts": {
      "Player1": {"4min": 44, "6min": 56, "8min": 68},
      "Player2": {"4min": 42, "6min": 60, "8min": 70}
    },
    "expansion_timings": {
      "Player1": {"first_expansion": "03:45"},
      "Player2": {"first_expansion": "02:30"}
    },
    "tech_timings": {
      "Player1": {
        "Barracks": "01:15",
        "Factory": "03:30",
        "Starport": "05:20"
      },
      "Player2": {
        "SpawningPool": "01:45",
        "RoachWarren": "04:10"
      }
    }
  }
]
```

## Next Steps (Future Phases)

After collecting and validating the dataset:

1. **Phase 2**: Build vector database (ChromaDB or similar)
2. **Phase 3**: Implement RAG system with LLM
3. **Phase 4**: Add strategy classification and clustering
4. **Phase 5**: Build query interface for personalized advice

## Troubleshooting

### sc2reader Installation Issues

If you get errors installing sc2reader, try:

```bash
pip install --upgrade pip
pip install sc2reader
```

### Empty Worker Counts or Timings

Some replays may not have complete data due to:
- Game version compatibility issues
- Corrupted replay files
- Very short games (early surrenders)

The validator will flag these as warnings.

### API Rate Limits

If spawningtool.com API fails:
1. Wait a few minutes and try again
2. Reduce the `--limit` parameter
3. Manually download replays from the website

## Technical Details

### sc2reader Library

This project uses the `sc2reader` library to parse `.SC2Replay` files. The library:
- Parses StarCraft 2's MPQ archive format
- Extracts game events (unit births, deaths, buildings, etc.)
- Provides player information and game metadata

### Event Tracking

The parser tracks:
- `UnitBornEvent`: When buildings complete or units spawn
- `UnitDiedEvent`: When units/buildings are destroyed
- Frame numbers are converted to game time (22.4 frames per second)

### Limitations

Current limitations:
- Worker counts may not account for transfers between bases
- Only tracks first instance of each tech building
- Doesn't track unit compositions or army movements yet
- Expansion timing only tracks natural expansion (2nd base)

These will be addressed in future iterations based on the RAG system's needs.
