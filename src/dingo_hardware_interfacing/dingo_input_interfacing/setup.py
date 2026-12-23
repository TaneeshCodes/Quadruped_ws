from setuptools import setup

package_name = 'dingo_input_interfacing'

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
        ('share/' + package_name, ['package.xml']),
    ],
    install_requires=['setuptools', 'numpy'],
    zip_safe=True,
    maintainer='Dingo ROS2 Migration',
    description='Joystick input interface for the Dingo quadruped robot',
    license='TODO',
    entry_points={
        'console_scripts': [
            'keyboard_input = dingo_input_interfacing.Keyboard:main',
        ],
    },
)
