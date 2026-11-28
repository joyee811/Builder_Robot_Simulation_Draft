#!/usr/bin/env python3

import numpy as np
import trimesh

from pathlib import Path


# Package directory
PACKAGE_DIR = Path(__file__).resolve().parent.parent

# Source and destination
SOURCE_DIR = PACKAGE_DIR / "meshes"
OUTPUT_DIR = PACKAGE_DIR / "meshes" / "ros"

# Fusion-to-ROS coordinate transformation
R = np.array([
    [0,  0, 1],
    [-1, 0, 0],
    [0,  1, 0]
])

# Components to convert
FILES = [
    "base_link.stl",
    "wheel_fl_link.stl",
    "wheel_fr_link.stl",
    "wheel_rl_link.stl",
    "wheel_rr_link.stl"
]


def convert_mesh(filename):

    source = SOURCE_DIR / filename
    destination = OUTPUT_DIR / filename

    if not source.exists():
        raise FileNotFoundError(source)

    # Load original STL
    mesh = trimesh.load(
        source,
        force="mesh",
        process=False
    )

    # Apply coordinate transformation
    transform = np.eye(4)
    transform[:3, :3] = R

    mesh.apply_transform(transform)

    # Export converted mesh
    mesh.export(destination)

    print(f"\nConverted: {filename}")
    print(f"Output: {destination}")

    print("ROS bounds (mm):")
    print(mesh.bounds)

    print("ROS dimensions (mm):")
    print(mesh.extents)


def main():

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    print("BR ROBOT MESH COORDINATE CONVERSION")
    print("Fusion coordinates -> ROS coordinates")

    for filename in FILES:
        convert_mesh(filename)

    print("\nAll five meshes converted successfully.")


if __name__ == "__main__":
    main()