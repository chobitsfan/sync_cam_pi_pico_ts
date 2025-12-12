import rclpy
from rclpy.node import Node
from rclpy.qos import QoSProfile, QoSReliabilityPolicy, QoSDurabilityPolicy
from sensor_msgs.msg import Image

from message_filters import Subscriber, ApproximateTimeSynchronizer

def time_sync_callback(img, cam_sync):
    #print("sync", img.header, cam_sync.height)
    sync_ts = cam_sync.height
    img.header.stamp.sec = sync_ts // 1_000_000
    img.header.stamp.nanosec = (sync_ts % 1_000_000) * 1000
    img_pub.publish(img)

rclpy.init()
node = rclpy.create_node("sync_cam_ts")
img_pub = node.create_publisher(Image, "mono_left", QoSProfile(depth=1, reliability=QoSReliabilityPolicy.BEST_EFFORT, durability=QoSDurabilityPolicy.VOLATILE))
qos = QoSProfile(depth=5, reliability=QoSReliabilityPolicy.BEST_EFFORT, durability=QoSDurabilityPolicy.VOLATILE)
img_sub = Subscriber(node, Image, "mono_left_unsync", qos_profile=qos)
cam_sync_sub = Subscriber(node, Image, "cam_sync", qos_profile=qos)
time_sync = ApproximateTimeSynchronizer([img_sub, cam_sync_sub], 10, 0.002)
time_sync.registerCallback(time_sync_callback)

print("start")
rclpy.spin(node)
node.destroy_node()
rclpy.try_shutdown()
print("bye")
