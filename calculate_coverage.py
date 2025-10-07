#!/usr/bin/env python3
"""
Calculate GeoHex Coverage for Polygon

This script reads a polygon from polygon.txt and calculates how many
hexagons at a specified level are needed to cover it completely.

Usage:
    python calculate_coverage.py 6
    python calculate_coverage.py 7
    python calculate_coverage.py 8
"""

import sys
import time
from pathlib import Path
from typing import List, Tuple
from geohex_utils_optimized import polygon_to_hex_codes, hex_codes_to_geojson


def read_polygon_from_file(filename: str = "polygon.txt") -> List[Tuple[float, float]]:
    """
    Read polygon coordinates from a text file.

    Args:
        filename: Path to the polygon file

    Returns:
        List of (longitude, latitude) tuples
    """
    polygon_path = Path(filename)

    if not polygon_path.exists():
        raise FileNotFoundError(f"Polygon file not found: {filename}")

    coordinates = []

    with open(polygon_path, 'r', encoding='utf-8') as file:
        for line in file:
            line = line.strip()

            # Skip empty lines and comments
            if not line or line.startswith('#'):
                continue

            try:
                # Parse comma-separated coordinates
                lon, lat = map(float, line.split(','))
                coordinates.append((lon, lat))
            except ValueError:
                print(f"Warning: Skipping invalid line: {line}")
                continue

    if len(coordinates) < 3:
        raise ValueError("Polygon must have at least 3 coordinates")

    # Ensure polygon is closed
    if coordinates[0] != coordinates[-1]:
        coordinates.append(coordinates[0])

    return coordinates


def calculate_coverage(polygon_coords: List[Tuple[float, float]],
                      level: int,
                      save_geojson: bool = False) -> None:
    """
    Calculate hexagon coverage for a polygon.

    Args:
        polygon_coords: List of (longitude, latitude) tuples
        level: GeoHex level to use
        save_geojson: Whether to save GeoJSON output
    """
    print(f"\n{'='*70}")
    print("GeoHex Coverage Calculator")
    print(f"{'='*70}")
    print(f"\nPolygon: {len(polygon_coords)-1} vertices")
    print(f"Level: {level}")
    print("\nCalculating hexagon coverage...")

    # Start timing
    start_time = time.time()

    # Calculate hex codes
    hex_codes = polygon_to_hex_codes(polygon_coords, level=level, verbose=False)

    # Calculate elapsed time
    elapsed_time = time.time() - start_time

    # Display results
    print(f"\n{'='*70}")
    print("RESULTS")
    print(f"{'='*70}")
    print(f"Number of hexagons: {len(hex_codes):,}")
    print(f"Calculation time: {elapsed_time:.2f} seconds")
    print(f"Hexagons/second: {len(hex_codes)/elapsed_time:,.0f}")

    # Show sample hex codes
    if hex_codes:
        sample_codes = sorted(list(hex_codes))[:5]
        print("\nSample hex codes (first 5):")
        for i, code in enumerate(sample_codes, 1):
            print(f"  {i}. {code}")

    # Save GeoJSON if requested
    if save_geojson:
        output_file = f"coverage_level_{level}.geojson"
        print(f"\nSaving GeoJSON to: {output_file}")
        geojson = hex_codes_to_geojson(hex_codes)

        import json
        with open(output_file, 'w', encoding='utf-8') as file:
            json.dump(geojson, file, indent=2)

        print(f"✓ GeoJSON saved ({len(geojson['features'])} features)")

    print(f"{'='*70}\n")


def main():
    """Main entry point for the script."""
    # Parse command-line arguments
    if len(sys.argv) < 2:
        print("Usage: python calculate_coverage.py <level> [--save-geojson]")
        print("\nExamples:")
        print("  python calculate_coverage.py 6")
        print("  python calculate_coverage.py 7 --save-geojson")
        print("\nLevel: GeoHex level (0-15)")
        print("  Level 6: ~1km hexagons")
        print("  Level 7: ~339m hexagons")
        print("  Level 8: ~113m hexagons")
        sys.exit(1)

    try:
        # Parse level argument
        level = int(sys.argv[1])

        if level < 0 or level > 15:
            print(f"Error: Level must be between 0 and 15 (got {level})")
            sys.exit(1)

        # Check for save-geojson flag
        save_geojson = "--save-geojson" in sys.argv

        # Read polygon from file
        print("Reading polygon from polygon.txt...")
        polygon_coords = read_polygon_from_file("polygon.txt")
        print(f"✓ Loaded polygon with {len(polygon_coords)-1} vertices")

        # Calculate coverage
        calculate_coverage(polygon_coords, level, save_geojson)

    except FileNotFoundError as e:
        print(f"Error: {e}")
        sys.exit(1)
    except ValueError as e:
        print(f"Error: {e}")
        sys.exit(1)
    except KeyboardInterrupt:
        print("\n\nCalculation interrupted by user.")
        sys.exit(0)

if __name__ == "__main__":
    main()
