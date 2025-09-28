from launch import LaunchDescription
from launch_ros.actions import Node

def generate_launch_description():
    return LaunchDescription([
        Node(
            package='voice_player_pkg',  
            executable='voice_player_node',    
            name='voice_player_pkg',
            output='log'
        )
    ])
