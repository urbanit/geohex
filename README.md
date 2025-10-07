# GeoHex Utility Script

A Python utility script providing enhanced functionality on top of the [py-geohex3](https://github.com/harikitech/py-geohex3/tree/master) library for working with GeoHex zones.

## Features

- **Point to Hex**: Convert latitude/longitude coordinates to GeoHex codes
- **Polygon to Hex**: Find all GeoHex codes that cover a polygon area
- **GeoJSON Export**: Convert hex codes to GeoJSON format for visualization
- **Coverage Analysis**: Validate how well hex codes cover a polygon
- **Zone Information**: Get detailed information about GeoHex zones

## Installation

1. **Clone or download** this repository
2. **Navigate** to the project directory:
   ```powershell
   cd C:\Projects\geohex
   ```
3. **Activate the virtual environment** (if already created):
   ```powershell
   & .\.venv\Scripts\Activate.ps1
   ```
4. **Or set up from scratch**:
   ```powershell
   python -m venv .venv
   & .\.venv\Scripts\Activate.ps1
   pip install py-geohex3==1.0.0 shapely
   ```

## Usage

### Running the Demo

First, activate the virtual environment, then run the script:

```powershell
# Activate the virtual environment
& .\.venv\Scripts\Activate.ps1

# Run the script
python geohex_utils.py
```

Or run directly without activating (using full path):

```powershell
C:\Projects\geohex\.venv\Scripts\python.exe geohex_utils.py
```

### Using as a Module

Import and use the functions in your own code:

```python
from geohex_utils import get_zone_by_location, polygon_to_hex_codes, validate_polygon_coverage

# Example 1: Point to Hex
zone = get_zone_by_location(35.6762, 139.6503, 7)  # Tokyo coordinates
print(f"Hex Code: {zone.code}")
print(f"Center: ({zone.lat}, {zone.lon})")
print(f"Size: {zone.get_hex_size()} meters")

# Example 2: Polygon to Hex Codes
tokyo_polygon = [
    (139.65, 35.67),   # longitude, latitude
    (139.66, 35.67), 
    (139.66, 35.68),
    (139.65, 35.68),
    (139.65, 35.67)    # Close the polygon
]

hex_codes = polygon_to_hex_codes(tokyo_polygon, level=8)
print(f"Found {len(hex_codes)} hexagons: {sorted(list(hex_codes))}")

# Example 3: Convert to GeoJSON
geojson = hex_codes_to_geojson(hex_codes)
print(f"Generated GeoJSON with {len(geojson['features'])} features")

# Example 4: Direct polygon to GeoJSON
geojson = polygon_to_geojson(polygon, level=8)

# Example 5: Save GeoJSON to file
import json
with open('hexagons.geojson', 'w') as f:
    json.dump(geojson, f, indent=2)

# Example 6: Coverage Analysis
validation = validate_polygon_coverage(tokyo_polygon, hex_codes)
print(f"Coverage: {validation['coverage_percentage']:.1f}%")
print(f"Efficiency: {validation['efficiency_percentage']:.1f}%")
```

## API Reference

### `get_zone_by_location(latitude, longitude, level=7)`

Convert a geographic point to a GeoHex zone.

**Parameters:**
- `latitude` (float): Latitude coordinate (-90 to 90)
- `longitude` (float): Longitude coordinate (-180 to 180)  
- `level` (int): GeoHex level (0-15), default is 7

**Returns:**
- `geohex.Zone`: GeoHex zone object with properties:
  - `code`: Hex code string (e.g., "XM4885513")
  - `lat`, `lon`: Center coordinates
  - `get_level()`: Hex level
  - `get_hex_size()`: Hex size in meters
  - `get_hex_coors()`: Hex polygon vertices

**Example:**
```python
zone = get_zone_by_location(35.6762, 139.6503, 7)
print(zone.code)  # "XM4885513"
```

### `polygon_to_hex_codes(polygon_coords, level=7)`

Find all GeoHex codes that cover a polygon area.

**Parameters:**
- `polygon_coords` (List[Tuple[float, float]]): List of (longitude, latitude) tuples
- `level` (int): Target GeoHex level (0-15), default is 7

**Returns:**
- `Set[str]`: Set of hex codes that intersect with the polygon

**Example:**
```python
polygon = [
    (139.65, 35.67), (139.66, 35.67),
    (139.66, 35.68), (139.65, 35.68),
    (139.65, 35.67)  # Must close the polygon
]
hex_codes = polygon_to_hex_codes(polygon, 6)
```

### `get_zone_by_code(hex_code)`

Convert a hex code back to a GeoHex zone object.

**Parameters:**
- `hex_code` (str): GeoHex code (e.g., "XM4885513")

**Returns:**
- `geohex.Zone`: GeoHex zone object or None if invalid

**Example:**
```python
zone = get_zone_by_code("XM4885513")
print(f"Center: ({zone.lat}, {zone.lon})")
```

### `hex_codes_to_geojson(hex_codes, include_properties=True)`

Convert a set of GeoHex codes to GeoJSON format.

**Parameters:**
- `hex_codes` (Set[str]): Set of hex codes to convert
- `include_properties` (bool): Whether to include hex properties in features

**Returns:**
- `dict`: GeoJSON FeatureCollection with polygon features for each hex

**Example:**
```python
hex_codes = polygon_to_hex_codes(polygon, 7)
geojson = hex_codes_to_geojson(hex_codes)
print(f"Generated {len(geojson['features'])} features")
```

### `polygon_to_geojson(polygon_coords, level=7, include_properties=True)`

Convert a polygon directly to GeoJSON of covering hexagons.

**Parameters:**
- `polygon_coords` (List[Tuple[float, float]]): Polygon coordinates  
- `level` (int): Target GeoHex level (0-15), default is 7
- `include_properties` (bool): Whether to include hex properties in features

**Returns:**
- `dict`: GeoJSON FeatureCollection of covering hexagons

**Example:**
```python
geojson = polygon_to_geojson(polygon, level=6)
# Save to file
import json
with open('hexagons.geojson', 'w') as f:
    json.dump(geojson, f, indent=2)
```

### `validate_polygon_coverage(polygon_coords, hex_codes)`

Analyze how well a set of hex codes covers a polygon.

**Parameters:**
- `polygon_coords` (List[Tuple[float, float]]): Polygon coordinates
- `hex_codes` (Set[str]): Set of hex codes to validate

**Returns:**
- `dict`: Coverage statistics including:
  - `coverage_percentage`: Percentage of polygon covered
  - `efficiency_percentage`: Efficiency ratio (covered/total hex area)
  - `target_area`: Original polygon area
  - `covered_area`: Area covered by hexes
  - `total_hex_area`: Total area of all hexes
  - `num_hexes`: Number of hexes used

**Example:**
```python
validation = validate_polygon_coverage(polygon, hex_codes)
print(f"Coverage: {validation['coverage_percentage']:.1f}%")
```

## Algorithm Details

### Polygon to Hex Algorithm

The `polygon_to_hex_codes` function uses an efficient grid-based sampling approach:

1. **Bounding Box**: Calculate the polygon's bounding rectangle
2. **Grid Sampling**: Sample points within the bounding box at a resolution based on the hex level
3. **Interior Points**: Find hex codes for points inside the polygon
4. **Boundary Sampling**: Sample additional points along polygon edges to catch boundary hexes
5. **Intersection Testing**: Verify hex polygons actually intersect with the target polygon

This approach is inspired by H3's `polygonToCells` algorithm but adapted for the GeoHex coordinate system.

### Performance Considerations

- **Grid Resolution**: Automatically scales with hex level for optimal performance
- **Level 6**: ~12x12 grid sampling (144 points)
- **Level 8**: ~16x16 grid sampling (256 points)
- **Boundary Sampling**: 20 points per polygon edge

## GeoHex Levels

GeoHex uses levels 0-15 where:
- **Level 0**: Largest hexes (country/continent scale)
- **Level 7**: ~339m hex size (neighborhood scale) - default
- **Level 10**: ~42m hex size (building scale)
- **Level 15**: Smallest hexes (~1.3m hex size)

## GeoJSON Output Format

The GeoJSON functions generate standard GeoJSON FeatureCollection format:

```json
{
  "type": "FeatureCollection",
  "features": [
    {
      "type": "Feature",
      "geometry": {
        "type": "Polygon",
        "coordinates": [[[lon1, lat1], [lon2, lat2], ...]]
      },
      "properties": {
        "hex_code": "XM488550",
        "level": 6,
        "center_lat": 35.665662,
        "center_lon": 139.670782,
        "hex_size_m": 1018.01,
        "x": 3752.0,
        "y": -1339.0
      }
    }
  ]
}
```

This format is compatible with:
- **Web mapping libraries**: Leaflet, Mapbox, OpenLayers
- **GIS software**: QGIS, ArcGIS, PostGIS
- **Online viewers**: geojson.io, GitHub, Observable
- **Analysis tools**: GeoPandas, Turf.js

## Dependencies

- `py-geohex3==1.0.0`: Core GeoHex library
- `shapely`: Geometric operations for polygon handling
- `typing`: Type hints support

## Example Output

```
GeoHex Utility Functions Demo
========================================

1. Single Point to Hex:
Location: 35.6762, 139.6503
Level: 7

Results:
Hex Code: XM4885513
Level: 7
Center Latitude: 35.67424087648244
Center Longitude: 139.65249199817097
Hex Size: 339.3369632000542
X: 11256
Y: -4015

2. Polygon to Hex Codes:
Polygon coordinates (lon, lat):
  Point 1: (139.65, 35.67)
  Point 2: (139.66, 35.67)
  Point 3: (139.66, 35.68)
  Point 4: (139.65, 35.68)

Finding hex codes at level 6...
Sampling 12x12 grid points...
Sampling polygon boundary...

Results:
Found 2 hexagons covering the polygon
Hex codes: ['XM488550', 'XM488551']

Details for first 3 hexes:
  XM488550: center=(35.665662, 139.670782), size=1018.0m
  XM488551: center=(35.678530, 139.643347), size=1018.0m

Coverage Analysis:
  Coverage: 100.0%
  Efficiency: 7.1%
  Target area: 0.00010000 sq degrees
  Covered area: 0.00010000 sq degrees
  Total hex area: 0.00141207 sq degrees
```

## License

This project builds upon the py-geohex3 library. Please refer to the original [py-geohex3 repository](https://github.com/harikitech/py-geohex3/tree/master) for licensing information.

## Contributing

Feel free to submit issues and enhancement requests!