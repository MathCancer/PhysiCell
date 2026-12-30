add_library(libRoadrunner OBJECT)

file(GLOB SOURCES "src/*.cpp")
target_sources(
  libRoadrunner
  PRIVATE ${SOURCES} ${SOURCES} ${PROJECT_SOURCE_DIR}/core/PhysiCell_cell.cpp
          ${PROJECT_SOURCE_DIR}/modules/PhysiCell_MultiCellDS.cpp)

if(CMAKE_SYSTEM_NAME STREQUAL "Linux")
  set(LIBROADRUNNER_ARCHIVE_URL
      https://github.com/PhysiCell-Tools/intracellular_libs/raw/main/ode/roadrunner_manylinux.zip
  )
elseif(CMAKE_SYSTEM_NAME STREQUAL "Darwin" AND CMAKE_SYSTEM_PROCESSOR STREQUAL
                                               "x86_64")
  set(LIBROADRUNNER_ARCHIVE_URL
      https://github.com/PhysiCell-Tools/intracellular_libs/raw/main/ode/roadrunner_macos_x86_64.zip
  )
elseif(CMAKE_SYSTEM_NAME STREQUAL "Darwin" AND CMAKE_SYSTEM_PROCESSOR STREQUAL
                                               "arm64")
  set(LIBROADRUNNER_ARCHIVE_URL
      https://github.com/PhysiCell-Tools/intracellular_libs/raw/main/ode/roadrunner_macos_arm64.zip
  )
elseif(CMAKE_SYSTEM_NAME STREQUAL "Windows")
  set(LIBROADRUNNER_ARCHIVE_URL
      https://github.com/PhysiCell-Tools/intracellular_libs/raw/main/ode/roadrunner_win_x86_64.zip
  )
else()
  message(FATAL_ERROR "Unsupported OS: ${CMAKE_SYSTEM_NAME}")
endif()

include(FetchContent)
FetchContent_Declare(
  roadrunner
  DOWNLOAD_EXTRACT_TIMESTAMP TRUE
  URL ${LIBROADRUNNER_ARCHIVE_URL})
FetchContent_MakeAvailable(roadrunner)

target_include_directories(libRoadrunner
                           PUBLIC ${roadrunner_SOURCE_DIR}/include/rr)
target_link_directories(libRoadrunner PUBLIC ${roadrunner_SOURCE_DIR}/lib)
target_link_libraries(libRoadrunner PUBLIC roadrunner_c_api)
target_compile_definitions(libRoadrunner PUBLIC ADDON_ROADRUNNER)

find_package(OpenMP REQUIRED)
target_link_libraries(libRoadrunner PUBLIC OpenMP::OpenMP_CXX)
