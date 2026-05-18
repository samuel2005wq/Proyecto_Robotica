from pathlib import Path

WORLD_PATH = Path("aws_like_warehouse_gz.sdf")


def material_block(
    ambient,
    diffuse,
    specular="0.06 0.06 0.06 1",
    emissive="0 0 0 1"
):
    return f"""
          <material>
            <ambient>{ambient}</ambient>
            <diffuse>{diffuse}</diffuse>
            <specular>{specular}</specular>
            <emissive>{emissive}</emissive>
          </material>"""


def box_model(
    name,
    pose,
    size,
    ambient,
    diffuse,
    collision=True,
    specular="0.06 0.06 0.06 1",
    emissive="0 0 0 1"
):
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
          {material_block(ambient, diffuse, specular, emissive)}
        </visual>
      </link>
    </model>
"""

def detectable_box_model(
    name,
    visual_pose,
    visual_size,
    detection_pose,
    detection_size,
    ambient,
    diffuse
):
    return f"""
    <model name="{name}">
      <static>true</static>

      <link name="{name}_link">

        <!-- Colisión principal para que el LiDAR detecte el objeto desde abajo -->
        <collision name="{name}_detection_collision">
          <pose>{detection_pose}</pose>
          <geometry>
            <box>
              <size>{detection_size}</size>
            </box>
          </geometry>
        </collision>

        <!-- Visual real de la caja -->
        <visual name="{name}_visual_box">
          <pose>{visual_pose}</pose>
          <geometry>
            <box>
              <size>{visual_size}</size>
            </box>
          </geometry>
          {material_block(ambient, diffuse, "0.02 0.02 0.02 1")}
        </visual>

        <!-- Panel visual bajito/discreto para que se entienda que hay obstáculo -->
        <visual name="{name}_detection_panel_visual">
          <pose>{detection_pose}</pose>
          <geometry>
            <box>
              <size>{detection_size}</size>
            </box>
          </geometry>
          {material_block("0.42 0.32 0.22 1", "0.54 0.40 0.26 1", "0.02 0.02 0.02 1")}
        </visual>

      </link>
    </model>
"""

def point_light(
    name,
    pose,
    diffuse="0.58 0.58 0.54 1",
    specular="0.06 0.06 0.06 1",
    attenuation_range="16"
):
    return f"""
    <light name="{name}" type="point">
      <pose>{pose}</pose>
      <diffuse>{diffuse}</diffuse>
      <specular>{specular}</specular>
      <attenuation>
        <range>{attenuation_range}</range>
        <constant>0.95</constant>
        <linear>0.025</linear>
        <quadratic>0.004</quadratic>
      </attenuation>
      <cast_shadows>false</cast_shadows>
    </light>
"""


def ceiling_lamp(name, x, y):
    # Lámpara visible + luz puntual suave
    lamp = ""
    lamp += box_model(
        f"{name}_fixture",
        f"{x} {y} 3.15 0 0 0",
        "1.7 0.22 0.08",
        "0.75 0.75 0.72 1",
        "0.86 0.86 0.82 1",
        collision=False,
        specular="0.12 0.12 0.12 1"
    )
    lamp += box_model(
        f"{name}_glow",
        f"{x} {y} 3.08 0 0 0",
        "1.4 0.12 0.025",
        "0.85 0.82 0.55 1",
        "1.0 0.92 0.55 1",
        collision=False,
        emissive="0.55 0.48 0.20 1"
    )
    lamp += point_light(
        f"{name}_light",
        f"{x} {y} 3.0 0 0 0",
        diffuse="0.62 0.60 0.54 1",
        attenuation_range="14"
    )
    return lamp


def pallet_model(name, x, y, yaw=0.0):
    wood_amb = "0.42 0.28 0.14 1"
    wood_dif = "0.56 0.38 0.20 1"

    parts = f"""
    <model name="{name}">
      <static>true</static>
      <pose>{x} {y} 0 0 0 {yaw}</pose>
      <link name="{name}_link">
        <collision name="{name}_collision">
          <geometry>
            <box>
              <size>1.2 0.9 0.18</size>
            </box>
          </geometry>
        </collision>
    """

    plank_positions = [-0.35, 0.0, 0.35]
    for i, py in enumerate(plank_positions):
        parts += f"""
        <visual name="{name}_top_plank_{i}">
          <pose>0 {py} 0.16 0 0 0</pose>
          <geometry>
            <box>
              <size>1.2 0.12 0.08</size>
            </box>
          </geometry>
          {material_block(wood_amb, wood_dif, "0.03 0.03 0.03 1")}
        </visual>
        """

    support_positions = [-0.45, 0.0, 0.45]
    for i, px in enumerate(support_positions):
        parts += f"""
        <visual name="{name}_support_{i}">
          <pose>{px} 0 0.07 0 0 0</pose>
          <geometry>
            <box>
              <size>0.12 0.85 0.10</size>
            </box>
          </geometry>
          {material_block("0.34 0.22 0.12 1", "0.48 0.31 0.17 1")}
        </visual>
        """

    parts += """
      </link>
    </model>
    """
    return parts


def rack_model(name, x, y, yaw=0.0):
    parts = []

    # Colisión simple para que el LiDAR detecte bien el rack
    parts.append(f"""
        <collision name="{name}_collision">
          <geometry>
            <box>
              <size>6.8 0.65 2.0</size>
            </box>
          </geometry>
        </collision>
    """)
        # Paneles continuos detectables por el LiDAR.
    # Son superficies verticales visibles para que el mapa no interprete huecos atravesables.
    scan_panel_amb = "0.28 0.30 0.32 1"
    scan_panel_dif = "0.42 0.44 0.46 1"

    parts.append(f"""
        <visual name="{name}_scan_panel_front">
          <pose>0 -0.36 0.65 0 0 0</pose>
          <geometry>
            <box>
              <size>6.8 0.12 1.1</size>
            </box>
          </geometry>
          {material_block(scan_panel_amb, scan_panel_dif, "0.08 0.08 0.08 1")}
        </visual>

        <visual name="{name}_scan_panel_back">
          <pose>0 0.36 0.65 0 0 0</pose>
          <geometry>
            <box>
              <size>6.8 0.12 1.1</size>
            </box>
          </geometry>
          {material_block(scan_panel_amb, scan_panel_dif, "0.08 0.08 0.08 1")}
        </visual>

        <visual name="{name}_scan_panel_left">
          <pose>-3.4 0 0.65 0 0 0</pose>
          <geometry>
            <box>
              <size>0.12 0.72 1.1</size>
            </box>
          </geometry>
          {material_block(scan_panel_amb, scan_panel_dif, "0.08 0.08 0.08 1")}
        </visual>

        <visual name="{name}_scan_panel_right">
          <pose>3.4 0 0.65 0 0 0</pose>
          <geometry>
            <box>
              <size>0.12 0.72 1.1</size>
            </box>
          </geometry>
          {material_block(scan_panel_amb, scan_panel_dif, "0.08 0.08 0.08 1")}
        </visual>
    """)
    metal_amb = "0.22 0.24 0.27 1"
    metal_dif = "0.36 0.39 0.43 1"
    shelf_amb = "0.58 0.60 0.62 1"
    shelf_dif = "0.70 0.72 0.74 1"

    # Repisas
    for i, z in enumerate([0.35, 0.95, 1.55]):
        parts.append(f"""
        <visual name="{name}_shelf_{i}">
          <pose>0 0 {z} 0 0 0</pose>
          <geometry>
            <box>
              <size>6.8 0.55 0.08</size>
            </box>
          </geometry>
          {material_block(shelf_amb, shelf_dif, "0.12 0.12 0.12 1")}
        </visual>
        """)

    # Postes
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
          {material_block(metal_amb, metal_dif, "0.15 0.15 0.15 1")}
        </visual>
        """)

    # Cajas decorativas en racks
    box_colors = [
        ("0.48 0.34 0.18 1", "0.64 0.47 0.27 1"),
        ("0.57 0.40 0.22 1", "0.73 0.54 0.33 1"),
        ("0.42 0.31 0.20 1", "0.56 0.43 0.29 1"),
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
          {material_block(amb, dif, "0.02 0.02 0.02 1")}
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
      <ambient>0.46 0.46 0.46 1</ambient>
      <background>0.78 0.80 0.84 1</background>
      <shadows>true</shadows>
      <grid>false</grid>
    </scene>

    <light type="directional" name="warehouse_sun">
      <cast_shadows>false</cast_shadows>
      <pose>0 0 18 0 0 0</pose>
      <diffuse>0.48 0.48 0.48 1</diffuse>
      <specular>0.04 0.04 0.04 1</specular>
      <direction>-0.30 0.15 -1.0</direction>
    </light>
"""

# Luces visibles de techo
world += ceiling_lamp("ceiling_lamp_1", -8, -5)
world += ceiling_lamp("ceiling_lamp_2", -8, 5)
world += ceiling_lamp("ceiling_lamp_3", 8, -5)
world += ceiling_lamp("ceiling_lamp_4", 8, 5)
world += ceiling_lamp("ceiling_lamp_center", 0, 0)

# Piso base tipo concreto
world += box_model(
    "warehouse_floor_base",
    "0 0 -0.035 0 0 0",
    "32 24 0.07",
    "0.46 0.46 0.46 1",
    "0.58 0.58 0.58 1",
    specular="0.04 0.04 0.04 1"
)

# Baldosas grandes para que se vea texturizado pero no tan pesado
tile_size = 2.0
x_min, x_max = -12, 12
y_min, y_max = -9, 9

tile_id = 0
x = x_min
while x < x_max:
    y = y_min
    while y < y_max:
        ix = int((x - x_min) / tile_size)
        iy = int((y - y_min) / tile_size)

        if (ix + iy) % 2 == 0:
            amb = "0.50 0.50 0.50 1"
            dif = "0.64 0.64 0.64 1"
        else:
            amb = "0.45 0.45 0.45 1"
            dif = "0.57 0.57 0.57 1"

        world += box_model(
            f"floor_tile_{tile_id}",
            f"{x + tile_size/2} {y + tile_size/2} 0.002 0 0 0",
            f"{tile_size} {tile_size} 0.01",
            amb,
            dif,
            collision=False,
            specular="0.03 0.03 0.03 1"
        )
        tile_id += 1
        y += tile_size
    x += tile_size

# Líneas amarillas más suaves
yellow_amb = "0.62 0.52 0.08 1"
yellow_dif = "0.78 0.66 0.12 1"

world += box_model("yellow_lane_center", "0 0 0.018 0 0 0", "28 0.08 0.012", yellow_amb, yellow_dif, collision=False)
world += box_model("yellow_lane_top", "0 3.2 0.018 0 0 0", "28 0.08 0.012", yellow_amb, yellow_dif, collision=False)
world += box_model("yellow_lane_bottom", "0 -3.2 0.018 0 0 0", "28 0.08 0.012", yellow_amb, yellow_dif, collision=False)
world += box_model("yellow_lane_vertical", "12 0 0.018 0 0 0", "0.08 20 0.012", yellow_amb, yellow_dif, collision=False)

# Zona azul de inicio/carga
world += box_model(
    "warehouse_start_zone",
    "-13 -8 0.022 0 0 0",
    "3.0 2.2 0.012",
    "0.18 0.45 0.62 1",
    "0.26 0.58 0.76 1",
    collision=False,
    specular="0.02 0.02 0.02 1"
)

# Paredes gris industrial
wall_amb = "0.58 0.59 0.60 1"
wall_dif = "0.72 0.73 0.74 1"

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

# Pallets
world += pallet_model("wood_pallet_1", 12, 7, 0.0)
world += pallet_model("wood_pallet_2", 12, -6, 0.4)
world += pallet_model("wood_pallet_3", -13, 6, -0.3)

# Cajas sobre pallets
world += detectable_box_model(
    "pallet_box_1",
    visual_pose="12 7 0.72 0 0 0",
    visual_size="1.2 0.9 0.9",
    detection_pose="12 7 0.55 0 0 0",
    detection_size="1.25 0.95 1.1",
    ambient="0.48 0.34 0.18 1",
    diffuse="0.66 0.48 0.29 1"
)

world += detectable_box_model(
    "pallet_box_2",
    visual_pose="12 -6 0.70 0 0 0.4",
    visual_size="1.3 0.85 0.85",
    detection_pose="12 -6 0.55 0 0 0.4",
    detection_size="1.35 0.95 1.1",
    ambient="0.57 0.40 0.22 1",
    diffuse="0.74 0.54 0.33 1"
)

world += detectable_box_model(
    "pallet_box_3",
    visual_pose="-13 6 0.55 0 0 -0.3",
    visual_size="0.9 0.9 0.65",
    detection_pose="-13 6 0.45 0 0 -0.3",
    detection_size="1.0 1.0 0.9",
    ambient="0.42 0.31 0.20 1",
    diffuse="0.58 0.43 0.28 1"
)

# Algunas cajas pequeñas sueltas
world += box_model(
    "loose_box_1",
    "-10 -8 0.3 0 0 0.2",
    "0.9 0.8 1.1",
    "0.52 0.36 0.18 1",
    "0.70 0.50 0.28 1"
)

world += box_model(
    "loose_box_2",
    "10 1.5 0.25 0 0 -0.4",
    "0.9 0.8 1.1",
    "0.50 0.34 0.18 1",
    "0.68 0.48 0.26 1"
)

world += """
  </world>
</sdf>
"""

WORLD_PATH.write_text(world)
print(f"Archivo generado: {WORLD_PATH.resolve()}")
