from launch import LaunchDescription
from launch_ros.actions import Node

def generate_launch_description():
    return LaunchDescription([
        Node(
            package='audio_pub_pkg',  
            executable='audio_pub_node',    
            name='audio_pub_pkg',
            output='log'
        )
    ])
