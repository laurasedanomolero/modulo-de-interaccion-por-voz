from launch import LaunchDescription
from launch_ros.actions import Node

def generate_launch_description():
    return LaunchDescription([
        Node(
            package='voice_cordinator_pkg',         # Paquete que contiene el nodo listener
            executable='voice_cordinator_node',          # Nombre del ejecutable del nodo (sin .py)
            name='voice_cordinator_pkg',
            output='screen'
        )
    ])
