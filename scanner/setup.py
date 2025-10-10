import os
from glob import glob
from setuptools import setup

package_name = 'scanner'

setup(
    name=package_name,
    version='1.0.0',
    packages=[package_name, package_name + '.scripts'],
    data_files=[
        # 必要的 ament index 文件
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        # 安装 package.xml
        ('share/' + package_name, ['package.xml']),
        # 安装 launch 文件目录
        (os.path.join('share', package_name), glob('launch/*.launch.py')),
        # 安装 .pt 模型文件
        (os.path.join('share', package_name), glob('scripts/*.pt')),
    ],
    install_requires=[
        'setuptools',
        'launch',
        'launch_ros',
        'rclpy',
    ],
    zip_safe=True,
    maintainer='Hiromichi123',
    maintainer_email='2271612727@qq.com',
    description='barcode_scanner',
    license='Apache License 2.0',
    entry_points={
        'console_scripts': [
            'scanner = scanner.scripts.main:main',
        ],
    },
)
