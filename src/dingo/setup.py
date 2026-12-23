from setuptools import setup
from glob import glob
import os

package_name = 'dingo'

setup(
    name=package_name,
    version='0.0.1',
    packages=[package_name],
    package_dir={'': 'src'},
    data_files=[
        (
            'share/ament_index/resource_index/packages',
            ['resource/' + package_name]
        ),
        (
            'share/' + package_name,
            ['package.xml']
        ),
        (
            os.path.join('share', package_name, 'launch'),
            glob(os.path.join('launch', '*.launch.py'))
        ),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='Dingo ROS2 Migration',
    maintainer_email='maintainer@example.com',
    description='ROS 2 driver and orchestration for the Dingo quadruped robot',
    license='TODO',
    entry_points={
        'console_scripts': [
            'dingo_driver = dingo.dingo_driver:main',
        ],
    },
)
