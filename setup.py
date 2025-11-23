from setuptools import find_packages, setup
import os
from glob import glob

package_name = 'tk_apriltag_following'

setup(
    name=package_name,
    version='0.0.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        (os.path.join('share', package_name, 'launch'), glob('launch/*.py')),
        (os.path.join('share', package_name, 'config'), glob('config/*.yaml')),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='dedsecer',
    maintainer_email='ded5ec@icloud.com',
    description='AprilTag following node that tracks transforms between camera_link and detected tags',
    license='MIT',
    extras_require={
        'test': [
            'pytest',
        ],
    },
    entry_points={
        'console_scripts': [
            'tk_apriltag_following = tk_apriltag_following.tk_apriltag_following:main',
        ],
    },
)
