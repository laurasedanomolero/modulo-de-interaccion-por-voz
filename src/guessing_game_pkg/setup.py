from setuptools import find_packages, setup
import os
from glob import glob

package_name = 'guessing_game_pkg'

setup(
    name=package_name,
    version='0.0.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        (os.path.join('share', package_name, 'launch'), glob('launch/*.py')),
    ],
    install_requires=[
    	'setuptools',
    	'pyusb'
    ],
    zip_safe=True,
    maintainer='lsedano',
    maintainer_email='l.sedano@alumnos.upm.es',
    description='Nodo de juego de adivinanzas',
    license='Apache License 2.0',
    tests_require=['pytest'],
    entry_points={
        'console_scripts': [
        	'guessing_game_node = guessing_game_pkg.guessing_game_node:main',
        ],
    },
)
