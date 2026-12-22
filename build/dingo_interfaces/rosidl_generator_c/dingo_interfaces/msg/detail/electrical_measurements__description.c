// generated from rosidl_generator_c/resource/idl__description.c.em
// with input from dingo_interfaces:msg/ElectricalMeasurements.idl
// generated code does not contain a copyright notice

#include "dingo_interfaces/msg/detail/electrical_measurements__functions.h"

ROSIDL_GENERATOR_C_PUBLIC_dingo_interfaces
const rosidl_type_hash_t *
dingo_interfaces__msg__ElectricalMeasurements__get_type_hash(
  const rosidl_message_type_support_t * type_support)
{
  (void)type_support;
  static rosidl_type_hash_t hash = {1, {
      0x9c, 0xe6, 0xda, 0xed, 0xc0, 0x51, 0x04, 0x36,
      0x3a, 0x03, 0xd2, 0xe4, 0x84, 0xd5, 0x44, 0xf1,
      0xf8, 0xcb, 0xad, 0xd1, 0xf5, 0x29, 0xbd, 0x8b,
      0x2a, 0x56, 0x7f, 0xdb, 0x3c, 0x1f, 0xb4, 0xe7,
    }};
  return &hash;
}

#include <assert.h>
#include <string.h>

// Include directives for referenced types

// Hashes for external referenced types
#ifndef NDEBUG
#endif

static char dingo_interfaces__msg__ElectricalMeasurements__TYPE_NAME[] = "dingo_interfaces/msg/ElectricalMeasurements";

// Define type names, field names, and default values
static char dingo_interfaces__msg__ElectricalMeasurements__FIELD_NAME__battery_voltage_level[] = "battery_voltage_level";
static char dingo_interfaces__msg__ElectricalMeasurements__FIELD_NAME__servo_buck_voltage_level[] = "servo_buck_voltage_level";

static rosidl_runtime_c__type_description__Field dingo_interfaces__msg__ElectricalMeasurements__FIELDS[] = {
  {
    {dingo_interfaces__msg__ElectricalMeasurements__FIELD_NAME__battery_voltage_level, 21, 21},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_FLOAT,
      0,
      0,
      {NULL, 0, 0},
    },
    {NULL, 0, 0},
  },
  {
    {dingo_interfaces__msg__ElectricalMeasurements__FIELD_NAME__servo_buck_voltage_level, 24, 24},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_FLOAT,
      0,
      0,
      {NULL, 0, 0},
    },
    {NULL, 0, 0},
  },
};

const rosidl_runtime_c__type_description__TypeDescription *
dingo_interfaces__msg__ElectricalMeasurements__get_type_description(
  const rosidl_message_type_support_t * type_support)
{
  (void)type_support;
  static bool constructed = false;
  static const rosidl_runtime_c__type_description__TypeDescription description = {
    {
      {dingo_interfaces__msg__ElectricalMeasurements__TYPE_NAME, 43, 43},
      {dingo_interfaces__msg__ElectricalMeasurements__FIELDS, 2, 2},
    },
    {NULL, 0, 0},
  };
  if (!constructed) {
    constructed = true;
  }
  return &description;
}

static char toplevel_type_raw_source[] =
  "float32 battery_voltage_level\n"
  "float32 servo_buck_voltage_level";

static char msg_encoding[] = "msg";

// Define all individual source functions

const rosidl_runtime_c__type_description__TypeSource *
dingo_interfaces__msg__ElectricalMeasurements__get_individual_type_description_source(
  const rosidl_message_type_support_t * type_support)
{
  (void)type_support;
  static const rosidl_runtime_c__type_description__TypeSource source = {
    {dingo_interfaces__msg__ElectricalMeasurements__TYPE_NAME, 43, 43},
    {msg_encoding, 3, 3},
    {toplevel_type_raw_source, 63, 63},
  };
  return &source;
}

const rosidl_runtime_c__type_description__TypeSource__Sequence *
dingo_interfaces__msg__ElectricalMeasurements__get_type_description_sources(
  const rosidl_message_type_support_t * type_support)
{
  (void)type_support;
  static rosidl_runtime_c__type_description__TypeSource sources[1];
  static const rosidl_runtime_c__type_description__TypeSource__Sequence source_sequence = {sources, 1, 1};
  static bool constructed = false;
  if (!constructed) {
    sources[0] = *dingo_interfaces__msg__ElectricalMeasurements__get_individual_type_description_source(NULL),
    constructed = true;
  }
  return &source_sequence;
}
