import trimesh
from pathlib import Path

source = "meshes/original/base_link_assembly.stl"

output_dir = Path("meshes/derived")
output_dir.mkdir(parents=True, exist_ok=True)

assembly = trimesh.load(source, force="mesh")
components = assembly.split(only_watertight=False)

# Component 5 is the chassis.
chassis = components[4]
chassis.export(output_dir / "base_chassis.stl")

# Components 1–4 are the four wheels.
wheel_names = [
    "wheel_fl.stl",
    "wheel_fr.stl",
    "wheel_rl.stl",
    "wheel_rr.stl"
]

for component, name in zip(components[:4], wheel_names):
    component.export(output_dir / name)

print("Exported components:")
for file in sorted(output_dir.glob("*.stl")):
    mesh = trimesh.load(file, force="mesh")
    print(
        file,
        "| dimensions:", mesh.extents,
        "| watertight:", mesh.is_watertight
    )
