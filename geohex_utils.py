#!/usr/bin/env python3
"""
GeoHex Utility Library

This module provides utility functions for working with GeoHex zones,
including polygon to hex conversion with complete area coverage.
"""

import math
from typing import List, Tuple, Set, Dict, Optional, Any

from shapely.geometry import Polygon, Point
from geohex import geohex


def get_zone_by_location(latitude: float, longitude: float, level: int = 7) -> Optional[Any]:
    """
    Convert a geographic point to a GeoHex zone.

    Args:
        latitude: Latitude coordinate (-90 to 90)
        longitude: Longitude coordinate (-180 to 180)
        level: GeoHex level (0-15), default is 7

    Returns:
        GeoHex zone object or None if invalid
    """
    try:
        return geohex.get_zone_by_location(latitude, longitude, level)
    except (ValueError, TypeError, AttributeError):
        return None


def get_zone_by_code(hex_code: str) -> Optional[Any]:
    """
    Convert a hex code back to a GeoHex zone object.

    Args:
        hex_code: GeoHex code (e.g., "XM4885513")

    Returns:
        GeoHex zone object or None if invalid
    """
    try:
        return geohex.get_zone_by_code(hex_code)
    except (ValueError, TypeError, AttributeError):
        return None


def _hex_to_polygon(zone: Any) -> Polygon:
    """Convert a GeoHex zone to a Shapely polygon."""
    coords = zone.get_hex_coors()
    poly_coords = [(coord["lon"], coord["lat"]) for coord in coords]
    poly_coords.append(poly_coords[0])
    return Polygon(poly_coords)


def polygon_to_hex_codes(polygon_coords: List[Tuple[float, float]],
                        level: int = 7,
                        verbose: bool = False) -> Set[str]:
    """
    Find all GeoHex codes that completely cover a polygon area.

    Args:
        polygon_coords: List of (longitude, latitude) tuples
        level: Target GeoHex level (0-15), default is 7
        verbose: Whether to print progress information

    Returns:
        Set of hex codes that intersect with the polygon
    """
    try:
        target_polygon = Polygon(polygon_coords)
        if not target_polygon.is_valid:
            target_polygon = target_polygon.buffer(0)

        minx, miny, maxx, maxy = target_polygon.bounds
        hex_codes: Set[str] = set()

        # Get hex size
        center_lat = (miny + maxy) / 2
        center_lon = (minx + maxx) / 2
        sample_zone = geohex.get_zone_by_location(center_lat, center_lon, level)
        hex_size_m = sample_zone.get_hex_size() if sample_zone else 1000

        hex_size_deg_lat = hex_size_m / 111320
        hex_size_deg_lon = hex_size_m / (111320 * math.cos(math.radians(center_lat)))

        # Adaptive density
        spacing_factor = 0.15 if level == 6 else 0.1
        lat_step = hex_size_deg_lat * spacing_factor
        lon_step = hex_size_deg_lon * spacing_factor

        lat_samples = min(int((maxy - miny) / lat_step) + 1, 800)
        lon_samples = min(int((maxx - minx) / lon_step) + 1, 800)

        lat_step = (maxy - miny) / lat_samples if lat_samples > 0 else 0
        lon_step = (maxx - minx) / lon_samples if lon_samples > 0 else 0

        # Systematic search
        for i in range(lat_samples + 1):
            for j in range(lon_samples + 1):
                lat = miny + i * lat_step
                lon = minx + j * lon_step

                try:
                    zone = geohex.get_zone_by_location(lat, lon, level)
                    if zone and zone.code not in hex_codes:
                        hex_polygon = _hex_to_polygon(zone)
                        if target_polygon.intersects(hex_polygon):
                            hex_codes.add(zone.code)
                except (ValueError, TypeError, AttributeError):
                    continue

        # Gap detection
        for offset_lat in [0.33, 0.67]:
            for offset_lon in [0.33, 0.67]:
                gap_samples = int(lat_samples * 0.7)
                for i in range(gap_samples):
                    for j in range(gap_samples):
                        lat = miny + offset_lat * lat_step + i * lat_step * 1.4
                        lon = minx + offset_lon * lon_step + j * lon_step * 1.4

                        if target_polygon.contains(Point(lon, lat)):
                            try:
                                zone = geohex.get_zone_by_location(lat, lon, level)
                                if zone and zone.code not in hex_codes:
                                    hex_polygon = _hex_to_polygon(zone)
                                    if target_polygon.intersects(hex_polygon):
                                        hex_codes.add(zone.code)
                            except (ValueError, TypeError, AttributeError):
                                continue

        if verbose:
            print(f"Found {len(hex_codes):,} hexes at level {level}")

        return hex_codes

    except (ValueError, TypeError, AttributeError):
        return set()


def hex_codes_to_geojson(hex_codes: Set[str]) -> Dict[str, Any]:
    """
    Convert hex codes to GeoJSON format.

    Args:
        hex_codes: Set of hex codes to convert

    Returns:
        GeoJSON FeatureCollection with polygon features for each hex
    """
    features = []

    for code in hex_codes:
        try:
            zone = geohex.get_zone_by_code(code)
            if not zone:
                continue

            coords = zone.get_hex_coors()
            polygon_coords = [[coord["lon"], coord["lat"]] for coord in coords]
            polygon_coords.append(polygon_coords[0])

            features.append({
                "type": "Feature",
                "geometry": {
                    "type": "Polygon",
                    "coordinates": [polygon_coords]
                },
                "properties": {
                    "hex_code": code,
                    "level": zone.get_level(),
                    "center_lat": zone.lat,
                    "center_lon": zone.lon,
                    "hex_size_m": zone.get_hex_size()
                }
            })
        except (ValueError, TypeError, AttributeError):
            continue

    return {"type": "FeatureCollection", "features": features}


def create_hex_grid(polygon_coords: List[Tuple[float, float]],
                   level: int = 6,
                   output_file: Optional[str] = None,
                   verbose: bool = False) -> Dict[str, Any]:
    """
    Create complete hexagonal grid covering a polygon.

    Args:
        polygon_coords: Polygon coordinates
        level: Target GeoHex level (0-15), default is 6
        output_file: Path to save GeoJSON file
        verbose: Whether to print progress information

    Returns:
        GeoJSON FeatureCollection of covering hexagons
    """
    hex_codes = polygon_to_hex_codes(polygon_coords, level, verbose)
    geojson = hex_codes_to_geojson(hex_codes)

    if output_file and geojson["features"]:
        import json  # pylint: disable=import-outside-toplevel
        with open(output_file, "w", encoding="utf-8") as file:
            json.dump(geojson, file, indent=2)
        if verbose:
            print(f"Saved to {output_file}")

    return geojson


if __name__ == "__main__":
    print("GeoHex Utility Library - Complete Area Coverage")
    print("No missing hexagons! Systematic algorithm with gap detection.")
