from std_msgs.msg import String


class StatusPublisher:
    """Publishes human-readable robot status messages to ROS 2."""

    def __init__(self, node):
        self.status_publisher = node.create_publisher(
            String, '/robot_status_messages', 10
        )

    def publish_message(self, message):
        msg = String()
        msg.data = str(message)
        self.status_publisher.publish(msg)
