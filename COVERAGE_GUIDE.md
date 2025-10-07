# Coverage Calculator Usage Guide

## Quick Start

```powershell
# Activate virtual environment
& .\.venv\Scripts\Activate.ps1

# Calculate coverage at different levels
python calculate_coverage.py 6      # ~1km hexagons
python calculate_coverage.py 7      # ~339m hexagons
python calculate_coverage.py 8      # ~113m hexagons

# Save GeoJSON output for visualization
python calculate_coverage.py 6 --save-geojson
```

## Files

- **polygon.txt** - Contains Los Angeles polygon coordinates (48 vertices)
- **calculate_coverage.py** - Script to calculate hexagon coverage
- **coverage_level_X.geojson** - Output files (when using --save-geojson)

## Polygon.txt Format

```
# Comments start with #
longitude, latitude
-79.76259,42.26986
-79.76259,42.00014
...
```

## Expected Performance (NY State)

| Level | Hex Size | Hexagons | Time (approx) |
|-------|----------|----------|---------------|
| 5     | ~3km     | ~11K     | ~30 seconds   |
| 6     | ~1km     | ~40K     | ~70 seconds   |
| 7     | ~339m    | ~360K    | ~90 seconds   |
| 8     | ~113m    | ~3.2M    | ~15 minutes   |

## Custom Polygons

1. Edit `polygon.txt` with your own coordinates
2. Format: `longitude, latitude` (one per line)
3. Polygon will be automatically closed
4. Run the script with your desired level

## Tips

- Start with level 6 to test (faster)
- Use --save-geojson to visualize results in QGIS, geojson.io, etc.
- Higher levels take exponentially longer
- The algorithm ensures 100% coverage (no missing hexagons!)
