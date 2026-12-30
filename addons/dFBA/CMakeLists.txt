add_library(dFBA OBJECT)

file(GLOB SOURCES "src/*.cpp")
target_sources(
  dFBA PRIVATE ${SOURCES} ${PROJECT_SOURCE_DIR}/core/PhysiCell_cell.cpp
               ${PROJECT_SOURCE_DIR}/modules/PhysiCell_MultiCellDS.cpp)

if(CMAKE_SYSTEM_NAME STREQUAL "Linux")
  set(DFBA_ARCHIVE_KIND linux64)
elseif(CMAKE_SYSTEM_NAME STREQUAL "Darwin")
  set(DFBA_ARCHIVE_KIND osx64)
elseif(CMAKE_SYSTEM_NAME STREQUAL "Windows")
  set(DFBA_ARCHIVE_KIND win64)
else()
  message(FATAL_ERROR "Unsupported OS: ${CMAKE_SYSTEM_NAME}")
endif()

find_package(ZLIB REQUIRED)
find_package(BZip2 REQUIRED)
find_package(LAPACK REQUIRED)
find_package(LibXml2 REQUIRED)

find_package(PkgConfig REQUIRED)
pkg_check_modules(CLP REQUIRED IMPORTED_TARGET clp)
pkg_check_modules(LIBSBML REQUIRED IMPORTED_TARGET libsbml)

target_link_libraries(
  dFBA
  PUBLIC PkgConfig::CLP
         PkgConfig::LIBSBML
         BZip2::BZip2
         LAPACK::LAPACK
         ZLIB::ZLIB
         LibXml2::LibXml2)
target_compile_definitions(dFBA PUBLIC ADDON_PHYSIDFBA)

find_package(OpenMP REQUIRED)
target_link_libraries(dFBA PUBLIC OpenMP::OpenMP_CXX)
