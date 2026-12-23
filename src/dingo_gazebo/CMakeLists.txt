cmake_minimum_required(VERSION 3.8)
project(dingo_gazebo)

find_package(ament_cmake REQUIRED)

install(
  DIRECTORY
    config
    coppelia
    launch
  DESTINATION share/${PROJECT_NAME}
)

ament_package()
