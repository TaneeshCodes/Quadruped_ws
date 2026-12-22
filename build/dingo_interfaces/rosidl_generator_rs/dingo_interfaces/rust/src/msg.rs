#[cfg(feature = "serde")]
use serde::{Deserialize, Serialize};



// Corresponds to dingo_interfaces__msg__Angle

// This struct is not documented.
#[allow(missing_docs)]

#[cfg_attr(feature = "serde", derive(Deserialize, Serialize))]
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
    <Self as rosidl_runtime_rs::Message>::from_rmw_message(super::msg::rmw::Angle::default())
  }
}

impl rosidl_runtime_rs::Message for Angle {
  type RmwMsg = super::msg::rmw::Angle;

  fn into_rmw_message(msg_cow: std::borrow::Cow<'_, Self>) -> std::borrow::Cow<'_, Self::RmwMsg> {
    match msg_cow {
      std::borrow::Cow::Owned(msg) => std::borrow::Cow::Owned(Self::RmwMsg {
        theta1: msg.theta1,
        theta2: msg.theta2,
        theta3: msg.theta3,
      }),
      std::borrow::Cow::Borrowed(msg) => std::borrow::Cow::Owned(Self::RmwMsg {
      theta1: msg.theta1,
      theta2: msg.theta2,
      theta3: msg.theta3,
      })
    }
  }

  fn from_rmw_message(msg: Self::RmwMsg) -> Self {
    Self {
      theta1: msg.theta1,
      theta2: msg.theta2,
      theta3: msg.theta3,
    }
  }
}


// Corresponds to dingo_interfaces__msg__JointSpace

// This struct is not documented.
#[allow(missing_docs)]

#[cfg_attr(feature = "serde", derive(Deserialize, Serialize))]
#[derive(Clone, Debug, PartialEq, PartialOrd)]
pub struct JointSpace {

    // This member is not documented.
    #[allow(missing_docs)]
    pub header: std_msgs::msg::Header,


    // This member is not documented.
    #[allow(missing_docs)]
    pub fl_foot: super::msg::Angle,


    // This member is not documented.
    #[allow(missing_docs)]
    pub fr_foot: super::msg::Angle,


    // This member is not documented.
    #[allow(missing_docs)]
    pub rl_foot: super::msg::Angle,


    // This member is not documented.
    #[allow(missing_docs)]
    pub rr_foot: super::msg::Angle,

}



impl Default for JointSpace {
  fn default() -> Self {
    <Self as rosidl_runtime_rs::Message>::from_rmw_message(super::msg::rmw::JointSpace::default())
  }
}

impl rosidl_runtime_rs::Message for JointSpace {
  type RmwMsg = super::msg::rmw::JointSpace;

  fn into_rmw_message(msg_cow: std::borrow::Cow<'_, Self>) -> std::borrow::Cow<'_, Self::RmwMsg> {
    match msg_cow {
      std::borrow::Cow::Owned(msg) => std::borrow::Cow::Owned(Self::RmwMsg {
        header: std_msgs::msg::Header::into_rmw_message(std::borrow::Cow::Owned(msg.header)).into_owned(),
        fl_foot: super::msg::Angle::into_rmw_message(std::borrow::Cow::Owned(msg.fl_foot)).into_owned(),
        fr_foot: super::msg::Angle::into_rmw_message(std::borrow::Cow::Owned(msg.fr_foot)).into_owned(),
        rl_foot: super::msg::Angle::into_rmw_message(std::borrow::Cow::Owned(msg.rl_foot)).into_owned(),
        rr_foot: super::msg::Angle::into_rmw_message(std::borrow::Cow::Owned(msg.rr_foot)).into_owned(),
      }),
      std::borrow::Cow::Borrowed(msg) => std::borrow::Cow::Owned(Self::RmwMsg {
        header: std_msgs::msg::Header::into_rmw_message(std::borrow::Cow::Borrowed(&msg.header)).into_owned(),
        fl_foot: super::msg::Angle::into_rmw_message(std::borrow::Cow::Borrowed(&msg.fl_foot)).into_owned(),
        fr_foot: super::msg::Angle::into_rmw_message(std::borrow::Cow::Borrowed(&msg.fr_foot)).into_owned(),
        rl_foot: super::msg::Angle::into_rmw_message(std::borrow::Cow::Borrowed(&msg.rl_foot)).into_owned(),
        rr_foot: super::msg::Angle::into_rmw_message(std::borrow::Cow::Borrowed(&msg.rr_foot)).into_owned(),
      })
    }
  }

  fn from_rmw_message(msg: Self::RmwMsg) -> Self {
    Self {
      header: std_msgs::msg::Header::from_rmw_message(msg.header),
      fl_foot: super::msg::Angle::from_rmw_message(msg.fl_foot),
      fr_foot: super::msg::Angle::from_rmw_message(msg.fr_foot),
      rl_foot: super::msg::Angle::from_rmw_message(msg.rl_foot),
      rr_foot: super::msg::Angle::from_rmw_message(msg.rr_foot),
    }
  }
}


// Corresponds to dingo_interfaces__msg__TaskSpace

// This struct is not documented.
#[allow(missing_docs)]

#[cfg_attr(feature = "serde", derive(Deserialize, Serialize))]
#[derive(Clone, Debug, PartialEq, PartialOrd)]
pub struct TaskSpace {

    // This member is not documented.
    #[allow(missing_docs)]
    pub header: std_msgs::msg::Header,


    // This member is not documented.
    #[allow(missing_docs)]
    pub fl_foot: geometry_msgs::msg::Point,


    // This member is not documented.
    #[allow(missing_docs)]
    pub fr_foot: geometry_msgs::msg::Point,


    // This member is not documented.
    #[allow(missing_docs)]
    pub rl_foot: geometry_msgs::msg::Point,


    // This member is not documented.
    #[allow(missing_docs)]
    pub rr_foot: geometry_msgs::msg::Point,

}



impl Default for TaskSpace {
  fn default() -> Self {
    <Self as rosidl_runtime_rs::Message>::from_rmw_message(super::msg::rmw::TaskSpace::default())
  }
}

impl rosidl_runtime_rs::Message for TaskSpace {
  type RmwMsg = super::msg::rmw::TaskSpace;

  fn into_rmw_message(msg_cow: std::borrow::Cow<'_, Self>) -> std::borrow::Cow<'_, Self::RmwMsg> {
    match msg_cow {
      std::borrow::Cow::Owned(msg) => std::borrow::Cow::Owned(Self::RmwMsg {
        header: std_msgs::msg::Header::into_rmw_message(std::borrow::Cow::Owned(msg.header)).into_owned(),
        fl_foot: geometry_msgs::msg::Point::into_rmw_message(std::borrow::Cow::Owned(msg.fl_foot)).into_owned(),
        fr_foot: geometry_msgs::msg::Point::into_rmw_message(std::borrow::Cow::Owned(msg.fr_foot)).into_owned(),
        rl_foot: geometry_msgs::msg::Point::into_rmw_message(std::borrow::Cow::Owned(msg.rl_foot)).into_owned(),
        rr_foot: geometry_msgs::msg::Point::into_rmw_message(std::borrow::Cow::Owned(msg.rr_foot)).into_owned(),
      }),
      std::borrow::Cow::Borrowed(msg) => std::borrow::Cow::Owned(Self::RmwMsg {
        header: std_msgs::msg::Header::into_rmw_message(std::borrow::Cow::Borrowed(&msg.header)).into_owned(),
        fl_foot: geometry_msgs::msg::Point::into_rmw_message(std::borrow::Cow::Borrowed(&msg.fl_foot)).into_owned(),
        fr_foot: geometry_msgs::msg::Point::into_rmw_message(std::borrow::Cow::Borrowed(&msg.fr_foot)).into_owned(),
        rl_foot: geometry_msgs::msg::Point::into_rmw_message(std::borrow::Cow::Borrowed(&msg.rl_foot)).into_owned(),
        rr_foot: geometry_msgs::msg::Point::into_rmw_message(std::borrow::Cow::Borrowed(&msg.rr_foot)).into_owned(),
      })
    }
  }

  fn from_rmw_message(msg: Self::RmwMsg) -> Self {
    Self {
      header: std_msgs::msg::Header::from_rmw_message(msg.header),
      fl_foot: geometry_msgs::msg::Point::from_rmw_message(msg.fl_foot),
      fr_foot: geometry_msgs::msg::Point::from_rmw_message(msg.fr_foot),
      rl_foot: geometry_msgs::msg::Point::from_rmw_message(msg.rl_foot),
      rr_foot: geometry_msgs::msg::Point::from_rmw_message(msg.rr_foot),
    }
  }
}


// Corresponds to dingo_interfaces__msg__ElectricalMeasurements

// This struct is not documented.
#[allow(missing_docs)]

#[cfg_attr(feature = "serde", derive(Deserialize, Serialize))]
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
    <Self as rosidl_runtime_rs::Message>::from_rmw_message(super::msg::rmw::ElectricalMeasurements::default())
  }
}

impl rosidl_runtime_rs::Message for ElectricalMeasurements {
  type RmwMsg = super::msg::rmw::ElectricalMeasurements;

  fn into_rmw_message(msg_cow: std::borrow::Cow<'_, Self>) -> std::borrow::Cow<'_, Self::RmwMsg> {
    match msg_cow {
      std::borrow::Cow::Owned(msg) => std::borrow::Cow::Owned(Self::RmwMsg {
        battery_voltage_level: msg.battery_voltage_level,
        servo_buck_voltage_level: msg.servo_buck_voltage_level,
      }),
      std::borrow::Cow::Borrowed(msg) => std::borrow::Cow::Owned(Self::RmwMsg {
      battery_voltage_level: msg.battery_voltage_level,
      servo_buck_voltage_level: msg.servo_buck_voltage_level,
      })
    }
  }

  fn from_rmw_message(msg: Self::RmwMsg) -> Self {
    Self {
      battery_voltage_level: msg.battery_voltage_level,
      servo_buck_voltage_level: msg.servo_buck_voltage_level,
    }
  }
}


