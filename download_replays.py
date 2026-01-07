#!/usr/bin/env python3
"""
Download StarCraft 2 pro replays from spawningtool.com API
Focuses on TvZ matchup for initial dataset.
"""

import json
import urllib.request
import urllib.parse
import time
from pathlib import Path
from typing import List, Dict, Any


class SpawningToolDownloader:
    """Downloads replays from spawningtool.com API."""

    BASE_URL = "https://spawningtool.com/api/replays/"

    def __init__(self, output_dir: str = "replays"):
        """Initialize downloader with output directory."""
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(exist_ok=True)

    def search_replays(
        self,
        matchup: str = "TvZ",
        limit: int = 100,
        min_league: str = "Master"
    ) -> List[Dict[str, Any]]:
        """
        Search for replays using spawningtool API.

        Args:
            matchup: Matchup filter (e.g., "TvZ", "TvP", "PvZ")
            limit: Maximum number of replays to fetch
            min_league: Minimum league (Bronze, Silver, Gold, Platinum, Diamond, Master, Grandmaster)

        Returns:
            List of replay metadata
        """
        replays = []
        page = 1
        per_page = 50  # API limit

        print(f"Searching for {matchup} replays (min league: {min_league})...")

        while len(replays) < limit:
            # Build query parameters
            params = {
                'page': page,
                'limit': per_page,
                'matchup': matchup,
            }

            url = f"{self.BASE_URL}?{urllib.parse.urlencode(params)}"

            try:
                print(f"Fetching page {page}...")
                with urllib.request.urlopen(url) as response:
                    data = json.loads(response.read().decode())

                    if 'objects' not in data or not data['objects']:
                        print("No more replays found")
                        break

                    for replay in data['objects']:
                        # Filter by league if specified
                        if min_league and 'league' in replay:
                            if self._league_rank(replay.get('league', '')) < self._league_rank(min_league):
                                continue

                        replays.append(replay)

                        if len(replays) >= limit:
                            break

                    # Check if there are more pages
                    if not data.get('next'):
                        break

                    page += 1
                    time.sleep(1)  # Be nice to the API

            except Exception as e:
                print(f"Error fetching replays: {e}")
                break

        print(f"Found {len(replays)} replays")
        return replays[:limit]

    def _league_rank(self, league: str) -> int:
        """Convert league name to numeric rank."""
        leagues = {
            'Bronze': 1,
            'Silver': 2,
            'Gold': 3,
            'Platinum': 4,
            'Diamond': 5,
            'Master': 6,
            'Grandmaster': 7
        }
        return leagues.get(league, 0)

    def download_replay(self, replay_url: str, filename: str) -> bool:
        """
        Download a single replay file.

        Args:
            replay_url: URL to the replay file
            filename: Output filename

        Returns:
            True if download successful, False otherwise
        """
        output_path = self.output_dir / filename

        # Skip if already exists
        if output_path.exists():
            print(f"  Already exists: {filename}")
            return True

        try:
            print(f"  Downloading: {filename}")
            urllib.request.urlretrieve(replay_url, output_path)
            return True
        except Exception as e:
            print(f"  Error downloading {filename}: {e}")
            return False

    def download_replays_batch(self, replays_metadata: List[Dict[str, Any]]) -> int:
        """
        Download a batch of replays.

        Args:
            replays_metadata: List of replay metadata from API

        Returns:
            Number of successfully downloaded replays
        """
        successful = 0

        for i, replay_meta in enumerate(replays_metadata, 1):
            if 'replay' not in replay_meta:
                print(f"Skipping replay {i}/{len(replays_metadata)}: No download URL")
                continue

            replay_id = replay_meta.get('id', f'replay_{i}')
            filename = f"{replay_id}.SC2Replay"

            print(f"[{i}/{len(replays_metadata)}]")
            if self.download_replay(replay_meta['replay'], filename):
                successful += 1

            # Rate limiting
            time.sleep(0.5)

        return successful

    def save_metadata(self, replays_metadata: List[Dict[str, Any]], output_file: str = "replay_metadata.json"):
        """Save replay metadata to JSON file."""
        output_path = self.output_dir / output_file

        with open(output_path, 'w') as f:
            json.dump(replays_metadata, f, indent=2)

        print(f"Metadata saved to: {output_path}")


def main():
    """Main download function."""
    import argparse

    parser = argparse.ArgumentParser(description="Download SC2 pro replays from spawningtool.com")
    parser.add_argument('--matchup', default='TvZ', help='Matchup to download (default: TvZ)')
    parser.add_argument('--limit', type=int, default=100, help='Number of replays to download (default: 100)')
    parser.add_argument('--min-league', default='Master', help='Minimum league (default: Master)')
    parser.add_argument('--output-dir', default='replays', help='Output directory (default: replays)')

    args = parser.parse_args()

    downloader = SpawningToolDownloader(output_dir=args.output_dir)

    # Search for replays
    replays = downloader.search_replays(
        matchup=args.matchup,
        limit=args.limit,
        min_league=args.min_league
    )

    if not replays:
        print("No replays found")
        return

    # Save metadata
    downloader.save_metadata(replays)

    # Download replays
    print(f"\nDownloading {len(replays)} replays...")
    successful = downloader.download_replays_batch(replays)

    print(f"\nDownload complete:")
    print(f"  Successful: {successful}/{len(replays)}")
    print(f"  Location: {downloader.output_dir}")


if __name__ == "__main__":
    main()
