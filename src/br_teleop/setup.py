from setuptools import setup

package_name = 'br_teleop'

setup(
    name=package_name,
    version='0.1.0',
    packages=[package_name],
    data_files=[
        ('share/ament_index/resource_index/packages',
         ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='Jo Yee',
    maintainer_email='joyee@example.com',
    description='Keyboard teleoperation for the Builder Robot.',
    license='Apache-2.0',
    entry_points={
        'console_scripts': [
            'keyboard_teleop = br_teleop.keyboard_teleop:main',
            'twist_adapter = br_teleop.twist_adapter:main',
        ],
    },
)
