#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
import numpy as np
import cv2
import os
from cv_bridge import CvBridge, CvBridgeError
from sensor_msgs.msg import Image

class ShotNode(Node):
    def __init__(self):
        super().__init__('shot_node')
        self.bridge = CvBridge()
        
        # 初始化变量
        self.current_rgb_img = None
        self.image_counter = 1
        self.save_dir = "captured_images"
        
        # 创建保存目录
        if not os.path.exists(self.save_dir):
            os.makedirs(self.save_dir)
            self.get_logger().info(f"创建保存目录: {self.save_dir}")
        else:
            # 检查已有图片，从最大序号+1开始
            existing_files = [f for f in os.listdir(self.save_dir) if f.endswith('.jpg')]
            if existing_files:
                numbers = []
                for f in existing_files:
                    try:
                        num = int(f.split('.')[0])
                        numbers.append(num)
                    except ValueError:
                        continue
                if numbers:
                    self.image_counter = max(numbers) + 1
                    self.get_logger().info(f"检测到已有图片，从 {self.image_counter}.jpg 开始")

        # 订阅彩色图像
        self.rgb_sub = self.create_subscription(
            Image,
            '/camera/camera/color/image_raw',
            self.rgb_cb,
            10
        )
        
        self.get_logger().info("shot_node 启动成功！")
        self.get_logger().info("按 '空格' 保存图像，按 'q' 退出")

    def rgb_cb(self, rgb_msg):
        try:
            self.current_rgb_img = self.bridge.imgmsg_to_cv2(rgb_msg, "bgr8")
        except CvBridgeError as e:
            self.get_logger().error(f"图像转换失败: {e}")
            return

    def run(self):
        """主循环：显示图像并处理按键"""
        while rclpy.ok():
            # 处理ROS回调
            rclpy.spin_once(self, timeout_sec=0.01)
            
            # 显示图像
            if self.current_rgb_img is not None:
                # 复制图像用于显示
                display_img = self.current_rgb_img.copy()
                
                # 添加提示信息
                cv2.putText(display_img, 
                           f"Press SPACE to save | Press Q to quit | Next: {self.image_counter}.jpg",
                           (10, 30), 
                           cv2.FONT_HERSHEY_SIMPLEX, 
                           0.7, 
                           (0, 255, 0), 
                           2)
                
                cv2.imshow("D435 RGB Camera", display_img)
            
            # 处理按键
            key = cv2.waitKey(1) & 0xFF
            
            if key == ord(' '):  # 空格键保存
                if self.current_rgb_img is not None:
                    filename = os.path.join(self.save_dir, f"{self.image_counter}.jpg")
                    cv2.imwrite(filename, self.current_rgb_img)
                    self.get_logger().info(f"✅ 保存图像: {filename}")
                    self.image_counter += 1
                else:
                    self.get_logger().warn("⚠️ 没有可用图像")
            
            elif key == ord('q'):  # q键退出
                self.get_logger().info("退出程序")
                break

def main(args=None):
    rclpy.init(args=args)
    node = ShotNode()
    
    try:
        node.run()
    except KeyboardInterrupt:
        node.get_logger().info("shot_node 被中断")
    finally:
        cv2.destroyAllWindows()
        node.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()