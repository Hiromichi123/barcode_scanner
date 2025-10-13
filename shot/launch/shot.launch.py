from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription, ExecuteProcess
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch_ros.actions import Node
from launch.substitutions import PathJoinSubstitution
from launch_ros.substitutions import FindPackageShare

def generate_launch_description():
    d435 = Node(
        package='realsense2_camera',
        executable='realsense2_camera_node',
        name='camera',
        parameters=[{
            'enable_color': True,
            'enable_depth': False,
            'rgb_camera.color_profile': '848x480x30',
            'enable_sync': True, # 同步深度和彩色图像
            'rgb_camera.power_line_frequency': 2,
        }],
        output='screen'
    )

    shot_node = Node(
        package='shot',
        executable='shot',
        name='shot_node',
        output='screen'
    )

    return LaunchDescription([
        d435,
        shot_node
    ])
