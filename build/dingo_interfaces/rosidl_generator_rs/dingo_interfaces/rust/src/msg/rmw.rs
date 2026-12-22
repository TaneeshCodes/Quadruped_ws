#[cfg(feature = "serde")]
use serde::{Deserialize, Serialize};


#[link(name = "dingo_interfaces__rosidl_typesupport_c")]
extern "C" {
    fn rosidl_typesupport_c__get_message_type_support_handle__dingo_interfaces__msg__Angle() -> *const std::ffi::c_void;
}

#[link(name = "dingo_interfaces__rosidl_generator_c")]
extern "C" {
    fn dingo_interfaces__msg__Angle__init(msg: *mut Angle) -> bool;
    fn dingo_interfaces__msg__Angle__Sequence__init(seq: *mut rosidl_runtime_rs::Sequence<Angle>, size: usize) -> bool;
    fn dingo_interfaces__msg__Angle__Sequence__fini(seq: *mut rosidl_runtime_rs::Sequence<Angle>);
    fn dingo_interfaces__msg__Angle__Sequence__copy(in_seq: &rosidl_runtime_rs::Sequence<Angle>, out_seq: *mut rosidl_runtime_rs::Sequence<Angle>) -> bool;
}

// Corresponds to dingo_interfaces__msg__Angle
#[cfg_attr(feature = "serde", derive(Deserialize, Serialize))]


// This struct is not documented.
#[allow(missing_docs)]

#[repr(C)]
#[derive(Clone, Debug, PartialEq, PartialOrd)]
pub struct Angle {

    // This member is not documented.
    #[allow(missing_docs)]
    pub theta1: f32,


    // This member is not documented.
    #[allow(missing_docs)]
    pub theta2: f32,


    // This member is not documented.
    #[allow(missing_docs)]
    pub theta3: f32,

}



impl Default for Angle {
  fn default() -> Self {
    unsafe {
      let mut msg = std::mem::zeroed();
      if !dingo_interfaces__msg__Angle__init(&mut msg as *mut _) {
        panic!("Call to dingo_interfaces__msg__Angle__init() failed");
      }
      msg
    }
  }
}

impl rosidl_runtime_rs::SequenceAlloc for Angle {
  fn sequence_init(seq: &mut rosidl_runtime_rs::Sequence<Self>, size: usize) -> bool {
    // SAFETY: This is safe since the pointer is guaranteed to be valid/initialized.
    unsafe { dingo_interfaces__msg__Angle__Sequence__init(seq as *mut _, size) }
  }
  fn sequence_fini(seq: &mut rosidl_runtime_rs::Sequence<Self>) {
    // SAFETY: This is safe since the pointer is guaranteed to be valid/initialized.
    unsafe { dingo_interfaces__msg__Angle__Sequence__fini(seq as *mut _) }
  }
  fn sequence_copy(in_seq: &rosidl_runtime_rs::Sequence<Self>, out_seq: &mut rosidl_runtime_rs::Sequence<Self>) -> bool {
    // SAFETY: This is safe since the pointer is guaranteed to be valid/initialized.
    unsafe { dingo_interfaces__msg__Angle__Sequence__copy(in_seq, out_seq as *mut _) }
  }
}

impl rosidl_runtime_rs::Message for Angle {
  type RmwMsg = Self;
  fn into_rmw_message(msg_cow: std::borrow::Cow<'_, Self>) -> std::borrow::Cow<'_, Self::RmwMsg> { msg_cow }
  fn from_rmw_message(msg: Self::RmwMsg) -> Self { msg }
}

impl rosidl_runtime_rs::RmwMessage for Angle where Self: Sized {
  const TYPE_NAME: &'static str = "dingo_interfaces/msg/Angle";
  fn get_type_support() -> *const std::ffi::c_void {
    // SAFETY: No preconditions for this function.
    unsafe { rosidl_typesupport_c__get_message_type_support_handle__dingo_interfaces__msg__Angle() }
  }
}


#[link(name = "dingo_interfaces__rosidl_typesupport_c")]
extern "C" {
    fn rosidl_typesupport_c__get_message_type_support_handle__dingo_interfaces__msg__JointSpace() -> *const std::ffi::c_void;
}

#[link(name = "dingo_interfaces__rosidl_generator_c")]
extern "C" {
    fn dingo_interfaces__msg__JointSpace__init(msg: *mut JointSpace) -> bool;
    fn dingo_interfaces__msg__JointSpace__Sequence__init(seq: *mut rosidl_runtime_rs::Sequence<JointSpace>, size: usize) -> bool;
    fn dingo_interfaces__msg__JointSpace__Sequence__fini(seq: *mut rosidl_runtime_rs::Sequence<JointSpace>);
    fn dingo_interfaces__msg__JointSpace__Sequence__copy(in_seq: &rosidl_runtime_rs::Sequence<JointSpace>, out_seq: *mut rosidl_runtime_rs::Sequence<JointSpace>) -> bool;
}

// Corresponds to dingo_interfaces__msg__JointSpace
#[cfg_attr(feature = "serde", derive(Deserialize, Serialize))]


// This struct is not documented.
#[allow(missing_docs)]

#[repr(C)]
#[derive(Clone, Debug, PartialEq, PartialOrd)]
pub struct JointSpace {

    // This member is not documented.
    #[allow(missing_docs)]
    pub header: std_msgs::msg::rmw::Header,


    // This member is not documented.
    #[allow(missing_docs)]
    pub fl_foot: super::super::msg::rmw::Angle,


    // This member is not documented.
    #[allow(missing_docs)]
    pub fr_foot: super::super::msg::rmw::Angle,


    // This member is not documented.
    #[allow(missing_docs)]
    pub rl_foot: super::super::msg::rmw::Angle,


    // This member is not documented.
    #[allow(missing_docs)]
    pub rr_foot: super::super::msg::rmw::Angle,

}



impl Default for JointSpace {
  fn default() -> Self {
    unsafe {
      let mut msg = std::mem::zeroed();
      if !dingo_interfaces__msg__JointSpace__init(&mut msg as *mut _) {
        panic!("Call to dingo_interfaces__msg__JointSpace__init() failed");
      }
      msg
    }
  }
}

impl rosidl_runtime_rs::SequenceAlloc for JointSpace {
  fn sequence_init(seq: &mut rosidl_runtime_rs::Sequence<Self>, size: usize) -> bool {
    // SAFETY: This is safe since the pointer is guaranteed to be valid/initialized.
    unsafe { dingo_interfaces__msg__JointSpace__Sequence__init(seq as *mut _, size) }
  }
  fn sequence_fini(seq: &mut rosidl_runtime_rs::Sequence<Self>) {
    // SAFETY: This is safe since the pointer is guaranteed to be valid/initialized.
    unsafe { dingo_interfaces__msg__JointSpace__Sequence__fini(seq as *mut _) }
  }
  fn sequence_copy(in_seq: &rosidl_runtime_rs::Sequence<Self>, out_seq: &mut rosidl_runtime_rs::Sequence<Self>) -> bool {
    // SAFETY: This is safe since the pointer is guaranteed to be valid/initialized.
    unsafe { dingo_interfaces__msg__JointSpace__Sequence__copy(in_seq, out_seq as *mut _) }
  }
}

impl rosidl_runtime_rs::Message for JointSpace {
  type RmwMsg = Self;
  fn into_rmw_message(msg_cow: std::borrow::Cow<'_, Self>) -> std::borrow::Cow<'_, Self::RmwMsg> { msg_cow }
  fn from_rmw_message(msg: Self::RmwMsg) -> Self { msg }
}

impl rosidl_runtime_rs::RmwMessage for JointSpace where Self: Sized {
  const TYPE_NAME: &'static str = "dingo_interfaces/msg/JointSpace";
  fn get_type_support() -> *const std::ffi::c_void {
    // SAFETY: No preconditions for this function.
    unsafe { rosidl_typesupport_c__get_message_type_support_handle__dingo_interfaces__msg__JointSpace() }
  }
}


#[link(name = "dingo_interfaces__rosidl_typesupport_c")]
extern "C" {
    fn rosidl_typesupport_c__get_message_type_support_handle__dingo_interfaces__msg__TaskSpace() -> *const std::ffi::c_void;
}

#[link(name = "dingo_interfaces__rosidl_generator_c")]
extern "C" {
    fn dingo_interfaces__msg__TaskSpace__init(msg: *mut TaskSpace) -> bool;
    fn dingo_interfaces__msg__TaskSpace__Sequence__init(seq: *mut rosidl_runtime_rs::Sequence<TaskSpace>, size: usize) -> bool;
    fn dingo_interfaces__msg__TaskSpace__Sequence__fini(seq: *mut rosidl_runtime_rs::Sequence<TaskSpace>);
    fn dingo_interfaces__msg__TaskSpace__Sequence__copy(in_seq: &rosidl_runtime_rs::Sequence<TaskSpace>, out_seq: *mut rosidl_runtime_rs::Sequence<TaskSpace>) -> bool;
}

// Corresponds to dingo_interfaces__msg__TaskSpace
#[cfg_attr(feature = "serde", derive(Deserialize, Serialize))]


// This struct is not documented.
#[allow(missing_docs)]

#[repr(C)]
#[derive(Clone, Debug, PartialEq, PartialOrd)]
pub struct TaskSpace {

    // This member is not documented.
    #[allow(missing_docs)]
    pub header: std_msgs::msg::rmw::Header,


    // This member is not documented.
    #[allow(missing_docs)]
    pub fl_foot: geometry_msgs::msg::rmw::Point,


    // This member is not documented.
    #[allow(missing_docs)]
    pub fr_foot: geometry_msgs::msg::rmw::Point,


    // This member is not documented.
    #[allow(missing_docs)]
    pub rl_foot: geometry_msgs::msg::rmw::Point,


    // This member is not documented.
    #[allow(missing_docs)]
    pub rr_foot: geometry_msgs::msg::rmw::Point,

}



impl Default for TaskSpace {
  fn default() -> Self {
    unsafe {
      let mut msg = std::mem::zeroed();
      if !dingo_interfaces__msg__TaskSpace__init(&mut msg as *mut _) {
        panic!("Call to dingo_interfaces__msg__TaskSpace__init() failed");
      }
      msg
    }
  }
}

impl rosidl_runtime_rs::SequenceAlloc for TaskSpace {
  fn sequence_init(seq: &mut rosidl_runtime_rs::Sequence<Self>, size: usize) -> bool {
    // SAFETY: This is safe since the pointer is guaranteed to be valid/initialized.
    unsafe { dingo_interfaces__msg__TaskSpace__Sequence__init(seq as *mut _, size) }
  }
  fn sequence_fini(seq: &mut rosidl_runtime_rs::Sequence<Self>) {
    // SAFETY: This is safe since the pointer is guaranteed to be valid/initialized.
    unsafe { dingo_interfaces__msg__TaskSpace__Sequence__fini(seq as *mut _) }
  }
  fn sequence_copy(in_seq: &rosidl_runtime_rs::Sequence<Self>, out_seq: &mut rosidl_runtime_rs::Sequence<Self>) -> bool {
    // SAFETY: This is safe since the pointer is guaranteed to be valid/initialized.
    unsafe { dingo_interfaces__msg__TaskSpace__Sequence__copy(in_seq, out_seq as *mut _) }
  }
}

impl rosidl_runtime_rs::Message for TaskSpace {
  type RmwMsg = Self;
  fn into_rmw_message(msg_cow: std::borrow::Cow<'_, Self>) -> std::borrow::Cow<'_, Self::RmwMsg> { msg_cow }
  fn from_rmw_message(msg: Self::RmwMsg) -> Self { msg }
}

impl rosidl_runtime_rs::RmwMessage for TaskSpace where Self: Sized {
  const TYPE_NAME: &'static str = "dingo_interfaces/msg/TaskSpace";
  fn get_type_support() -> *const std::ffi::c_void {
    // SAFETY: No preconditions for this function.
    unsafe { rosidl_typesupport_c__get_message_type_support_handle__dingo_interfaces__msg__TaskSpace() }
  }
}


#[link(name = "dingo_interfaces__rosidl_typesupport_c")]
extern "C" {
    fn rosidl_typesupport_c__get_message_type_support_handle__dingo_interfaces__msg__ElectricalMeasurements() -> *const std::ffi::c_void;
}

#[link(name = "dingo_interfaces__rosidl_generator_c")]
extern "C" {
    fn dingo_interfaces__msg__ElectricalMeasurements__init(msg: *mut ElectricalMeasurements) -> bool;
    fn dingo_interfaces__msg__ElectricalMeasurements__Sequence__init(seq: *mut rosidl_runtime_rs::Sequence<ElectricalMeasurements>, size: usize) -> bool;
    fn dingo_interfaces__msg__ElectricalMeasurements__Sequence__fini(seq: *mut rosidl_runtime_rs::Sequence<ElectricalMeasurements>);
    fn dingo_interfaces__msg__ElectricalMeasurements__Sequence__copy(in_seq: &rosidl_runtime_rs::Sequence<ElectricalMeasurements>, out_seq: *mut rosidl_runtime_rs::Sequence<ElectricalMeasurements>) -> bool;
}

// Corresponds to dingo_interfaces__msg__ElectricalMeasurements
#[cfg_attr(feature = "serde", derive(Deserialize, Serialize))]


// This struct is not documented.
#[allow(missing_docs)]

#[repr(C)]
#[derive(Clone, Debug, PartialEq, PartialOrd)]
pub struct ElectricalMeasurements {

    // This member is not documented.
    #[allow(missing_docs)]
    pub battery_voltage_level: f32,


    // This member is not documented.
    #[allow(missing_docs)]
    pub servo_buck_voltage_level: f32,

}



impl Default for ElectricalMeasurements {
  fn default() -> Self {
    unsafe {
      let mut msg = std::mem::zeroed();
      if !dingo_interfaces__msg__ElectricalMeasurements__init(&mut msg as *mut _) {
        panic!("Call to dingo_interfaces__msg__ElectricalMeasurements__init() failed");
      }
      msg
    }
  }
}

impl rosidl_runtime_rs::SequenceAlloc for ElectricalMeasurements {
  fn sequence_init(seq: &mut rosidl_runtime_rs::Sequence<Self>, size: usize) -> bool {
    // SAFETY: This is safe since the pointer is guaranteed to be valid/initialized.
    unsafe { dingo_interfaces__msg__ElectricalMeasurements__Sequence__init(seq as *mut _, size) }
  }
  fn sequence_fini(seq: &mut rosidl_runtime_rs::Sequence<Self>) {
    // SAFETY: This is safe since the pointer is guaranteed to be valid/initialized.
    unsafe { dingo_interfaces__msg__ElectricalMeasurements__Sequence__fini(seq as *mut _) }
  }
  fn sequence_copy(in_seq: &rosidl_runtime_rs::Sequence<Self>, out_seq: &mut rosidl_runtime_rs::Sequence<Self>) -> bool {
    // SAFETY: This is safe since the pointer is guaranteed to be valid/initialized.
    unsafe { dingo_interfaces__msg__ElectricalMeasurements__Sequence__copy(in_seq, out_seq as *mut _) }
  }
}

impl rosidl_runtime_rs::Message for ElectricalMeasurements {
  type RmwMsg = Self;
  fn into_rmw_message(msg_cow: std::borrow::Cow<'_, Self>) -> std::borrow::Cow<'_, Self::RmwMsg> { msg_cow }
  fn from_rmw_message(msg: Self::RmwMsg) -> Self { msg }
}

impl rosidl_runtime_rs::RmwMessage for ElectricalMeasurements where Self: Sized {
  const TYPE_NAME: &'static str = "dingo_interfaces/msg/ElectricalMeasurements";
  fn get_type_support() -> *const std::ffi::c_void {
    // SAFETY: No preconditions for this function.
    unsafe { rosidl_typesupport_c__get_message_type_support_handle__dingo_interfaces__msg__ElectricalMeasurements() }
  }
}


