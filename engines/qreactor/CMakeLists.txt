cmake_minimum_required(VERSION 3.20)
project(qreactor LANGUAGES CXX)

set(CMAKE_CXX_STANDARD 20)
set(CMAKE_CXX_STANDARD_REQUIRED ON)

add_executable(qreactor src/main.cpp)
target_include_directories(qreactor PRIVATE include)

enable_testing()
add_test(NAME qreactor_smoke COMMAND qreactor)
