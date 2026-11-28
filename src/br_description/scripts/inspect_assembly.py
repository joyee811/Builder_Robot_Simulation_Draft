import trimesh
import numpy as np

# Load assembled robot STL
file_path = "meshes/original/base_link_assembly.stl"

mesh = trimesh.load(file_path, force="mesh")

print("\n========== ASSEMBLY INFORMATION ==========")

print("Total vertices:", len(mesh.vertices))
print("Total faces:", len(mesh.faces))
print("Overall dimensions (mm):", mesh.extents)
print("Overall centre (mm):", mesh.centroid)

# Separate connected components
components = mesh.split(only_watertight=False)

print("\n========== CONNECTED COMPONENTS ==========")

print("Number of components:", len(components))

for i, component in enumerate(components):

    print(f"\nComponent {i + 1}")

    print("Vertices:", len(component.vertices))
    print("Faces:", len(component.faces))

    print("Dimensions (mm):",
          np.round(component.extents, 3))

    print("Centre (mm):",
          np.round(component.centroid, 3))

    print("Bounding box (mm):")
    print(np.round(component.bounds, 3))

    print("Watertight:", component.is_watertight)

print("\n========== INSPECTION COMPLETE ==========")
