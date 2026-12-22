from setuptools import setup

package_name = 'dingo_control'

setup(
    name=package_name,
    version='0.0.1',
    packages=[package_name],
    package_dir={'': 'src'},
    data_files=[
        ('share/ament_index/resource_index/packages',
         ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
    ],
    install_requires=['setuptools', 'numpy', 'transforms3d'],
    zip_safe=True,
    maintainer='Dingo ROS2 Migration',
    description='Locomotion and kinematics control for Dingo quadruped',
    license='TODO',
)
