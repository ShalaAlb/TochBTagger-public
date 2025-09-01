cmake_minimum_required(VERSION 3.10)

# Set the project name and version
project(MyApp C)

# Set C standard
set(CMAKE_C_STANDARD 11)

# Source files
set(SOURCE_FILES
        Tagger/annotate_data.c
        cJSON/cJSON.c)

# Find GTK 3 package using pkg-config
find_package(PkgConfig REQUIRED)
pkg_check_modules(GTK REQUIRED gtk+-3.0)
pkg_check_modules(GLIB2 REQUIRED glib-2.0)

# Add executable target
add_executable(MyApp ${SOURCE_FILES})

# Link GTK libraries and set include paths for this target
target_include_directories(MyApp PRIVATE ${GTK_INCLUDE_DIRS} ${GLIB2_INCLUDE_DIRS})
target_link_directories(MyApp PRIVATE ${GTK_LIBRARY_DIRS} ${GLIB2_LIBRARY_DIRS})
target_compile_options(MyApp PRIVATE ${GTK_CFLAGS_OTHER} ${GLIB2_CFLAGS_OTHER})

# Link pthread correctly as a library
target_link_libraries(MyApp PRIVATE ${GTK_LIBRARIES} ${GLIB2_LIBRARIES} pthread)