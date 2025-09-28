from launch import LaunchDescription
from launch_ros.actions import Node

def generate_launch_description():
    return LaunchDescription([
        Node(
            package='npl_self_knowledge_pkg',  
            executable='npl_self_knowledge_node',    
            name='npl_self_knowledge_node_pkg',
            output='log'
        )
    ])
