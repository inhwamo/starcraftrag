#!/bin/bash
# StarCraft 2 RAG - Complete Pipeline Runner
# This script runs the full parsing and validation pipeline

set -e  # Exit on error

echo "============================================================"
echo "StarCraft 2 Strategy Advisor - Data Pipeline"
echo "============================================================"
echo ""

# Activate virtual environment
if [ ! -d "venv" ]; then
    echo "❌ Virtual environment not found!"
    echo "Run: python3 -m venv venv && source venv/bin/activate && pip install sc2reader"
    exit 1
fi

source venv/bin/activate

# Check for replays
REPLAY_COUNT=$(find replays -name "*.SC2Replay" 2>/dev/null | wc -l | tr -d ' ')

if [ "$REPLAY_COUNT" -eq 0 ]; then
    echo "⚠️  No replay files found in replays/ directory"
    echo ""
    echo "Please download replays first:"
    echo "  1. See MANUAL_DOWNLOAD_GUIDE.md for instructions"
    echo "  2. Place .SC2Replay files in replays/ directory"
    echo "  3. Run this script again"
    echo ""
    exit 1
fi

echo "Found $REPLAY_COUNT replay file(s)"
echo ""

# Step 1: Run tests
echo "Step 1: Running parser tests..."
echo "------------------------------------------------------------"
python test_parser.py
echo ""

# Step 2: Parse replays
echo "Step 2: Parsing replays..."
echo "------------------------------------------------------------"
OUTPUT_FILE="${1:-replays_dataset.json}"
python replay_parser.py replays/ "$OUTPUT_FILE"
echo ""

# Step 3: Validate dataset
echo "Step 3: Validating dataset..."
echo "------------------------------------------------------------"
python validate_dataset.py "$OUTPUT_FILE"
echo ""

# Summary
echo "============================================================"
echo "Pipeline Complete!"
echo "============================================================"
echo "Dataset saved to: $OUTPUT_FILE"
echo ""
echo "Next steps:"
echo "  1. Review validation output above"
echo "  2. Check $OUTPUT_FILE for parsed data"
echo "  3. If quality looks good, proceed to Phase 2 (RAG system)"
echo ""
echo "See PROJECT_SUMMARY.md for next steps!"
echo ""
