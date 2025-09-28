from launch import LaunchDescription
from launch_ros.actions import Node

def generate_launch_description():
    return LaunchDescription([
        Node(
            package='listener_pkg',  
            executable='listener_node',  
            name='listener_node',
            output='log'
        )
    ])
