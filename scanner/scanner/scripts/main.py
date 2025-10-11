#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from rclpy.qos import QoSProfile, ReliabilityPolicy, HistoryPolicy
from message_filters import Subscriber, ApproximateTimeSynchronizer
import numpy as np
import cv2
import math
from cv_bridge import CvBridge, CvBridgeError
from sensor_msgs.msg import Image, CameraInfo
from std_msgs.msg import Empty

from .barcode import Barcode, BarcodeManager
from .utils import utils, model_cut
from ros2_tools.msg import LidarPose

class FrameData:
    def __init__(self, rgb_img, depth_img, odom_msg):
        self.rgb_img = rgb_img
        self.depth_img = depth_img
        self.odom_msg = odom_msg

class d435Info:
    def __init__(self, fx, fy, cx, cy):
        self.received = False
        self.fx = fx
        self.fy = fy
        self.cx = cx
        self.cy = cy

class scanner_node(utils):
    def __init__(self):
        super().__init__('scanner_node')
        self.bridge = CvBridge()
        self.d435_info = d435Info(615.0, 615.0, 320.0, 240.0) # d435内参
        self.current_frame = None # 按帧存储信息FrameData

        # d435内参
        self.camera_info_sub = self.create_subscription(
            CameraInfo,
            '/camera/camera_info',
            self.camera_info_cb,
            1
        )

        self.ready_pub = self.create_publisher(Empty, 'ready', 10) # 发布ready信号
        qos_profile = QoSProfile(
        reliability=ReliabilityPolicy.RELIABLE,
            history=HistoryPolicy.KEEP_LAST,
            depth=5
        )

        # 图像+里程计
        self.rgb_sub = Subscriber(self, Image, '/camera/camera/color/image_raw', qos_profile=qos_profile)
        self.depth_sub = Subscriber(self, Image, '/camera/camera/depth/image_rect_raw', qos_profile=qos_profile)
        self.odom_sub = Subscriber(self, LidarPose, '/lidar_data', qos_profile=qos_profile)
        self.time_sync = ApproximateTimeSynchronizer( # 时间近似同步器
            [self.rgb_sub, self.depth_sub, self.odom_sub],
            queue_size=10,
            slop=0.05
        )
        self.time_sync.registerCallback(self.ts_cb)

        try:
            self.info("开始模型预热...") \
                .warmup_model() \
                .info("模型预热完成") \
                .start_process_thread() \
                .info("子线程启动完成") \
                .publish_ready() \
                .info("scanner_node已启动") \
                .spin_once()
        except Exception as e:
            self.get_logger().error(f"初始化失败: {e}")
            raise e

    @property
    def camera_fx(self):
        return self.d435_info.fx
    @property
    def camera_fy(self):
        return self.d435_info.fy
    @property
    def camera_cx(self):
        return self.d435_info.cx
    @property
    def camera_cy(self):
        return self.d435_info.cy
    @property
    def rgb_img(self):
        return self.current_frame.rgb_img
    @property
    def depth_img(self):
        return self.current_frame.depth_img
    @property
    def x(self):
        return self.current_frame.odom_msg.x
    @property
    def y(self):
        return self.current_frame.odom_msg.y
    @property
    def z(self):
        return self.current_frame.odom_msg.z
    @property
    def yaw(self):
        return self.current_frame.odom_msg.yaw
    
    # d435内参回调
    def camera_info_cb(self, msg):
        if not self.d435_info.received: # 只回调一次
            self.d435_info.fx, self.d435_info.fy, self.d435_info.cx, self.d435_info.cy = msg.k[0], msg.k[4], msg.k[2], msg.k[5]
            self.get_logger().info(f"接收到d435内参: fx={self.camera_fx}, fy={self.camera_fy}, cx={self.camera_cx}, cy={self.camera_cy}")
            self.d435_info.received = True

    # 同步回调
    def ts_cb(self, rgb_msg, depth_msg, odom_msg):
        try:
            rgb_img = self.bridge.imgmsg_to_cv2(rgb_msg, "bgr8")
            depth_img = self.bridge.imgmsg_to_cv2(depth_msg, "32FC1")
            # 封装一帧数据放入队列
            self.current_frame = FrameData(rgb_img, depth_img, odom_msg)
            self.process_queue.put(self.current_frame)
        except CvBridgeError as e:
            self.get_logger().error(f"图像转换失败: {e}")
            return

    # 处理线程
    def sub_thread(self):
        while rclpy.ok():
            frame = self.process_queue.get()
            if frame is None:
                break
            try:
                img_copy = self.classify() # 进行yolo识别
                cv2.imshow("yolo_result", img_copy) # 显示结果
                cv2.waitKey(1)
            except Exception as e:
                self.get_logger().error(f"识别处理异常: {e}")
                return

    # 进行yolo识别
    def classify(self):
        img_copy = self.rgb_img.copy()
        try:
            YOLO_results = self.infer(self.rgb_img) # 进行yolo推理
        except Exception as e:
            self.get_logger().error(f"YOLO推理失败: {e}")
            return img_copy

        # 进行深度计算与结果储存
        for result in YOLO_results:
            if not result:
                continue

            # 1. 获取中心点的深度值
            height, width = self.depth_img.shape
            center_x, center_y = result.get_center_point()
            center_x_pixel = max(0, min(int(center_x), width - 1)) # 防止越界
            center_y_pixel = max(0, min(int(center_y), height - 1))
            depth_value = self.depth_img[center_y_pixel, center_x_pixel]/1000.0 # 深度值，单位m
            cv2.drawMarker(img_copy, (center_x_pixel, center_y_pixel), (255, 0, 0), markerType=cv2.MARKER_CROSS, markerSize=10, thickness=2)
            if depth_value < 0.3 or depth_value > 2.0 or np.isnan(depth_value):
                self.get_logger().info(f"无效深度值: {depth_value}m")
                continue

            # 2. 将yolo坐标转换为相机系下的坐标
            # 相机坐标系：x向右，y向下，z向前
            camera_x = (center_x_pixel - self.camera_cx) * depth_value / self.camera_fx
            camera_y = (center_y_pixel - self.camera_cy) * depth_value / self.camera_fy
            camera_z = depth_value

            # 3. 坐标系转换，相机系 → 机体系
            # 相机安装偏移
            camera_offset_x = 0.05  # 相对雷达中心向前10cm
            camera_offset_y = 0.0   # 相对雷达中心线上
            camera_offset_z = 0.05  # 相对雷达基座向下5cm

            # 物体在机体坐标系的位置（前置安装）
            robot_local_x = camera_z + camera_offset_x      # 相机Z轴(向前) → 机体X轴(向前)
            robot_local_y = -camera_x + camera_offset_y     # 相机X轴(向右) → 机体Y轴(向左)
            robot_local_z = -camera_y + camera_offset_z     # 相机Y轴(向下) → 机体Z轴(向上)

            # 4. 机器人坐标系转换到全局坐标系，忽略roll和pitch只做二维变换
            cos_yaw = math.cos(self.yaw)
            sin_yaw = math.sin(self.yaw)
            global_x = self.x + (robot_local_x * cos_yaw - robot_local_y * sin_yaw)
            global_y = self.y + (robot_local_x * sin_yaw + robot_local_y * cos_yaw)
            global_z = self.z + robot_local_z

            self.get_logger().info(
                f"像素=({center_x_pixel},{center_y_pixel}), "
                f"深度={depth_value:.2f}m, "
                f"相机系本地坐标=({camera_x:.2f},{camera_y:.2f},{camera_z:.2f}), "
                f"机体系本地坐标=({robot_local_x:.2f},{robot_local_y:.2f},{robot_local_z:.2f}), "
                f"全局坐标=({global_x:.2f},{global_y:.2f},{global_z:.2f})"
            )

            # 5. 判重
            result.set_3d_global_coordinates(global_x, global_y, global_z) # 设置全局坐标
            self.barcode_manager.add_new_barcode(result) # 添加新扫码结果

            # 6. 绘制结果
            x1, y1, x2, y2 = map(int, result.box)
            cv2.rectangle(img_copy, (x1, y1), (x2, y2), color=(0, 255, 0), thickness=2)

            # 显示多信息
            lines = [
                f"ID:{result.id} CLS:{result.cls_id} Conf:{result.confidence:.2f}",
                f"Pixel:({center_x_pixel},{center_y_pixel}) Depth:{depth_value:.2f}m",
                f"Cam:({camera_x:.2f},{camera_y:.2f},{camera_z:.2f})",
                f"Robot:({robot_local_x:.2f},{robot_local_y:.2f},{robot_local_z:.2f})",
                f"Global:({global_x:.2f},{global_y:.2f},{global_z:.2f})"
            ]

            # 绘制文本背景和文本
            line_height = 20
            for i, line in enumerate(lines):
                text_y = y1 - 10 - (len(lines) - 1 - i) * line_height
                if text_y < 0:  # 如果超出图像顶部，改为显示在框内
                    text_y = y1 + 20 + i * line_height
                
                # 获取文本尺寸
                (text_width, text_height), _ = cv2.getTextSize(line, cv2.FONT_HERSHEY_SIMPLEX, 0.4, 1)
                # 绘制文本框 + 文本
                cv2.rectangle(img_copy, (x1, text_y - text_height - 2), 
                            (x1 + text_width, text_y + 2), (0, 0, 0), -1)
                cv2.putText(img_copy, line, (x1, text_y), 
                        cv2.FONT_HERSHEY_SIMPLEX, 0.4, (255, 255, 255), 1)

        return img_copy

def main(args=None):
    rclpy.init(args=args)
    node = scanner_node()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        node.get_logger().info("scanner_node被中断")
    finally:
        node.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()
