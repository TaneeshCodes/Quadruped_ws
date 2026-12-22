// generated from rosidl_generator_c/resource/idl__description.c.em
// with input from dingo_interfaces:msg/JointSpace.idl
// generated code does not contain a copyright notice

#include "dingo_interfaces/msg/detail/joint_space__functions.h"

ROSIDL_GENERATOR_C_PUBLIC_dingo_interfaces
const rosidl_type_hash_t *
dingo_interfaces__msg__JointSpace__get_type_hash(
  const rosidl_message_type_support_t * type_support)
{
  (void)type_support;
  static rosidl_type_hash_t hash = {1, {
      0xa4, 0xaa, 0x53, 0xfe, 0x07, 0x8c, 0xe2, 0xf3,
      0xca, 0xca, 0x4c, 0x5e, 0xfc, 0x3e, 0x94, 0xdd,
      0x8a, 0x1b, 0x11, 0x53, 0x2e, 0x5e, 0xe4, 0xd4,
      0x24, 0x5a, 0xdc, 0x62, 0x42, 0x79, 0x33, 0xd8,
    }};
  return &hash;
}

#include <assert.h>
#include <string.h>

// Include directives for referenced types
#include "dingo_interfaces/msg/detail/angle__functions.h"
#include "std_msgs/msg/detail/header__functions.h"
#include "builtin_interfaces/msg/detail/time__functions.h"

// Hashes for external referenced types
#ifndef NDEBUG
static const rosidl_type_hash_t builtin_interfaces__msg__Time__EXPECTED_HASH = {1, {
    0xb1, 0x06, 0x23, 0x5e, 0x25, 0xa4, 0xc5, 0xed,
    0x35, 0x09, 0x8a, 0xa0, 0xa6, 0x1a, 0x3e, 0xe9,
    0xc9, 0xb1, 0x8d, 0x19, 0x7f, 0x39, 0x8b, 0x0e,
    0x42, 0x06, 0xce, 0xa9, 0xac, 0xf9, 0xc1, 0x97,
  }};
static const rosidl_type_hash_t dingo_interfaces__msg__Angle__EXPECTED_HASH = {1, {
    0x29, 0xae, 0x56, 0x98, 0x16, 0xf3, 0x29, 0x8a,
    0x88, 0x4f, 0x5e, 0xa5, 0x06, 0x32, 0xd5, 0xfb,
    0xe2, 0x72, 0xec, 0x09, 0xdc, 0x13, 0x80, 0xa3,
    0x1b, 0x56, 0xa7, 0x51, 0xa9, 0x87, 0xa2, 0x74,
  }};
static const rosidl_type_hash_t std_msgs__msg__Header__EXPECTED_HASH = {1, {
    0xf4, 0x9f, 0xb3, 0xae, 0x2c, 0xf0, 0x70, 0xf7,
    0x93, 0x64, 0x5f, 0xf7, 0x49, 0x68, 0x3a, 0xc6,
    0xb0, 0x62, 0x03, 0xe4, 0x1c, 0x89, 0x1e, 0x17,
    0x70, 0x1b, 0x1c, 0xb5, 0x97, 0xce, 0x6a, 0x01,
  }};
#endif

static char dingo_interfaces__msg__JointSpace__TYPE_NAME[] = "dingo_interfaces/msg/JointSpace";
static char builtin_interfaces__msg__Time__TYPE_NAME[] = "builtin_interfaces/msg/Time";
static char dingo_interfaces__msg__Angle__TYPE_NAME[] = "dingo_interfaces/msg/Angle";
static char std_msgs__msg__Header__TYPE_NAME[] = "std_msgs/msg/Header";

// Define type names, field names, and default values
static char dingo_interfaces__msg__JointSpace__FIELD_NAME__header[] = "header";
static char dingo_interfaces__msg__JointSpace__FIELD_NAME__fl_foot[] = "fl_foot";
static char dingo_interfaces__msg__JointSpace__FIELD_NAME__fr_foot[] = "fr_foot";
static char dingo_interfaces__msg__JointSpace__FIELD_NAME__rl_foot[] = "rl_foot";
static char dingo_interfaces__msg__JointSpace__FIELD_NAME__rr_foot[] = "rr_foot";

static rosidl_runtime_c__type_description__Field dingo_interfaces__msg__JointSpace__FIELDS[] = {
  {
    {dingo_interfaces__msg__JointSpace__FIELD_NAME__header, 6, 6},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_NESTED_TYPE,
      0,
      0,
      {std_msgs__msg__Header__TYPE_NAME, 19, 19},
    },
    {NULL, 0, 0},
  },
  {
    {dingo_interfaces__msg__JointSpace__FIELD_NAME__fl_foot, 7, 7},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_NESTED_TYPE,
      0,
      0,
      {dingo_interfaces__msg__Angle__TYPE_NAME, 26, 26},
    },
    {NULL, 0, 0},
  },
  {
    {dingo_interfaces__msg__JointSpace__FIELD_NAME__fr_foot, 7, 7},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_NESTED_TYPE,
      0,
      0,
      {dingo_interfaces__msg__Angle__TYPE_NAME, 26, 26},
    },
    {NULL, 0, 0},
  },
  {
    {dingo_interfaces__msg__JointSpace__FIELD_NAME__rl_foot, 7, 7},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_NESTED_TYPE,
      0,
      0,
      {dingo_interfaces__msg__Angle__TYPE_NAME, 26, 26},
    },
    {NULL, 0, 0},
  },
  {
    {dingo_interfaces__msg__JointSpace__FIELD_NAME__rr_foot, 7, 7},
    {
      rosidl_runtime_c__type_description__FieldType__FIELD_TYPE_NESTED_TYPE,
      0,
      0,
      {dingo_interfaces__msg__Angle__TYPE_NAME, 26, 26},
    },
    {NULL, 0, 0},
  },
};

static rosidl_runtime_c__type_description__IndividualTypeDescription dingo_interfaces__msg__JointSpace__REFERENCED_TYPE_DESCRIPTIONS[] = {
  {
    {builtin_interfaces__msg__Time__TYPE_NAME, 27, 27},
    {NULL, 0, 0},
  },
  {
    {dingo_interfaces__msg__Angle__TYPE_NAME, 26, 26},
    {NULL, 0, 0},
  },
  {
    {std_msgs__msg__Header__TYPE_NAME, 19, 19},
    {NULL, 0, 0},
  },
};

const rosidl_runtime_c__type_description__TypeDescription *
dingo_interfaces__msg__JointSpace__get_type_description(
  const rosidl_message_type_support_t * type_support)
{
  (void)type_support;
  static bool constructed = false;
  static const rosidl_runtime_c__type_description__TypeDescription description = {
    {
      {dingo_interfaces__msg__JointSpace__TYPE_NAME, 31, 31},
      {dingo_interfaces__msg__JointSpace__FIELDS, 5, 5},
    },
    {dingo_interfaces__msg__JointSpace__REFERENCED_TYPE_DESCRIPTIONS, 3, 3},
  };
  if (!constructed) {
    assert(0 == memcmp(&builtin_interfaces__msg__Time__EXPECTED_HASH, builtin_interfaces__msg__Time__get_type_hash(NULL), sizeof(rosidl_type_hash_t)));
    description.referenced_type_descriptions.data[0].fields = builtin_interfaces__msg__Time__get_type_description(NULL)->type_description.fields;
    assert(0 == memcmp(&dingo_interfaces__msg__Angle__EXPECTED_HASH, dingo_interfaces__msg__Angle__get_type_hash(NULL), sizeof(rosidl_type_hash_t)));
    description.referenced_type_descriptions.data[1].fields = dingo_interfaces__msg__Angle__get_type_description(NULL)->type_description.fields;
    assert(0 == memcmp(&std_msgs__msg__Header__EXPECTED_HASH, std_msgs__msg__Header__get_type_hash(NULL), sizeof(rosidl_type_hash_t)));
    description.referenced_type_descriptions.data[2].fields = std_msgs__msg__Header__get_type_description(NULL)->type_description.fields;
    constructed = true;
  }
  return &description;
}

static char toplevel_type_raw_source[] =
  "std_msgs/Header header\n"
  "\n"
  "dingo_interfaces/Angle fl_foot\n"
  "dingo_interfaces/Angle fr_foot\n"
  "dingo_interfaces/Angle rl_foot\n"
  "dingo_interfaces/Angle rr_foot";

static char msg_encoding[] = "msg";

// Define all individual source functions

const rosidl_runtime_c__type_description__TypeSource *
dingo_interfaces__msg__JointSpace__get_individual_type_description_source(
  const rosidl_message_type_support_t * type_support)
{
  (void)type_support;
  static const rosidl_runtime_c__type_description__TypeSource source = {
    {dingo_interfaces__msg__JointSpace__TYPE_NAME, 31, 31},
    {msg_encoding, 3, 3},
    {toplevel_type_raw_source, 148, 148},
  };
  return &source;
}

const rosidl_runtime_c__type_description__TypeSource__Sequence *
dingo_interfaces__msg__JointSpace__get_type_description_sources(
  const rosidl_message_type_support_t * type_support)
{
  (void)type_support;
  static rosidl_runtime_c__type_description__TypeSource sources[4];
  static const rosidl_runtime_c__type_description__TypeSource__Sequence source_sequence = {sources, 4, 4};
  static bool constructed = false;
  if (!constructed) {
    sources[0] = *dingo_interfaces__msg__JointSpace__get_individual_type_description_source(NULL),
    sources[1] = *builtin_interfaces__msg__Time__get_individual_type_description_source(NULL);
    sources[2] = *dingo_interfaces__msg__Angle__get_individual_type_description_source(NULL);
    sources[3] = *std_msgs__msg__Header__get_individual_type_description_source(NULL);
    constructed = true;
  }
  return &source_sequence;
}
