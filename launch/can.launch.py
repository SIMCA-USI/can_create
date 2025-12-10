import os
from launch import LaunchDescription
from launch_ros.actions import Node
from launch.actions import IncludeLaunchDescription
from ament_index_python.packages import get_package_share_directory
from launch.launch_description_sources import PythonLaunchDescriptionSource
import yaml


def generate_launch_description():
    config_file = "/home/lavraro/Documents/ws/vehicle.yaml"
    # Leer YAML
    with open(config_file, 'r') as f:
        config = yaml.safe_load(f)

    id_vehicle = config.get("id_vehicle", "default_ns")

    return LaunchDescription([
        Node(
            package='can_create',
            executable='can_translate',
            name='can_translate_coche',
            remappings=[
                ("input",  "can_coche"),
            ],
            parameters=[
                {"can_bus": "can0"}
                ],
            output='screen',
            namespace=id_vehicle,
            emulate_tty=True
        ),
        Node(
            package='can_create',
            executable='can_translate',
            name='can_translate_control',
            remappings=[
                ("input",  "can_control"),
            ],
            parameters=[
                {"can_bus": "can1"}
                ],
            output='screen',
            namespace=id_vehicle,
            emulate_tty=True
        ),
        Node(
            package='can_create',
            executable='can_create',
            name='can_create',
            namespace=id_vehicle,
            output='screen',
            emulate_tty=True
        ),

    ])
