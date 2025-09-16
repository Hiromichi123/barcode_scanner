import rclpy
from rclpy.node import Node
from queue import Queue
import threading
from std_msgs.msg import Empty
from numpy import np
from . import yolo

class utils(Node):
    def info(self, msg: str):
        self.get_logger().info(msg)
        return self
    
    def warmup_model(self):
        input = np.zeros((960, 960, 3), dtype=np.uint8)
        yolo.infer_cut(input)
        return self

    def start_process_thread(self):
        self.process_queue = Queue()
        self.process_thread = threading.Thread(target=self.sub_thread, daemon=True)
        self.process_thread.start()
        return self

    def publish_ready(self):
        self.ready_pub.publish(Empty())
        return self

    def spin_once(self):
        rclpy.spin_once(self, timeout_sec=0.1)
        return self