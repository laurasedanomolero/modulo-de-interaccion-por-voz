from launch import LaunchDescription
from launch_ros.actions import Node

def generate_launch_description():
    return LaunchDescription([
        Node(
            package='chatbot_pkg',  # Paquete que contiene el nodo del micrófono
            executable='chatbot_node',    # Nombre del ejecutable del nodo (sin .py)
            name='chatbot_pkg',
            output='log'
        )
    ])
