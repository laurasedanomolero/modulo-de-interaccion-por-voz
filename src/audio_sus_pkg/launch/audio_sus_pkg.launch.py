from launch import LaunchDescription
from launch_ros.actions import Node

def generate_launch_description():
    return LaunchDescription([
        Node(
            package='audio_sus_pkg',  
            executable='audio_sus_node',    
            name='audio_sus_pkg',
            output='log'
        )
    ])
