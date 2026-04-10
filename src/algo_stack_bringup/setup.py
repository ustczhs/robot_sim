from glob import glob
from setuptools import setup

package_name = 'algo_stack_bringup'

setup(
    name=package_name,
    version='0.1.0',
    packages=[package_name],
    data_files=[
        ('share/ament_index/resource_index/packages', ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        ('share/' + package_name + '/launch', glob('launch/*.launch.py')),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='Codex',
    maintainer_email='dev@example.com',
    description='Phase 1 placeholder algo stack for TurtleBot4 simulation.',
    license='Apache-2.0',
    entry_points={
        'console_scripts': [
            'wait_for_topics = algo_stack_bringup.wait_for_topics:main',
            'cmd_vel_smoke_test = algo_stack_bringup.cmd_vel_smoke_test:main',
            'interface_stub = algo_stack_bringup.interface_stub:main',
        ],
    },
)

