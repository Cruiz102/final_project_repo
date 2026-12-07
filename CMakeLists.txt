cmake_minimum_required(VERSION 3.8)
project(mentorpi_nav2)

find_package(ament_cmake REQUIRED)

add_library(fastcdr_compat SHARED src/fastcdr_compat.cpp)
target_compile_features(fastcdr_compat PRIVATE cxx_std_17)
find_library(FASTCDR_LIBRARY fastcdr
  PATHS /opt/ros/jazzy/lib
  REQUIRED
)
target_link_libraries(fastcdr_compat ${FASTCDR_LIBRARY})
set_target_properties(fastcdr_compat PROPERTIES
  OUTPUT_NAME mentorpi_fastcdr_compat
  CXX_VISIBILITY_PRESET default
  VISIBILITY_INLINES_HIDDEN OFF
)

install(TARGETS fastcdr_compat
  LIBRARY DESTINATION lib
)

install(DIRECTORY config launch maps worlds
  DESTINATION share/${PROJECT_NAME}
)

ament_package()