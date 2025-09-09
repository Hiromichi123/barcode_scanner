# yolo框选 + clip识别版
#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from rclpy.qos import QoSProfile, ReliabilityPolicy, HistoryPolicy
import numpy as np
import cv2
from collections import deque

from cv_bridge import CvBridge, CvBridgeError
from sensor_msgs.msg import Image
from std_msgs.msg import Empty
from messages.msg import Vision
from ros2_tools_msgs.msg import EulerAnglesPose

from . import yolo

class yolip_node(Node):
    def __init__(self):
        super().__init__('yolip_node')
        self.bridge = CvBridge()

        # d435位姿
        self.x = 0.0
        self.y = 0.0
        self.z = 0.0 # 常量
        self.camera_fx = 615.0
        self.camera_fy = 615.0  
        self.camera_cx = 320.0
        self.camera_cy = 240.0

        # 图像缓存最新3帧
        self.image_cache = deque(maxlen=3)
        self.depth_cache = deque(maxlen=3)
        self.odom_msg = None

        self.ready_pub = self.create_publisher(Empty, 'ready', 10)
        self.odom_pub = self.create_publisher(Vision, 'vision', 10)
        qos_profile = QoSProfile(
        reliability=ReliabilityPolicy.RELIABLE,
            history=HistoryPolicy.KEEP_LAST,
            depth=1
        )
        self.rgb_subscription = self.create_subscription(
            Image,
            '/camera/camera/color/image_raw',
            self.rgb_cb,
            qos_profile
        )
        self.odom_sub = self.create_subscription(
            EulerAnglesPose,
            '/lidar/euler_angles_pose',
            self.odom_cb,
            1
        )

        # 预热
        self.get_logger().info("开始模型预热...")
        input = np.zeros((960, 960, 3), dtype=np.uint8) # 空图像
        yolo.infer_cut(input)
        self.get_logger().info("yolip_node初始化完成")
        self.ready_pub.publish(Empty())  # 发布ready信号
        rclpy.spin_once(self, timeout_sec=0.1)

    # rgb回调
    def rgb_cb(self, msg):
        try:
            bgr_img = self.bridge.imgmsg_to_cv2(msg, "bgr8")
            # 添加到缓存（自动保持最新3帧）
            self.image_cache.append(bgr_img.copy())
        except CvBridgeError as e:
            self.get_logger().error(f"图像转换失败: {e}")

    # 深度图回调
    def depth_cb(self, msg):
        try:
            depth_img = self.bridge.imgmsg_to_cv2(msg, "32FC1")
            self.depth_cache.append(depth_img.copy())
        except CvBridgeError as e:
            self.get_logger().error(f"深度图转换失败: {e}")

    # odom回调
    def odom_cb(self, msg):
        self.odom_msg = msg

    # d435内参回调
    def camera_info_cb(self, msg):
        if not self.camera_info_received:
            self.camera_fx = msg.k[0]  # K[0,0]
            self.camera_fy = msg.k[4]  # K[1,1] 
            self.camera_cx = msg.k[2]  # K[0,2]
            self.camera_cy = msg.k[5]  # K[1,2]

    # 主任务
    def process(self, msg):
        # 检查缓存中是否有图像
        if not self.image_cache:
            self.get_logger().warn("图像缓存为空")
            return

        # 获取最新的图像
        latest_frame = self.image_cache[-1]
        rgb_img = latest_frame.copy()
        try:
            img_copy = rgb_img.copy()
            self.classify(rgb_img, img_copy, msg)

            # 显示结果
            cv2.imshow("yolo_result", img_copy)
            cv2.waitKey(1)

        except Exception as e:
            self.get_logger().error(f"识别处理异常: {e}")
            return

    # 进行yolo识别
    def classify(self, img, img_copy, msg):
        cv2.circle(img_copy, (640, 360), 5, (0, 255, 0), -1) # 绘制画面中心点

        # 及时获取odom信息
        odom_x = self.odom_msg.x
        odom_y = self.odom_msg.y
        self.get_logger().info(f"odom_x: {odom_x}, odom_y: {odom_y}") 

        # 进行yolo剪裁
        current_results, future_results = yolo.infer_cut(img)

        # 绘制yolo矩形框
        yolo.draw_all_yolo_boxes(img_copy, current_results) # 当前区域
        yolo.draw_all_yolo_boxes(img_copy, future_results, color=(255, 0, 0)) # 未来区域

        #对当前区域的yolo框进行CLIP识别
        valid_results = []
        for cut_result in current_results:
            if not cut_result:
                continue

            clip_results = clip.infer(cut_result.square_cut_img)
            probs = {}
            for clip_result in clip_results:
                if clip_result.confidence > 0.3:
                    probs[clip_result.name] = clip_result.confidence
            if not probs:
                continue

            result = max(probs, key=probs.get)
            confidence = probs[result]
            center_x, center_y = cut_result.get_center_point()
            valid_results.append({
                'cut_result': cut_result,
                'result': result,
                'confidence': confidence,
                'center_x': center_x,
                'center_y': center_y,
                'probs': probs
            })

            # 1. 获取YOLO检测的中心点像素坐标
            center_x_pixel, center_y_pixel = cut_result.get_center_point()
            msg.center_x = int(center_x_pixel)
            msg.center_y = int(center_y_pixel)

            # 2. 从深度图像中获取中心点的深度值
            height, width = depth_img.shape
            center_x_pixel = max(0, min(int(center_x_pixel), width - 1)) # 防止越界
            center_y_pixel = max(0, min(int(center_y_pixel), height - 1))
            depth_value = depth_img[center_y_pixel, center_x_pixel]
            if depth_value <= 0.3 or depth_value >= 2.0 or np.isnan(depth_value):
                self.get_logger().info(f"无效深度值: {depth_value}m")
                return
            else :
                self.get_logger().info(f"深度值: {depth_value:.2f}m")

            # 3. 将yolo坐标转换为相机坐标系下的3D坐标
            # 相机坐标系：x向右，y向下，z向前
            camera_x = (center_x_pixel - self.camera_cx) * depth_value / self.camera_fx
            camera_y = (center_y_pixel - self.camera_cy) * depth_value / self.camera_fy
            camera_z = depth_value

            # 4. 转换到全局坐标系（D435对地放置）
            # D435对地坐标系：x向右，y向下，z向前
            # 机器人全局坐标系：x向前，y向左 
            global_x = self.x + camera_y
            global_y = self.y - camera_x

        # 发布Vision结果
        Vision_msg = Vision()
        self.odom_pub.publish(Vision_msg)

def main(args=None):
    rclpy.init(args=args)
    node = yolip_node()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        node.get_logger().info("yolip_node被中断")
    finally:
        node.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()
