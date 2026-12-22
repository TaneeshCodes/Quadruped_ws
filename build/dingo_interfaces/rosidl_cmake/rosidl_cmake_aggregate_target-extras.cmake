# generated from rosidl_cmake/cmake/rosidl_cmake_aggregate_target-extras.cmake.in

# Create a convenience aggregate target dingo_interfaces::dingo_interfaces
# that links all generated interface targets, so downstream packages can use
# a single modern CMake target name instead of ${dingo_interfaces_TARGETS}.
if(dingo_interfaces_TARGETS AND NOT TARGET dingo_interfaces::dingo_interfaces)
  add_library(dingo_interfaces::dingo_interfaces INTERFACE IMPORTED)
  set_target_properties(dingo_interfaces::dingo_interfaces PROPERTIES
    INTERFACE_LINK_LIBRARIES "${dingo_interfaces_TARGETS}")
endif()
