from launch import LaunchDescription
from launch_ros.actions import Node

def generate_launch_description():
    return LaunchDescription([
        Node(
            package='angle_detector_pkg',  # Paquete que contiene el nodo del micrófono
            executable='angle_detector_node',    # Nombre del ejecutable del nodo (sin .py)
            name='angle_detector_node_pkg',
            output='log'
        )
    ])
