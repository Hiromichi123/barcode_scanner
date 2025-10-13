from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription, ExecuteProcess
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch_ros.actions import Node
from launch.substitutions import PathJoinSubstitution
from launch_ros.substitutions import FindPackageShare

def generate_launch_description():
    livox_ros_driver2 = IncludeLaunchDescription(
        PythonLaunchDescriptionSource([
            PathJoinSubstitution([
                FindPackageShare("livox_ros_driver2"),
                "launch_ROS2",
                "msg_MID360_launch.py"
            ])
        ])
    )

    # 发布 base_link 到 livox_frame 的静态TF
    tf_pub = Node(
        package="tf2_ros",
        executable="static_transform_publisher",
        name="base_to_livox_tf",
        arguments=["0", "0", "0", "0", "0", "0", "1", "base_link", "livox_frame"]
    )

    point_lio = IncludeLaunchDescription(
        PythonLaunchDescriptionSource([
            PathJoinSubstitution([
                FindPackageShare("point_lio"),
                "launch",
                "point_lio.launch.py"
            ])
        ]),
        launch_arguments={"rviz": "False"}.items(),
    )

    d435 = Node(
        package='realsense2_camera',
        executable='realsense2_camera_node',
        name='camera',
        parameters=[{
            'enable_color': True,
            'enable_depth': True,
            'rgb_camera.color_profile': '848x480x30',
            'depth_module.depth_profile': '848x480x30',
            'enable_infra1': True,
            'enable_infra2': True,
            'enable_sync': True, # 同步深度和彩色图像
            #'aligen_depth.enable': True, # 深度图对齐彩色图
            'rgb_camera.power_line_frequency': 2,
        }],
        output='screen'
    )

    lidar_data_node = Node(
        package='ros2_tools',
        executable='lidar_data_node',
        name='lidar_data_node',
        output='screen'
    )

    return LaunchDescription([
        livox_ros_driver2,
        tf_pub,
        point_lio,
        d435,
        lidar_data_node
    ])
