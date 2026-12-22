cmake_minimum_required(VERSION 3.8)
project(dingo_peripheral_interfacing)

find_package(ament_cmake REQUIRED)
find_package(Python3 REQUIRED COMPONENTS Interpreter)

set(PYTHON_SITE_PACKAGES
  lib/python${Python3_VERSION_MAJOR}.${Python3_VERSION_MINOR}/site-packages
)

install(DIRECTORY
  launch
  lib
  DESTINATION share/${PROJECT_NAME}
)

install(PROGRAMS
  scripts/battery_voltage_checking.py
  scripts/dingo_lcd_interfacing.py
  DESTINATION lib/${PROJECT_NAME}
)

install(FILES
  scripts/LCD_1inch47.py
  scripts/lcdconfig.py
  DESTINATION lib/${PROJECT_NAME}
)

install(DIRECTORY
  src/${PROJECT_NAME}/
  DESTINATION ${PYTHON_SITE_PACKAGES}/${PROJECT_NAME}
  FILES_MATCHING PATTERN "*.py"
)

ament_package()
