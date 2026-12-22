#!/bin/bash
# stores the measured shapes of all beasts; run it after models were rebuilt and imported
cd "$(dirname "$0")/.."; godot --headless --path . res://scenes/shapes.tscn 2>&1 | grep -E "shapes of|ERROR.*gd|Parse"
