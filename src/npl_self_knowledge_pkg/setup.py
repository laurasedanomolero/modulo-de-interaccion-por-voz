from setuptools import find_packages, setup
import os
from glob import glob

package_name = 'npl_self_knowledge_pkg'

setup(
    name=package_name,
    version='0.0.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        (os.path.join('share', package_name, 'config'), [os.path.join('config', 'data.json')]),  
        (os.path.join('share', package_name, 'launch'), glob('launch/*.py')),
    ],
    install_requires=[
    	'setuptools'
    	'rapidfuzz'
    ],
    zip_safe=True,
    maintainer='lsedano',
    maintainer_email='l.sedano@alumnos.upm.es',
    description='Paquete para preguntas y respuestas basado en coincidencias de texto',
    license='Apache License 2.0',
    tests_require=['pytest'],
    entry_points={
        'console_scripts': [
        	'npl_self_knowledge_node = npl_self_knowledge_pkg.npl_self_knowledge_node:main',
        ],
    },
)
