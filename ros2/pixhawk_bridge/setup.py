from setuptools import find_packages, setup

package_name = 'pixhawk_bridge'

setup(
    name=package_name,
    version='0.0.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='viraajupadhyahv',
    maintainer_email='viraajupadhyahv@todo.todo',
    description='ROS2 bridge for Pixhawk via pymavlink',
    license='TODO: License declaration',
    extras_require={
        'test': [
            'pytest',
        ],
    },
    entry_points={
        'console_scripts': [
            'mavlink_node = pixhawk_bridge.mavlink_node:main',
        ],
    },
)
