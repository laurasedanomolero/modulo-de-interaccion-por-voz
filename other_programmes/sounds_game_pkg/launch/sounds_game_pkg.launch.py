from launch import LaunchDescription
from launch_ros.actions import Node

def generate_launch_description():
    return LaunchDescription([
        Node(
            package='sounds_game_pkg',  # Paquete que contiene el nodo del micrófono
            executable='sounds_game_node',    # Nombre del ejecutable del nodo (sin .py)
            name='asounds_game_pkg',
            output='log'
        )
    ])
