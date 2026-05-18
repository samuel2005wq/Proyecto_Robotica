from setuptools import find_packages, setup
import os
from glob import glob

package_name = 'autonomous_missions'

setup(
    name=package_name,
    version='0.0.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        (os.path.join('share', package_name, 'config'), glob('config/*.yaml')),
    ],
    install_requires=['setuptools', 'PyYAML'],
    zip_safe=True,
    maintainer='samu',
    maintainer_email='samu@example.com',
    description='Nodo para ejecutar misiones autónomas con Nav2 Simple Commander',
    license='Apache-2.0',
    tests_require=['pytest'],
    entry_points={
        'console_scripts': [
            'mission_node = autonomous_missions.mission_node:main',
        ],
    },
)
