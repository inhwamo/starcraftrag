#!/usr/bin/env python3
"""
Validate extracted replay features for sanity checks.
Ensures timings and counts are within reasonable ranges.
"""

import json
from pathlib import Path
from typing import Dict, List, Any
from collections import defaultdict


class ReplayDataValidator:
    """Validates extracted replay data for sanity."""

    # Reasonable ranges for validation (in seconds where applicable)
    VALIDATION_RULES = {
        'worker_count_4min': (15, 60),  # At 4min, expect 15-60 workers
        'worker_count_6min': (20, 80),  # At 6min, expect 20-80 workers
        'worker_count_8min': (30, 90),  # At 8min, expect 30-90 workers
        'first_expansion_min': 90,      # First expansion should be after 1:30
        'first_expansion_max': 600,     # First expansion before 10:00
        'first_tech_min': 30,           # First tech building after 0:30
        'first_tech_max': 600,          # First tech building before 10:00
        'min_game_length': 180,         # Games should be at least 3 minutes
    }

    def __init__(self, dataset_path: str):
        """Initialize with dataset JSON file."""
        self.dataset_path = dataset_path
        self.data = self._load_dataset()

    def _load_dataset(self) -> List[Dict[str, Any]]:
        """Load dataset from JSON file."""
        try:
            with open(self.dataset_path, 'r') as f:
                return json.load(f)
        except Exception as e:
            print(f"Error loading dataset: {e}")
            return []

    def _parse_time(self, time_str: str) -> int:
        """Convert MM:SS time string to seconds."""
        if not time_str or time_str == 'None':
            return None
        try:
            parts = time_str.split(':')
            return int(parts[0]) * 60 + int(parts[1])
        except:
            return None

    def validate_worker_counts(self, replay: Dict[str, Any]) -> Dict[str, List[str]]:
        """Validate worker counts are within reasonable ranges."""
        issues = []
        warnings = []

        worker_counts = replay.get('worker_counts', {})

        for player_name, counts in worker_counts.items():
            for time_key, count in counts.items():
                if count is None:
                    warnings.append(f"{player_name}: No worker count at {time_key}")
                    continue

                min_workers, max_workers = self.VALIDATION_RULES[f'worker_count_{time_key}']

                if count < min_workers:
                    warnings.append(
                        f"{player_name}: Low worker count at {time_key}: {count} "
                        f"(expected {min_workers}-{max_workers})"
                    )
                elif count > max_workers:
                    issues.append(
                        f"{player_name}: Suspiciously high worker count at {time_key}: {count} "
                        f"(expected {min_workers}-{max_workers})"
                    )

        return {'issues': issues, 'warnings': warnings}

    def validate_expansion_timings(self, replay: Dict[str, Any]) -> Dict[str, List[str]]:
        """Validate expansion timings are reasonable."""
        issues = []
        warnings = []

        expansion_timings = replay.get('expansion_timings', {})

        for player_name, timings in expansion_timings.items():
            first_exp = timings.get('first_expansion')

            if not first_exp:
                warnings.append(f"{player_name}: No first expansion detected")
                continue

            exp_seconds = self._parse_time(first_exp)
            if exp_seconds is None:
                continue

            if exp_seconds < self.VALIDATION_RULES['first_expansion_min']:
                issues.append(
                    f"{player_name}: Unusually early expansion at {first_exp} "
                    f"(before 1:30)"
                )
            elif exp_seconds > self.VALIDATION_RULES['first_expansion_max']:
                warnings.append(
                    f"{player_name}: Very late expansion at {first_exp} "
                    f"(after 10:00)"
                )

        return {'issues': issues, 'warnings': warnings}

    def validate_tech_timings(self, replay: Dict[str, Any]) -> Dict[str, List[str]]:
        """Validate tech building timings are reasonable."""
        issues = []
        warnings = []

        tech_timings = replay.get('tech_timings', {})

        for player_name, buildings in tech_timings.items():
            for building, timing in buildings.items():
                if not timing:
                    continue

                tech_seconds = self._parse_time(timing)
                if tech_seconds is None:
                    continue

                if tech_seconds < self.VALIDATION_RULES['first_tech_min']:
                    issues.append(
                        f"{player_name}: Suspiciously early {building} at {timing} "
                        f"(before 0:30)"
                    )
                elif tech_seconds > self.VALIDATION_RULES['first_tech_max']:
                    warnings.append(
                        f"{player_name}: Very late {building} at {timing} "
                        f"(after 10:00)"
                    )

        return {'issues': issues, 'warnings': warnings}

    def validate_basic_info(self, replay: Dict[str, Any]) -> Dict[str, List[str]]:
        """Validate basic game information."""
        issues = []
        warnings = []

        basic_info = replay.get('basic_info', {})

        # Check game length
        game_length = basic_info.get('game_length_seconds', 0)
        if game_length < self.VALIDATION_RULES['min_game_length']:
            warnings.append(
                f"Very short game: {game_length}s (less than 3 minutes)"
            )

        # Check if we have winner info
        if not basic_info.get('winner'):
            warnings.append("No winner detected")

        # Check if it's the right matchup
        matchup = basic_info.get('matchup', '')
        if matchup not in ['TvZ', 'ZvT']:
            warnings.append(f"Not TvZ matchup: {matchup}")

        # Check if we have players
        players = basic_info.get('players', [])
        if len(players) != 2:
            issues.append(f"Expected 2 players, found {len(players)}")

        return {'issues': issues, 'warnings': warnings}

    def validate_replay(self, replay: Dict[str, Any]) -> Dict[str, Any]:
        """Validate a single replay."""
        results = {
            'file_name': replay.get('basic_info', {}).get('file_name', 'Unknown'),
            'issues': [],
            'warnings': []
        }

        # Run all validations
        validations = [
            self.validate_basic_info(replay),
            self.validate_worker_counts(replay),
            self.validate_expansion_timings(replay),
            self.validate_tech_timings(replay)
        ]

        for validation in validations:
            results['issues'].extend(validation['issues'])
            results['warnings'].extend(validation['warnings'])

        return results

    def validate_dataset(self) -> Dict[str, Any]:
        """Validate entire dataset."""
        print(f"Validating dataset: {self.dataset_path}")
        print(f"Total replays: {len(self.data)}\n")

        all_results = []
        total_issues = 0
        total_warnings = 0

        # Validate each replay
        for i, replay in enumerate(self.data, 1):
            result = self.validate_replay(replay)
            all_results.append(result)

            total_issues += len(result['issues'])
            total_warnings += len(result['warnings'])

            # Print results for this replay
            if result['issues'] or result['warnings']:
                print(f"[{i}/{len(self.data)}] {result['file_name']}")

                if result['issues']:
                    print("  ISSUES:")
                    for issue in result['issues']:
                        print(f"    ❌ {issue}")

                if result['warnings']:
                    print("  WARNINGS:")
                    for warning in result['warnings']:
                        print(f"    ⚠️  {warning}")

                print()

        # Summary statistics
        replays_with_issues = sum(1 for r in all_results if r['issues'])
        replays_with_warnings = sum(1 for r in all_results if r['warnings'])
        clean_replays = len(self.data) - replays_with_issues - replays_with_warnings

        summary = {
            'total_replays': len(self.data),
            'clean_replays': clean_replays,
            'replays_with_warnings': replays_with_warnings,
            'replays_with_issues': replays_with_issues,
            'total_issues': total_issues,
            'total_warnings': total_warnings,
            'results': all_results
        }

        return summary

    def print_summary(self, summary: Dict[str, Any]):
        """Print validation summary."""
        print("=" * 60)
        print("VALIDATION SUMMARY")
        print("=" * 60)
        print(f"Total replays:           {summary['total_replays']}")
        print(f"Clean replays:           {summary['clean_replays']} "
              f"({summary['clean_replays']/summary['total_replays']*100:.1f}%)")
        print(f"Replays with warnings:   {summary['replays_with_warnings']}")
        print(f"Replays with issues:     {summary['replays_with_issues']}")
        print(f"\nTotal warnings:          {summary['total_warnings']}")
        print(f"Total issues:            {summary['total_issues']}")

        if summary['total_issues'] == 0 and summary['total_warnings'] < summary['total_replays'] * 0.1:
            print("\n✅ Dataset looks good!")
        elif summary['total_issues'] == 0:
            print("\n⚠️  Dataset has some warnings but no critical issues")
        else:
            print("\n❌ Dataset has critical issues that should be investigated")

    def get_dataset_statistics(self) -> Dict[str, Any]:
        """Get basic statistics about the dataset."""
        stats = {
            'total_replays': len(self.data),
            'matchups': defaultdict(int),
            'avg_game_length': 0,
            'races': defaultdict(int),
            'maps': defaultdict(int)
        }

        total_length = 0

        for replay in self.data:
            basic = replay.get('basic_info', {})

            # Matchup
            matchup = basic.get('matchup', 'Unknown')
            stats['matchups'][matchup] += 1

            # Game length
            length = basic.get('game_length_seconds', 0)
            total_length += length

            # Map
            map_name = basic.get('map_name', 'Unknown')
            stats['maps'][map_name] += 1

            # Races
            for player in basic.get('players', []):
                race = player.get('race', 'Unknown')
                stats['races'][race] += 1

        if self.data:
            stats['avg_game_length'] = total_length / len(self.data)

        return stats

    def print_statistics(self, stats: Dict[str, Any]):
        """Print dataset statistics."""
        print("=" * 60)
        print("DATASET STATISTICS")
        print("=" * 60)
        print(f"Total replays: {stats['total_replays']}")
        print(f"Average game length: {stats['avg_game_length']:.0f} seconds "
              f"({stats['avg_game_length']/60:.1f} minutes)")

        print("\nMatchups:")
        for matchup, count in sorted(stats['matchups'].items()):
            print(f"  {matchup}: {count}")

        print("\nRaces:")
        for race, count in sorted(stats['races'].items()):
            print(f"  {race}: {count}")

        print(f"\nUnique maps: {len(stats['maps'])}")
        print()


def main():
    """Main validation function."""
    import sys

    if len(sys.argv) < 2:
        print("Usage: python validate_dataset.py <dataset.json>")
        sys.exit(1)

    dataset_path = sys.argv[1]

    if not Path(dataset_path).exists():
        print(f"Error: Dataset file not found: {dataset_path}")
        sys.exit(1)

    validator = ReplayDataValidator(dataset_path)

    # Get and print statistics
    stats = validator.get_dataset_statistics()
    validator.print_statistics(stats)

    # Validate dataset
    summary = validator.validate_dataset()
    validator.print_summary(summary)


if __name__ == "__main__":
    main()
