from glob import glob
from setuptools import setup

package_name = 'adapter_gateway'

setup(
    name=package_name,
    version='0.1.0',
    packages=[package_name],
    data_files=[
        ('share/ament_index/resource_index/packages', ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        ('share/' + package_name + '/launch', glob('launch/*.launch.py')),
        ('share/' + package_name + '/config', glob('config/*.yaml')),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='Codex',
    maintainer_email='dev@example.com',
    description='Phase 1 adapter gateway for TurtleBot4 simulation.',
    license='Apache-2.0',
    entry_points={
        'console_scripts': [
            'topic_adapter = adapter_gateway.topic_adapter:main',
            'wait_for_topics = adapter_gateway.wait_for_topics:main',
        ],
    },
)
