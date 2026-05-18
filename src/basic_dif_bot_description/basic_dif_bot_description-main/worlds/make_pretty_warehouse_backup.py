from pathlib import Path

WORLD_PATH = Path("aws_like_warehouse_gz.sdf")

def material(name, ambient, diffuse, specular="0.05 0.05 0.05 1"):
    return f"""
          <material>
            <ambient>{ambient}</ambient>
            <diffuse>{diffuse}</diffuse>
            <specular>{specular}</specular>
          </material>"""

def box_model(name, pose, size, ambient, diffuse, collision=True):
    collision_block = ""
    if collision:
        collision_block = f"""
        <collision name="{name}_collision">
          <geometry>
            <box>
              <size>{size}</size>
            </box>
          </geometry>
        </collision>"""

    return f"""
    <model name="{name}">
      <static>true</static>
      <pose>{pose}</pose>
      <link name="{name}_link">
        {collision_block}
        <visual name="{name}_visual">
          <geometry>
            <box>
              <size>{size}</size>
            </box>
          </geometry>
          {material(name, ambient, diffuse)}
        </visual>
      </link>
    </model>
"""

def rack_model(name, x, y, yaw=0.0):
    # Rack visual compuesto de postes y repisas.
    # La colisión principal es una caja invisible/ligera para que el lidar detecte bien el obstáculo.
    parts = []

    # Collision general del rack
    parts.append(f"""
        <collision name="{name}_collision">
          <geometry>
            <box>
              <size>6.8 0.65 2.0</size>
            </box>
          </geometry>
        </collision>
    """)

    metal_amb = "0.18 0.20 0.24 1"
    metal_dif = "0.30 0.34 0.40 1"
    shelf_amb = "0.48 0.50 0.54 1"
    shelf_dif = "0.62 0.64 0.68 1"

    # Repisas horizontales
    for i, z in enumerate([0.35, 0.95, 1.55]):
        parts.append(f"""
        <visual name="{name}_shelf_{i}">
          <pose>0 0 {z} 0 0 0</pose>
          <geometry>
            <box>
              <size>6.8 0.55 0.08</size>
            </box>
          </geometry>
          {material(name, shelf_amb, shelf_dif, "0.18 0.18 0.18 1")}
        </visual>
        """)

    # Postes verticales
    post_positions = [
        (-3.25, -0.28), (-3.25, 0.28),
        (0.0, -0.28), (0.0, 0.28),
        (3.25, -0.28), (3.25, 0.28),
    ]

    for i, (px, py) in enumerate(post_positions):
        parts.append(f"""
        <visual name="{name}_post_{i}">
          <pose>{px} {py} 1.0 0 0 0</pose>
          <geometry>
            <box>
              <size>0.08 0.08 2.0</size>
            </box>
          </geometry>
          {material(name, metal_amb, metal_dif, "0.25 0.25 0.25 1")}
        </visual>
        """)

    # Cajas sobre repisas, visuales solamente
    box_colors = [
        ("0.58 0.41 0.22 1", "0.72 0.53 0.31 1"),
        ("0.68 0.50 0.29 1", "0.80 0.62 0.38 1"),
        ("0.45 0.36 0.24 1", "0.60 0.48 0.32 1"),
    ]

    small_boxes = [
        (-2.4, 0.0, 0.58, 0.55, 0.35, 0.35),
        (-1.5, 0.0, 1.18, 0.55, 0.35, 0.35),
        (-0.4, 0.0, 0.58, 0.65, 0.38, 0.35),
        (1.0, 0.0, 1.18, 0.55, 0.35, 0.35),
        (2.2, 0.0, 1.78, 0.70, 0.40, 0.35),
    ]

    for i, (bx, by, bz, sx, sy, sz) in enumerate(small_boxes):
        amb, dif = box_colors[i % len(box_colors)]
        parts.append(f"""
        <visual name="{name}_stored_box_{i}">
          <pose>{bx} {by} {bz} 0 0 0</pose>
          <geometry>
            <box>
              <size>{sx} {sy} {sz}</size>
            </box>
          </geometry>
          {material(name, amb, dif, "0.02 0.02 0.02 1")}
        </visual>
        """)

    return f"""
    <model name="{name}">
      <static>true</static>
      <pose>{x} {y} 0 0 0 {yaw}</pose>
      <link name="{name}_link">
        {''.join(parts)}
      </link>
    </model>
"""

world = """<?xml version="1.0" ?>
<sdf version="1.9">
  <world name="aws_like_warehouse_world">

    <plugin filename="gz-sim-physics-system" name="gz::sim::systems::Physics"/>
    <plugin filename="gz-sim-user-commands-system" name="gz::sim::systems::UserCommands"/>
    <plugin filename="gz-sim-scene-broadcaster-system" name="gz::sim::systems::SceneBroadcaster"/>

    <gravity>0 0 -9.81</gravity>

    <scene>
      <ambient>0.78 0.78 0.78 1</ambient>
      <background>0.93 0.95 0.98 1</background>
      <shadows>true</shadows>
      <grid>true</grid>
    </scene>

    <light type="directional" name="warehouse_sun">
      <cast_shadows>false</cast_shadows>
      <pose>0 0 14 0 0 0</pose>
      <diffuse>0.95 0.95 0.95 1</diffuse>
      <specular>0.2 0.2 0.2 1</specular>
      <direction>-0.4 0.2 -1.0</direction>
    </light>
"""

# Piso
world += box_model(
    "warehouse_floor",
    "0 0 -0.01 0 0 0",
    "32 24 0.02",
    "0.78 0.78 0.78 1",
    "0.88 0.88 0.88 1",
)

# Líneas amarillas
world += box_model("yellow_lane_center", "0 0 0.025 0 0 0", "28 0.08 0.01", "1.0 0.78 0.05 1", "1.0 0.82 0.08 1", False)
world += box_model("yellow_lane_top", "0 3.2 0.025 0 0 0", "28 0.08 0.01", "1.0 0.78 0.05 1", "1.0 0.82 0.08 1", False)
world += box_model("yellow_lane_bottom", "0 -3.2 0.025 0 0 0", "28 0.08 0.01", "1.0 0.78 0.05 1", "1.0 0.82 0.08 1", False)
world += box_model("yellow_lane_vertical", "12 0 0.025 0 0 0", "0.08 20 0.01", "1.0 0.78 0.05 1", "1.0 0.82 0.08 1", False)

# Paredes
wall_amb = "0.74 0.76 0.78 1"
wall_dif = "0.86 0.87 0.88 1"
world += box_model("warehouse_wall_back", "0 12 1.25 0 0 0", "32 0.25 2.5", wall_amb, wall_dif)
world += box_model("warehouse_wall_front", "0 -12 1.25 0 0 0", "32 0.25 2.5", wall_amb, wall_dif)
world += box_model("warehouse_wall_right", "16 0 1.25 0 0 0", "0.25 24 2.5", wall_amb, wall_dif)
world += box_model("warehouse_wall_left", "-16 0 1.25 0 0 0", "0.25 24 2.5", wall_amb, wall_dif)

# Racks bonitos
world += rack_model("warehouse_rack_a1", -7, 5)
world += rack_model("warehouse_rack_a2", 5, 5)
world += rack_model("warehouse_rack_b1", -7, 0)
world += rack_model("warehouse_rack_b2", 5, 0)
world += rack_model("warehouse_rack_c1", -7, -5)
world += rack_model("warehouse_rack_c2", 5, -5)

# Cajas/pallets
world += box_model("pallet_box_1", "12 7 0.5 0 0 0", "1.4 1.2 1.0", "0.58 0.41 0.22 1", "0.72 0.53 0.31 1")
world += box_model("pallet_box_2", "12 -6 0.5 0 0 0.4", "1.6 1.0 1.0", "0.68 0.50 0.29 1", "0.80 0.62 0.38 1")
world += box_model("pallet_box_3", "-13 -8 0.35 0 0 -0.3", "1.0 1.0 0.7", "0.60 0.43 0.25 1", "0.70 0.52 0.32 1")

# Zona de salida azul
world += box_model("warehouse_start_zone", "-13 -9 0.03 0 0 0", "3.5 2.5 0.02", "0.18 0.55 0.80 1", "0.20 0.62 0.90 1", False)

world += """
  </world>
</sdf>
"""

WORLD_PATH.write_text(world)
print(f"Archivo generado: {WORLD_PATH.resolve()}")
