from setuptools import find_packages, setup

package_name = 'scan_speed_limiter'

setup(
    name=package_name,
    version='1.0.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='yuga',
    maintainer_email='s25c1076wj@chibatech.ac.jp',
    description='Limit robot forward speed based on LiDAR obstacle distance.',
    license='BSD-3-Clause',
    extras_require={
        'test': [
            'pytest',
        ],
    },
    entry_points={
        'console_scripts': [
            'scan_speed_limiter_node = scan_speed_limiter.scan_speed_limiter_node:main'
        ],
    },
)
