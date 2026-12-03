import os
from launch import LaunchDescription
from launch_ros.actions import Node
from launch.actions import IncludeLaunchDescription
from ament_index_python.packages import get_package_share_directory
from launch.launch_description_sources import PythonLaunchDescriptionSource
import yaml

def generate_launch_description():
    ros_ws = os.environ.get('ROS_WS', os.path.expanduser('~/ros2_ws'))
    config_file = os.path.join(ros_ws, 'vehicle.yaml')
    # Leer YAML
    with open(config_file, 'r') as f:
        config = yaml.safe_load(f)

    id_vehicle = config.get("id_vehicle", "default_ns")

    return LaunchDescription([
        # Nodo para el bus can0
        Node(
            package='CanBridge',
            executable='can_create',
            name='can_node_can0',       # Nombre único para el nodo en la red ROS2
            output='screen',
            namespace=id_vehicle,
            parameters=[
                {'can_interface': 'can0'}
            ]
        ),
        
        # Nodo para el bus can1 (descomenta si lo necesitas)
        # Node(
        #     package='CanBridge',
        #     executable='can_create',
        #     name='can_node_can1',
        #     output='screen',
        #     namespace=id_vehicle,
        #     parameters=[
        #         {'can_interface': 'can1'}
        #     ]
        # ),
    ])