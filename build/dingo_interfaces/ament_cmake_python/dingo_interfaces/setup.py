from setuptools import find_packages
from setuptools import setup

setup(
    name='dingo_interfaces',
    version='0.1.0',
    packages=find_packages(
        include=('dingo_interfaces', 'dingo_interfaces.*')),
)
