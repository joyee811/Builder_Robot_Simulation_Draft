import os

from ament_index_python.packages import get_package_share_directory

from launch import LaunchDescription
from launch.actions import (
    DeclareLaunchArgument,
    IncludeLaunchDescription,
    SetEnvironmentVariable,
    RegisterEventHandler,
)
from launch.event_handlers import OnProcessExit
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration, Command

from launch_ros.actions import Node

from launch_ros.parameter_descriptions import ParameterValue


def generate_launch_description():

    # --------------------------------------------------
    # PACKAGE PATHS
    # --------------------------------------------------

    pkg_share = get_package_share_directory('br_description')

    xacro_file = os.path.join(
        pkg_share,
        'urdf',
        'br_robot.urdf.xacro'
    )

    world_file = os.path.join(
        pkg_share,
        'worlds',
        'br_empty_world.sdf'
    )

    gazebo_launch = os.path.join(
        get_package_share_directory('ros_gz_sim'),
        'launch',
        'gz_sim.launch.py'
    )

    # --------------------------------------------------
    # GAZEBO RESOURCE PATH
    # --------------------------------------------------

    resource_path = os.pathsep.join(
        filter(None, [
            os.path.dirname(pkg_share),
            os.environ.get('GZ_SIM_RESOURCE_PATH', '')
        ])
    )

    set_gazebo_resource_path = SetEnvironmentVariable(
        name='GZ_SIM_RESOURCE_PATH',
        value=resource_path
    )

    # --------------------------------------------------
    # WORLD ARGUMENT
    # --------------------------------------------------

    world = LaunchConfiguration('world')

    declare_world = DeclareLaunchArgument(
        'world',
        default_value=world_file,
        description='Gazebo world file'
    )

    # --------------------------------------------------
    # ROBOT DESCRIPTION
    # --------------------------------------------------

    robot_description = ParameterValue(
        Command([
            'xacro ',
            xacro_file
        ]),
        value_type=str
    )

    # --------------------------------------------------
    # ROBOT STATE PUBLISHER
    # --------------------------------------------------

    robot_state_publisher = Node(
        package='robot_state_publisher',
        executable='robot_state_publisher',
        name='robot_state_publisher',
        output='screen',

        parameters=[
            {
                'robot_description': robot_description,
                'use_sim_time': True
            }
        ]
    )

    # --------------------------------------------------
    # GAZEBO HARMONIC
    # --------------------------------------------------

    gazebo = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(gazebo_launch),

        launch_arguments={
            'gz_args': [
                '-r -v 4 ',
                world
            ]
        }.items()
    )

    # --------------------------------------------------
    # SPAWN ROBOT INTO GAZEBO
    # --------------------------------------------------

    spawn_entity = Node(
        package='ros_gz_sim',
        executable='create',
        arguments=[
            '-name', 'br_robot',
            '-topic', 'robot_description',
            '-allow_renaming', 'true',
            '-z', '0.10'
        ],
        output='screen'
    )

    # --------------------------------------------------
    # JOINT STATE BROADCASTER SPAWNER
    # --------------------------------------------------

    joint_state_broadcaster_spawner = Node(
        package='controller_manager',
        executable='spawner',

        arguments=[
            'joint_state_broadcaster',

            '--controller-manager',
            '/controller_manager',

            '--controller-manager-timeout',
            '120'
        ],

        output='screen'
    )

    # --------------------------------------------------
    # MECANUM DRIVE CONTROLLER SPAWNER
    # --------------------------------------------------

    mecanum_drive_controller_spawner = Node(
        package='controller_manager',
        executable='spawner',

        arguments=[
            'mecanum_drive_controller',

            '--controller-manager',
            '/controller_manager',

            '--controller-manager-timeout',
            '120'
        ],

        output='screen'
    )

    # --------------------------------------------------
    # START JOINT STATE BROADCASTER AFTER ROBOT SPAWNS
    # --------------------------------------------------

    load_joint_state_broadcaster = RegisterEventHandler(
        OnProcessExit(
            target_action=spawn_entity,

            on_exit=[
                joint_state_broadcaster_spawner
            ]
        )
    )

    # --------------------------------------------------
    # START MECANUM CONTROLLER AFTER BROADCASTER
    # --------------------------------------------------

    load_mecanum_controller = RegisterEventHandler(
        OnProcessExit(
            target_action=joint_state_broadcaster_spawner,

            on_exit=[
                mecanum_drive_controller_spawner
            ]
        )
    )

    # --------------------------------------------------
    # LAUNCH DESCRIPTION
    # --------------------------------------------------

    return LaunchDescription([

        # Environment
        set_gazebo_resource_path,

        # World
        declare_world,

        # Start Gazebo
        gazebo,

        # Publish robot description and TF
        robot_state_publisher,

        # Register controller startup sequence
        load_joint_state_broadcaster,
        load_mecanum_controller,

        # Spawn robot
        spawn_entity,

    ])
