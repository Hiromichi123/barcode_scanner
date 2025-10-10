// generated from rosidl_generator_c/resource/idl__functions.c.em
// with input from ros2_tools:msg/LidarPose.idl
// generated code does not contain a copyright notice
#include "ros2_tools/msg/detail/lidar_pose__functions.h"

#include <assert.h>
#include <stdbool.h>
#include <stdlib.h>
#include <string.h>

#include "rcutils/allocator.h"


// Include directives for member types
// Member `header`
#include "std_msgs/msg/detail/header__functions.h"

bool
ros2_tools__msg__LidarPose__init(ros2_tools__msg__LidarPose * msg)
{
  if (!msg) {
    return false;
  }
  // header
  if (!std_msgs__msg__Header__init(&msg->header)) {
    ros2_tools__msg__LidarPose__fini(msg);
    return false;
  }
  // x
  // y
  // z
  // roll
  // pitch
  // yaw
  return true;
}

void
ros2_tools__msg__LidarPose__fini(ros2_tools__msg__LidarPose * msg)
{
  if (!msg) {
    return;
  }
  // header
  std_msgs__msg__Header__fini(&msg->header);
  // x
  // y
  // z
  // roll
  // pitch
  // yaw
}

bool
ros2_tools__msg__LidarPose__are_equal(const ros2_tools__msg__LidarPose * lhs, const ros2_tools__msg__LidarPose * rhs)
{
  if (!lhs || !rhs) {
    return false;
  }
  // header
  if (!std_msgs__msg__Header__are_equal(
      &(lhs->header), &(rhs->header)))
  {
    return false;
  }
  // x
  if (lhs->x != rhs->x) {
    return false;
  }
  // y
  if (lhs->y != rhs->y) {
    return false;
  }
  // z
  if (lhs->z != rhs->z) {
    return false;
  }
  // roll
  if (lhs->roll != rhs->roll) {
    return false;
  }
  // pitch
  if (lhs->pitch != rhs->pitch) {
    return false;
  }
  // yaw
  if (lhs->yaw != rhs->yaw) {
    return false;
  }
  return true;
}

bool
ros2_tools__msg__LidarPose__copy(
  const ros2_tools__msg__LidarPose * input,
  ros2_tools__msg__LidarPose * output)
{
  if (!input || !output) {
    return false;
  }
  // header
  if (!std_msgs__msg__Header__copy(
      &(input->header), &(output->header)))
  {
    return false;
  }
  // x
  output->x = input->x;
  // y
  output->y = input->y;
  // z
  output->z = input->z;
  // roll
  output->roll = input->roll;
  // pitch
  output->pitch = input->pitch;
  // yaw
  output->yaw = input->yaw;
  return true;
}

ros2_tools__msg__LidarPose *
ros2_tools__msg__LidarPose__create()
{
  rcutils_allocator_t allocator = rcutils_get_default_allocator();
  ros2_tools__msg__LidarPose * msg = (ros2_tools__msg__LidarPose *)allocator.allocate(sizeof(ros2_tools__msg__LidarPose), allocator.state);
  if (!msg) {
    return NULL;
  }
  memset(msg, 0, sizeof(ros2_tools__msg__LidarPose));
  bool success = ros2_tools__msg__LidarPose__init(msg);
  if (!success) {
    allocator.deallocate(msg, allocator.state);
    return NULL;
  }
  return msg;
}

void
ros2_tools__msg__LidarPose__destroy(ros2_tools__msg__LidarPose * msg)
{
  rcutils_allocator_t allocator = rcutils_get_default_allocator();
  if (msg) {
    ros2_tools__msg__LidarPose__fini(msg);
  }
  allocator.deallocate(msg, allocator.state);
}


bool
ros2_tools__msg__LidarPose__Sequence__init(ros2_tools__msg__LidarPose__Sequence * array, size_t size)
{
  if (!array) {
    return false;
  }
  rcutils_allocator_t allocator = rcutils_get_default_allocator();
  ros2_tools__msg__LidarPose * data = NULL;

  if (size) {
    data = (ros2_tools__msg__LidarPose *)allocator.zero_allocate(size, sizeof(ros2_tools__msg__LidarPose), allocator.state);
    if (!data) {
      return false;
    }
    // initialize all array elements
    size_t i;
    for (i = 0; i < size; ++i) {
      bool success = ros2_tools__msg__LidarPose__init(&data[i]);
      if (!success) {
        break;
      }
    }
    if (i < size) {
      // if initialization failed finalize the already initialized array elements
      for (; i > 0; --i) {
        ros2_tools__msg__LidarPose__fini(&data[i - 1]);
      }
      allocator.deallocate(data, allocator.state);
      return false;
    }
  }
  array->data = data;
  array->size = size;
  array->capacity = size;
  return true;
}

void
ros2_tools__msg__LidarPose__Sequence__fini(ros2_tools__msg__LidarPose__Sequence * array)
{
  if (!array) {
    return;
  }
  rcutils_allocator_t allocator = rcutils_get_default_allocator();

  if (array->data) {
    // ensure that data and capacity values are consistent
    assert(array->capacity > 0);
    // finalize all array elements
    for (size_t i = 0; i < array->capacity; ++i) {
      ros2_tools__msg__LidarPose__fini(&array->data[i]);
    }
    allocator.deallocate(array->data, allocator.state);
    array->data = NULL;
    array->size = 0;
    array->capacity = 0;
  } else {
    // ensure that data, size, and capacity values are consistent
    assert(0 == array->size);
    assert(0 == array->capacity);
  }
}

ros2_tools__msg__LidarPose__Sequence *
ros2_tools__msg__LidarPose__Sequence__create(size_t size)
{
  rcutils_allocator_t allocator = rcutils_get_default_allocator();
  ros2_tools__msg__LidarPose__Sequence * array = (ros2_tools__msg__LidarPose__Sequence *)allocator.allocate(sizeof(ros2_tools__msg__LidarPose__Sequence), allocator.state);
  if (!array) {
    return NULL;
  }
  bool success = ros2_tools__msg__LidarPose__Sequence__init(array, size);
  if (!success) {
    allocator.deallocate(array, allocator.state);
    return NULL;
  }
  return array;
}

void
ros2_tools__msg__LidarPose__Sequence__destroy(ros2_tools__msg__LidarPose__Sequence * array)
{
  rcutils_allocator_t allocator = rcutils_get_default_allocator();
  if (array) {
    ros2_tools__msg__LidarPose__Sequence__fini(array);
  }
  allocator.deallocate(array, allocator.state);
}

bool
ros2_tools__msg__LidarPose__Sequence__are_equal(const ros2_tools__msg__LidarPose__Sequence * lhs, const ros2_tools__msg__LidarPose__Sequence * rhs)
{
  if (!lhs || !rhs) {
    return false;
  }
  if (lhs->size != rhs->size) {
    return false;
  }
  for (size_t i = 0; i < lhs->size; ++i) {
    if (!ros2_tools__msg__LidarPose__are_equal(&(lhs->data[i]), &(rhs->data[i]))) {
      return false;
    }
  }
  return true;
}

bool
ros2_tools__msg__LidarPose__Sequence__copy(
  const ros2_tools__msg__LidarPose__Sequence * input,
  ros2_tools__msg__LidarPose__Sequence * output)
{
  if (!input || !output) {
    return false;
  }
  if (output->capacity < input->size) {
    const size_t allocation_size =
      input->size * sizeof(ros2_tools__msg__LidarPose);
    rcutils_allocator_t allocator = rcutils_get_default_allocator();
    ros2_tools__msg__LidarPose * data =
      (ros2_tools__msg__LidarPose *)allocator.reallocate(
      output->data, allocation_size, allocator.state);
    if (!data) {
      return false;
    }
    // If reallocation succeeded, memory may or may not have been moved
    // to fulfill the allocation request, invalidating output->data.
    output->data = data;
    for (size_t i = output->capacity; i < input->size; ++i) {
      if (!ros2_tools__msg__LidarPose__init(&output->data[i])) {
        // If initialization of any new item fails, roll back
        // all previously initialized items. Existing items
        // in output are to be left unmodified.
        for (; i-- > output->capacity; ) {
          ros2_tools__msg__LidarPose__fini(&output->data[i]);
        }
        return false;
      }
    }
    output->capacity = input->size;
  }
  output->size = input->size;
  for (size_t i = 0; i < input->size; ++i) {
    if (!ros2_tools__msg__LidarPose__copy(
        &(input->data[i]), &(output->data[i])))
    {
      return false;
    }
  }
  return true;
}
