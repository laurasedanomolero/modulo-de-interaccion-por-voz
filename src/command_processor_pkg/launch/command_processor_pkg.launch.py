from launch import LaunchDescription
from launch_ros.actions import Node

def generate_launch_description():
    return LaunchDescription([
        Node(
            package='command_processor_pkg',  
            executable='command_processor_node',    
            name='command_processor_node_pkg',
            output='log'
        )
    ])
