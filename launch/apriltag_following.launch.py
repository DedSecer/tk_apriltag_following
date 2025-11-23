#!/usr/bin/env python3

from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription
from launch.launch_description_sources import AnyLaunchDescriptionSource
from launch_ros.actions import Node
from ament_index_python.packages import get_package_share_directory
import os


def generate_launch_description():
    # 获取包路径
    apriltag_ros_share = get_package_share_directory('apriltag_ros')
    tk_apriltag_following_share = get_package_share_directory('tk_apriltag_following')
    
    # 配置文件路径
    config_file = os.path.join(
        tk_apriltag_following_share,
        'config',
        'apriltag_following.yaml'
    )
    
    realsense_launch = IncludeLaunchDescription(
        AnyLaunchDescriptionSource(
            os.path.join(apriltag_ros_share, 'launch', 'realsense_36h11.launch.yml')
        )
    )
    
    tk_apriltag_following_node = Node(
        package='tk_apriltag_following',
        executable='tk_apriltag_following',
        name='tk_apriltag_following',
        output='screen',
        parameters=[config_file]
    )
    
    return LaunchDescription([
        realsense_launch,
        tk_apriltag_following_node,
    ])
