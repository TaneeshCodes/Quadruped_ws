from setuptools import setup

package_name = 'dingo_servo_interfacing'

setup(
    name=package_name,
    version='0.1.0',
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
    maintainer_email='maintainer@example.com',
    description='Dingo quadruped servo interfacing',
    license='TODO',
)
