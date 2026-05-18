#!/usr/bin/env python3

import math
import yaml
from pathlib import Path

import rclpy
from rclpy.node import Node
from std_srvs.srv import Trigger
from geometry_msgs.msg import PoseStamped
from nav2_simple_commander.robot_navigator import BasicNavigator, TaskResult


def yaw_to_quaternion(yaw: float):
    """
    Convierte yaw en quaternion para movimiento 2D.
    """
    qz = math.sin(yaw / 2.0)
    qw = math.cos(yaw / 2.0)
    return qz, qw


class MissionNode(Node):
    def __init__(self):
        super().__init__("mission_node")

        self.declare_parameter("waypoints_file", "")
        self.declare_parameter("frame_id", "map")

        self.waypoints_file = self.get_parameter("waypoints_file").value
        self.frame_id = self.get_parameter("frame_id").value

        self.navigator = BasicNavigator()

        self.mission_running = False

        self.start_service = self.create_service(
            Trigger,
            "start_mission",
            self.start_mission_callback
        )

        self.get_logger().info("Nodo de misión listo.")
        self.get_logger().info("Servicio disponible: /start_mission")

    def load_waypoints(self):
        if not self.waypoints_file:
            raise RuntimeError("No se proporcionó el parámetro waypoints_file.")

        path = Path(self.waypoints_file)

        if not path.exists():
            raise FileNotFoundError(f"No existe el archivo: {path}")

        with open(path, "r", encoding="utf-8") as file:
            data = yaml.safe_load(file)

        if not data or "waypoints" not in data:
            raise ValueError("El YAML debe tener una clave principal llamada 'waypoints'.")

        waypoints = data["waypoints"]

        if not isinstance(waypoints, list) or len(waypoints) == 0:
            raise ValueError("La lista de waypoints está vacía.")

        return waypoints

    def waypoint_to_pose(self, waypoint):
        pose = PoseStamped()
        pose.header.frame_id = self.frame_id
        pose.header.stamp = self.navigator.get_clock().now().to_msg()

        pose.pose.position.x = float(waypoint["x"])
        pose.pose.position.y = float(waypoint["y"])
        pose.pose.position.z = 0.0

        yaw = float(waypoint.get("yaw", 0.0))
        qz, qw = yaw_to_quaternion(yaw)

        pose.pose.orientation.x = 0.0
        pose.pose.orientation.y = 0.0
        pose.pose.orientation.z = qz
        pose.pose.orientation.w = qw

        return pose

    def start_mission_callback(self, request, response):
        if self.mission_running:
            response.success = False
            response.message = "La misión ya está en ejecución."
            return response

        self.mission_running = True

        try:
            waypoints = self.load_waypoints()
            self.get_logger().info(f"Waypoints cargados: {len(waypoints)}")

            self.get_logger().info("Esperando a que Nav2 esté activo...")
            self.navigator.waitUntilNav2Active()
            self.get_logger().info("Nav2 activo. Iniciando misión.")

            for index, waypoint in enumerate(waypoints):
                name = waypoint.get("name", f"waypoint_{index + 1}")
                pose = self.waypoint_to_pose(waypoint)

                self.get_logger().info(
                    f"Yendo a {name}: x={waypoint['x']}, y={waypoint['y']}, yaw={waypoint.get('yaw', 0.0)}"
                )

                self.navigator.goToPose(pose)

                while not self.navigator.isTaskComplete():
                    feedback = self.navigator.getFeedback()
                    if feedback:
                        distance = feedback.distance_remaining
                        self.get_logger().info(
                            f"Distancia restante hacia {name}: {distance:.2f} m",
                            throttle_duration_sec=2.0
                        )

                result = self.navigator.getResult()

                if result == TaskResult.SUCCEEDED:
                    self.get_logger().info(f"Waypoint alcanzado: {name}")
                elif result == TaskResult.CANCELED:
                    self.get_logger().warn(f"Misión cancelada en: {name}")
                    response.success = False
                    response.message = f"Misión cancelada en {name}."
                    self.mission_running = False
                    return response
                elif result == TaskResult.FAILED:
                    self.get_logger().error(f"Falló la navegación hacia: {name}")
                    response.success = False
                    response.message = f"Falló la navegación hacia {name}."
                    self.mission_running = False
                    return response
                else:
                    self.get_logger().warn(f"Resultado desconocido en: {name}")

            response.success = True
            response.message = "Misión completada correctamente."
            self.get_logger().info("Misión completada correctamente.")

        except Exception as error:
            self.get_logger().error(f"Error ejecutando la misión: {error}")
            response.success = False
            response.message = str(error)

        self.mission_running = False
        return response


def main(args=None):
    rclpy.init(args=args)

    node = MissionNode()

    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == "__main__":
    main()
