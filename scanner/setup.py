from setuptools import setup

package_name = 'scanner'

setup(
    name=package_name,
    version='1.0.0',
    packages=[package_name, package_name + '.scripts'],
    data_files=[
        ('share/ament_index/resource_index/packages', ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
    ],
    install_requires=[
        'setuptools',
        'torch',
        'torchvision',
        'ultralytics',
        'opencv-python',
        'pyyaml',
        'matplotlib',
        'tqdm',
        'numpy',
        'rclpy',
        'messages', # 消息包
        'cv_bridge', # ROS2图像转换
        'sensor_msgs', # 图像消息
        'nav_msgs', # 导航消息
        'ros2_tools_msgs'
    ],
    zip_safe=True,
    maintainer='Hiromichi123',
    maintainer_email='2271612727@qq.com',
    description='barcode scanner视觉包',
    license='Apache License 2.0',
    entry_points={
        'console_scripts': [
            'scanner = scanner.scripts.main:main',
            'vel = scanner.scripts.vel:main'
        ],
    },
)
