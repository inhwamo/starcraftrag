#!/usr/bin/env python3
"""
StarCraft 2 Replay Parser
Extracts key strategic features from .SC2Replay files for RAG system training.
"""

import sc2reader
import json
from datetime import timedelta
from pathlib import Path
from typing import Dict, List, Optional, Any


class ReplayFeatureExtractor:
    """Extracts strategic features from SC2 replay files."""

    # Tech buildings to track by race
    TECH_BUILDINGS = {
        'Terran': ['Barracks', 'Factory', 'Starport', 'EngineeringBay', 'Armory'],
        'Zerg': ['SpawningPool', 'RoachWarren', 'HydraliskDen', 'SpireGreaterSpire', 'InfestationPit'],
        'Protoss': ['Gateway', 'CyberneticsCore', 'RoboticsFacility', 'Stargate', 'TwilightCouncil']
    }

    # Worker units by race
    WORKER_UNITS = {
        'Terran': 'SCV',
        'Zerg': 'Drone',
        'Protoss': 'Probe'
    }

    # Expansion buildings
    EXPANSION_BUILDINGS = {
        'Terran': 'CommandCenter',
        'Zerg': 'Hatchery',
        'Protoss': 'Nexus'
    }

    def __init__(self, replay_path: str):
        """Initialize with replay file path."""
        self.replay_path = replay_path
        self.replay = None

    def load_replay(self) -> bool:
        """Load the replay file."""
        try:
            self.replay = sc2reader.load_replay(self.replay_path, load_level=4)
            return True
        except Exception as e:
            print(f"Error loading replay {self.replay_path}: {e}")
            return False

    def _get_game_time_seconds(self, frame: int) -> float:
        """Convert frame number to game time in seconds."""
        # SC2 runs at 22.4 frames per second on Normal speed
        return frame / 22.4

    def _format_time(self, seconds: float) -> str:
        """Format seconds as MM:SS."""
        minutes = int(seconds // 60)
        secs = int(seconds % 60)
        return f"{minutes:02d}:{secs:02d}"

    def extract_basic_info(self) -> Dict[str, Any]:
        """Extract basic game information."""
        if not self.replay:
            return {}

        # Get players (excluding observers)
        players = [p for p in self.replay.players if not hasattr(p, 'is_observer') or not p.is_observer]

        # Determine winner
        winner = None
        for player in players:
            if hasattr(player, 'result') and player.result == 'Win':
                winner = player.name
                break

        return {
            'file_name': Path(self.replay_path).name,
            'game_length': str(timedelta(seconds=int(self.replay.game_length.total_seconds()))),
            'game_length_seconds': int(self.replay.game_length.total_seconds()),
            'map_name': self.replay.map_name,
            'game_date': self.replay.start_time.isoformat() if self.replay.start_time else None,
            'players': [
                {
                    'name': p.name,
                    'race': p.play_race,
                    'result': p.result if hasattr(p, 'result') else 'Unknown'
                }
                for p in players
            ],
            'winner': winner,
            'matchup': self._get_matchup(players)
        }

    def _get_matchup(self, players: List) -> str:
        """Get matchup string (e.g., 'TvZ')."""
        if len(players) != 2:
            return 'Unknown'
        race_abbrev = {'Terran': 'T', 'Zerg': 'Z', 'Protoss': 'P'}
        races = [race_abbrev.get(p.play_race, '?') for p in players]
        return f"{races[0]}v{races[1]}"

    def extract_worker_counts(self) -> Dict[str, Any]:
        """Extract worker counts at key timestamps (4min, 6min, 8min)."""
        if not self.replay:
            return {}

        target_times = [240, 360, 480]  # 4min, 6min, 8min in seconds
        worker_data = {}

        for player in self.replay.players:
            if hasattr(player, 'is_observer') and player.is_observer:
                continue

            worker_type = self.WORKER_UNITS.get(player.play_race)
            if not worker_type:
                continue

            player_workers = {
                '4min': None,
                '6min': None,
                '8min': None
            }

            # Track units created over time
            worker_count = 0
            current_target_idx = 0

            for event in self.replay.events:
                if current_target_idx >= len(target_times):
                    break

                game_time = self._get_game_time_seconds(event.frame)

                # Track unit births
                if hasattr(event, 'unit') and hasattr(event, 'unit_type_name'):
                    if event.unit and hasattr(event.unit, 'owner') and event.unit.owner == player:
                        if event.unit_type_name == worker_type:
                            if event.name == 'UnitBornEvent':
                                worker_count += 1
                            elif event.name == 'UnitDiedEvent':
                                worker_count = max(0, worker_count - 1)

                # Record count at target times
                if game_time >= target_times[current_target_idx]:
                    time_key = f"{target_times[current_target_idx]//60}min"
                    player_workers[time_key] = worker_count
                    current_target_idx += 1

            worker_data[player.name] = player_workers

        return worker_data

    def extract_expansion_timings(self) -> Dict[str, Any]:
        """Extract timing of first expansion for each player."""
        if not self.replay:
            return {}

        expansion_data = {}

        for player in self.replay.players:
            if hasattr(player, 'is_observer') and player.is_observer:
                continue

            expansion_building = self.EXPANSION_BUILDINGS.get(player.play_race)
            if not expansion_building:
                continue

            expansion_count = 0
            first_expansion_time = None

            for event in self.replay.events:
                if hasattr(event, 'unit') and hasattr(event, 'unit_type_name'):
                    if event.unit and hasattr(event.unit, 'owner') and event.unit.owner == player:
                        if expansion_building in event.unit_type_name:
                            if event.name == 'UnitBornEvent':
                                expansion_count += 1
                                # First expansion is the 2nd base (1st is starting base)
                                if expansion_count == 2:
                                    game_time = self._get_game_time_seconds(event.frame)
                                    first_expansion_time = self._format_time(game_time)
                                    break

            expansion_data[player.name] = {
                'first_expansion': first_expansion_time
            }

        return expansion_data

    def extract_tech_timings(self) -> Dict[str, Any]:
        """Extract timing of first tech buildings for each player."""
        if not self.replay:
            return {}

        tech_data = {}

        for player in self.replay.players:
            if hasattr(player, 'is_observer') and player.is_observer:
                continue

            tech_buildings = self.TECH_BUILDINGS.get(player.play_race, [])
            player_tech = {}

            for event in self.replay.events:
                if hasattr(event, 'unit') and hasattr(event, 'unit_type_name'):
                    if event.unit and hasattr(event.unit, 'owner') and event.unit.owner == player:
                        if event.name == 'UnitBornEvent':
                            for tech_building in tech_buildings:
                                if tech_building in event.unit_type_name and tech_building not in player_tech:
                                    game_time = self._get_game_time_seconds(event.frame)
                                    player_tech[tech_building] = self._format_time(game_time)

            tech_data[player.name] = player_tech

        return tech_data

    def extract_all_features(self) -> Optional[Dict[str, Any]]:
        """Extract all features from the replay."""
        if not self.load_replay():
            return None

        try:
            features = {
                'basic_info': self.extract_basic_info(),
                'worker_counts': self.extract_worker_counts(),
                'expansion_timings': self.extract_expansion_timings(),
                'tech_timings': self.extract_tech_timings()
            }
            return features
        except Exception as e:
            print(f"Error extracting features from {self.replay_path}: {e}")
            return None


def parse_replay_file(replay_path: str) -> Optional[Dict[str, Any]]:
    """
    Parse a single replay file and return extracted features.

    Args:
        replay_path: Path to .SC2Replay file

    Returns:
        Dictionary containing extracted features or None if parsing failed
    """
    extractor = ReplayFeatureExtractor(replay_path)
    return extractor.extract_all_features()


def parse_replay_directory(directory_path: str, output_file: str = "replays_dataset.json") -> List[Dict[str, Any]]:
    """
    Parse all replay files in a directory and save to JSON.

    Args:
        directory_path: Path to directory containing .SC2Replay files
        output_file: Output JSON file name

    Returns:
        List of extracted features from all replays
    """
    replay_dir = Path(directory_path)
    replay_files = list(replay_dir.glob("*.SC2Replay"))

    print(f"Found {len(replay_files)} replay files in {directory_path}")

    all_features = []
    successful = 0
    failed = 0

    for i, replay_file in enumerate(replay_files, 1):
        print(f"Processing {i}/{len(replay_files)}: {replay_file.name}")
        features = parse_replay_file(str(replay_file))

        if features:
            all_features.append(features)
            successful += 1
        else:
            failed += 1

    # Save to JSON
    with open(output_file, 'w') as f:
        json.dump(all_features, f, indent=2)

    print(f"\nProcessing complete:")
    print(f"  Successful: {successful}")
    print(f"  Failed: {failed}")
    print(f"  Output saved to: {output_file}")

    return all_features


if __name__ == "__main__":
    import sys

    if len(sys.argv) < 2:
        print("Usage:")
        print("  Parse single file: python replay_parser.py <replay_file.SC2Replay>")
        print("  Parse directory: python replay_parser.py <directory_path> [output.json]")
        sys.exit(1)

    path = sys.argv[1]

    if Path(path).is_file():
        # Parse single file
        print(f"Parsing single replay: {path}")
        features = parse_replay_file(path)
        if features:
            print(json.dumps(features, indent=2))
    elif Path(path).is_dir():
        # Parse directory
        output_file = sys.argv[2] if len(sys.argv) > 2 else "replays_dataset.json"
        parse_replay_directory(path, output_file)
    else:
        print(f"Error: {path} is not a valid file or directory")
        sys.exit(1)
