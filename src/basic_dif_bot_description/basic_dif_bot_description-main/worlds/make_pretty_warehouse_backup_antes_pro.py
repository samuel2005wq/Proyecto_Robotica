from pathlib import Path

WORLD_PATH = Path("aws_like_warehouse_gz.sdf")

def material_block(ambient, diffuse, specular="0.08 0.08 0.08 1", emissive="0 0 0 1"):
    return f"""
          <material>
            <ambient>{ambient}</ambient>
            <diffuse>{diffuse}</diffuse>
            <specular>{specular}</specular>
            <emissive>{emissive}</emissive>
          </material>"""

def box_model(name, pose, size, ambient, diffuse, collision=True, emissive="0 0 0 1"):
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
          {material_block(ambient, diffuse, emissive=emissive)}
        </visual>
      </link>
    </model>
"""

def point_light(name, pose, diffuse="0.95 0.95 0.90 1", specular="0.15 0.15 0.15 1", attenuation_range="20"):
    return f"""
    <light name="{name}" type="point">
      <pose>{pose}</pose>
      <diffuse>{diffuse}</diffuse>
      <specular>{specular}</specular>
      <attenuation>
        <range>{attenuation_range}</range>
        <constant>0.6</constant>
        <linear>0.03</linear>
        <quadratic>0.002</quadratic>
      </attenuation>
      <cast_shadows>false</cast_shadows>
    </light>
"""

def rack_model(name, x, y, yaw=0.0):
    parts = []

    # colisión general del rack
    parts.append(f"""
        <collision name="{name}_collision">
          <geometry>
            <box>
              <size>6.8 0.65 2.0</size>
            </box>
          </geometry>
        </collision>
    """)

    metal_amb = "0.25 0.27 0.30 1"
    metal_dif = "0.38 0.42 0.47 1"
    shelf_amb = "0.70 0.71 0.74 1"
    shelf_dif = "0.82 0.83 0.86 1"

    # repisas
    for i, z in enumerate([0.35, 0.95, 1.55]):
        parts.append(f"""
        <visual name="{name}_shelf_{i}">
          <pose>0 0 {z} 0 0 0</pose>
          <geometry>
            <box>
              <size>6.8 0.55 0.08</size>
            </box>
          </geometry>
          {material_block(shelf_amb, shelf_dif)}
        </visual>
        """)

    # postes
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
          {material_block(metal_amb, metal_dif)}
        </visual>
        """)

    # cajas decorativas
    box_colors = [
        ("0.58 0.41 0.22 1", "0.74 0.57 0.35 1"),
        ("0.66 0.48 0.26 1", "0.82 0.63 0.39 1"),
        ("0.50 0.37 0.22 1", "0.66 0.49 0.31 1"),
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
          {material_block(amb, dif)}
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
      <ambient>0.88 0.88 0.88 1</ambient>
      <background>0.96 0.97 0.99 1</background>
      <shadows>true</shadows>
      <grid>false</grid>
    </scene>

    <light type="directional" name="warehouse_sun">
      <cast_shadows>false</cast_shadows>
      <pose>0 0 18 0 0 0</pose>
      <diffuse>0.82 0.82 0.82 1</diffuse>
      <specular>0.10 0.10 0.10 1</specular>
      <direction>-0.30 0.15 -1.0</direction>
    </light>
"""

# Luces de techo
world += point_light("ceiling_light_1", "-8 -5 3.8 0 0 0")
world += point_light("ceiling_light_2", "-8 5 3.8 0 0 0")
world += point_light("ceiling_light_3", "8 -5 3.8 0 0 0")
world += point_light("ceiling_light_4", "8 5 3.8 0 0 0")
world += point_light("ceiling_light_center", "0 0 4.0 0 0 0", diffuse="1.0 1.0 0.96 1", attenuation_range="24")

# Piso base grande
world += box_model(
    "warehouse_floor_base",
    "0 0 -0.03 0 0 0",
    "32 24 0.06",
    "0.83 0.83 0.83 1",
    "0.90 0.90 0.90 1"
)

# Piso interno tipo baldosa
tile_size = 1.0
x_min, x_max = -12, 12
y_min, y_max = -9, 9

tile_id = 0
for ix, x in enumerate(range(x_min, x_max)):
    for iy, y in enumerate(range(y_min, y_max)):
        if (ix + iy) % 2 == 0:
            amb = "0.82 0.82 0.82 1"
            dif = "0.93 0.93 0.93 1"
        else:
            amb = "0.76 0.76 0.76 1"
            dif = "0.87 0.87 0.87 1"

        world += box_model(
            f"floor_tile_{tile_id}",
            f"{x + 0.5} {y + 0.5} 0.001 0 0 0",
            f"{tile_size} {tile_size} 0.01",
            amb,
            dif,
            collision=False
        )
        tile_id += 1

# Líneas amarillas
yellow_amb = "0.90 0.78 0.10 1"
yellow_dif = "1.0 0.86 0.12 1"

world += box_model("yellow_lane_center", "0 0 0.015 0 0 0", "28 0.08 0.01", yellow_amb, yellow_dif, collision=False)
world += box_model("yellow_lane_top", "0 3.2 0.015 0 0 0", "28 0.08 0.01", yellow_amb, yellow_dif, collision=False)
world += box_model("yellow_lane_bottom", "0 -3.2 0.015 0 0 0", "28 0.08 0.01", yellow_amb, yellow_dif, collision=False)
world += box_model("yellow_lane_vertical", "12 0 0.015 0 0 0", "0.08 20 0.01", yellow_amb, yellow_dif, collision=False)

# Zona azul
world += box_model("warehouse_start_zone", "-13 -8 0.02 0 0 0", "3.0 2.2 0.01",
                   "0.28 0.65 0.88 1", "0.42 0.78 0.97 1", collision=False)

# Paredes
wall_amb = "0.80 0.81 0.83 1"
wall_dif = "0.93 0.93 0.94 1"
world += box_model("warehouse_wall_back", "0 12 1.4 0 0 0", "32 0.25 2.8", wall_amb, wall_dif)
world += box_model("warehouse_wall_front", "0 -12 1.4 0 0 0", "32 0.25 2.8", wall_amb, wall_dif)
world += box_model("warehouse_wall_right", "16 0 1.4 0 0 0", "0.25 24 2.8", wall_amb, wall_dif)
world += box_model("warehouse_wall_left", "-16 0 1.4 0 0 0", "0.25 24 2.8", wall_amb, wall_dif)

# Racks
world += rack_model("warehouse_rack_a1", -7, 5)
world += rack_model("warehouse_rack_a2", 5, 5)
world += rack_model("warehouse_rack_b1", -7, 0)
world += rack_model("warehouse_rack_b2", 5, 0)
world += rack_model("warehouse_rack_c1", -7, -5)
world += rack_model("warehouse_rack_c2", 5, -5)

# Cajas grandes externas
world += box_model("pallet_box_1", "12 7 0.5 0 0 0", "1.4 1.2 1.0", "0.58 0.41 0.22 1", "0.76 0.58 0.35 1")
world += box_model("pallet_box_2", "12 -6 0.5 0 0 0.4", "1.6 1.0 1.0", "0.66 0.48 0.26 1", "0.84 0.64 0.39 1")
world += box_model("pallet_box_3", "-13 6 0.35 0 0 -0.3", "1.0 1.0 0.7", "0.52 0.38 0.22 1", "0.68 0.50 0.31 1")

world += """
  </world>
</sdf>
"""

WORLD_PATH.write_text(world)
print(f"Archivo generado: {WORLD_PATH.resolve()}")
