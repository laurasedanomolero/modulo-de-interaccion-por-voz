from setuptools import find_packages, setup
import os
from glob import glob

package_name = 'listener_pkg'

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
    	'SpeechRecognition',
    	'pyaudio'
    ],
    zip_safe=True,
    maintainer='lsedano',
    maintainer_email='l.sedano@alumnos.upm.es',
    description='Paquete para el reconocimeinto de voz',
    license='Apache License 2.0',
    tests_require=['pytest'],
    entry_points={
        'console_scripts': [
        	'listener_node=listener_pkg.listener_node:main',
        ],
    },
)
