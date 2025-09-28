from launch import LaunchDescription
from launch_ros.actions import Node

def generate_launch_description():
    return LaunchDescription([
        Node(
            package='guessing_game_pkg',  # Paquete que contiene el nodo del micrófono
            executable='guessing_game_node',    # Nombre del ejecutable del nodo (sin .py)
            name='guessing_game_node_pkg',
            output='log'
        )
    ])
