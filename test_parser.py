#!/usr/bin/env python3
"""
Test script to verify replay_parser module works correctly.
"""

import sys
from pathlib import Path


def test_imports():
    """Test that all required modules can be imported."""
    print("Testing imports...")
    try:
        import sc2reader
        print("  ✓ sc2reader imported successfully")
    except ImportError as e:
        print(f"  ✗ Failed to import sc2reader: {e}")
        return False

    try:
        from replay_parser import ReplayFeatureExtractor, parse_replay_file
        print("  ✓ replay_parser module imported successfully")
    except ImportError as e:
        print(f"  ✗ Failed to import replay_parser: {e}")
        return False

    return True


def test_extractor_initialization():
    """Test that ReplayFeatureExtractor can be initialized."""
    print("\nTesting ReplayFeatureExtractor initialization...")
    try:
        from replay_parser import ReplayFeatureExtractor

        # Test with dummy path (won't load, just initialize)
        extractor = ReplayFeatureExtractor("dummy.SC2Replay")
        print("  ✓ ReplayFeatureExtractor initialized")

        # Check that it has required attributes
        assert hasattr(extractor, 'TECH_BUILDINGS'), "Missing TECH_BUILDINGS"
        assert hasattr(extractor, 'WORKER_UNITS'), "Missing WORKER_UNITS"
        assert hasattr(extractor, 'EXPANSION_BUILDINGS'), "Missing EXPANSION_BUILDINGS"
        print("  ✓ All required attributes present")

        return True
    except Exception as e:
        print(f"  ✗ Failed: {e}")
        return False


def test_with_real_replay():
    """Test parsing with a real replay if available."""
    print("\nTesting with real replay files...")
    replay_dir = Path("replays")

    if not replay_dir.exists():
        print("  ⚠ No replays directory found")
        return None

    replay_files = list(replay_dir.glob("*.SC2Replay"))

    if not replay_files:
        print("  ⚠ No replay files found in replays/ directory")
        print("    Download replays and place them in replays/ to test parsing")
        return None

    print(f"  Found {len(replay_files)} replay file(s)")

    from replay_parser import parse_replay_file

    # Test with first replay
    test_replay = replay_files[0]
    print(f"  Testing with: {test_replay.name}")

    try:
        features = parse_replay_file(str(test_replay))

        if features is None:
            print("  ✗ Parser returned None")
            return False

        print("  ✓ Replay parsed successfully")

        # Check structure
        required_keys = ['basic_info', 'worker_counts', 'expansion_timings', 'tech_timings']
        for key in required_keys:
            if key not in features:
                print(f"  ✗ Missing key: {key}")
                return False

        print("  ✓ All required keys present in output")

        # Print sample output
        print("\n  Sample output:")
        import json
        print(json.dumps(features, indent=4))

        return True

    except Exception as e:
        print(f"  ✗ Error parsing replay: {e}")
        import traceback
        traceback.print_exc()
        return False


def main():
    """Run all tests."""
    print("=" * 60)
    print("SC2 Replay Parser Test Suite")
    print("=" * 60)

    tests = [
        ("Imports", test_imports()),
        ("Extractor Initialization", test_extractor_initialization()),
        ("Real Replay Parsing", test_with_real_replay())
    ]

    print("\n" + "=" * 60)
    print("TEST RESULTS")
    print("=" * 60)

    passed = sum(1 for name, result in tests if result is True)
    failed = sum(1 for name, result in tests if result is False)
    skipped = sum(1 for name, result in tests if result is None)

    for name, result in tests:
        if result is True:
            print(f"  ✓ {name}")
        elif result is False:
            print(f"  ✗ {name}")
        else:
            print(f"  ⊘ {name} (skipped)")

    print(f"\nPassed: {passed}/{len(tests)}")
    if failed > 0:
        print(f"Failed: {failed}/{len(tests)}")
    if skipped > 0:
        print(f"Skipped: {skipped}/{len(tests)}")

    if failed == 0 and passed > 0:
        print("\n✅ All tests passed! Parser is ready to use.")
        if skipped > 0:
            print("   Download replays to test full functionality.")
    elif failed > 0:
        print("\n❌ Some tests failed. Check errors above.")
        sys.exit(1)
    else:
        print("\n⚠️  No tests could be run.")


if __name__ == "__main__":
    main()
