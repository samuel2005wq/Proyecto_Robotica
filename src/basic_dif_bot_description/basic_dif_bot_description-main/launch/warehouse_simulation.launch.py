import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription, ExecuteProcess, TimerAction
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch_ros.actions import Node
import xacro

def generate_launch_description():
    # 1. Definir nombres de paquetes y archivos
    nombre_paquete_robot = 'basic_dif_bot_description' 
    archivo_xacro = 'robot.urdf.xacro'

    # 2. Obtener rutas de instalación
    pkg_world = get_package_share_directory('aws_robomaker_small_warehouse_world')
    pkg_robot = get_package_share_directory(nombre_paquete_robot)
    
    # 3. Procesar el archivo XACRO del robot
    ruta_xacro = os.path.join(pkg_robot, 'urdf', archivo_xacro)
    robot_description_raw = xacro.process_file(ruta_xacro).toxml()

    # 4. Nodo Robot State Publisher
    node_robot_state_publisher = Node(
        package='robot_state_publisher',
        executable='robot_state_publisher',
        output='screen',
        parameters=[{'robot_description': robot_description_raw, 'use_sim_time': True}]
    )

    # 5. Lanzar el mundo de AWS
    world_path = os.path.join(
    pkg_world,
    'worlds',
    'no_roof_small_warehouse.world'
    )

    launch_aws_warehouse = ExecuteProcess(
        cmd=[
            'gzserver',
             world_path,
             '-s', 'libgazebo_ros_init.so',
             '-s', 'libgazebo_ros_factory.so'
         ],
         output='screen'
    )

    # 6. Nodo para meter (spawnear) el carrito en Gazebo
    # Lo spawneamos en x=0, y=0, z=0.3 para evitar que choque con el suelo
    spawn_entity = Node(
        package='gazebo_ros',
        executable='spawn_entity.py',
        arguments=[
            '-topic', 'robot_description',
            '-entity', 'basic_dif_bot',
            '-x', '0.0',
            '-y', '0.0',
            '-z', '0.3',
            '-timeout', '120.0'
         ],
         output='screen'
    )

    return LaunchDescription([
        node_robot_state_publisher,
        launch_aws_warehouse,

        TimerAction(
            period=15.0,
            actions=[spawn_entity]
        )
    ])
