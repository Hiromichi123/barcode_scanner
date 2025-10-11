import os
from typing import List
import cv2
import numpy as np
import rclpy
from rclpy.node import Node
from queue import Queue
import threading
from std_msgs.msg import Empty
from ultralytics import YOLO
from .barcode import Barcode, BarcodeManager

# 获取模型文件的绝对路径
current_dir = os.path.dirname(os.path.abspath(__file__))
model_path = os.path.join(current_dir, "best.pt")
model_cut = YOLO(model_path, verbose=False)

class utils(Node):
    def __init__(self, node_name: str):
        super().__init__(node_name)

        # 初始化扫码管理器
        self.barcode_manager = BarcodeManager(
            distance_threshold=0.05,
            save_file="scanned_Barcodes.json"
        )

    # 日志输出
    def info(self, msg: str):
        self.get_logger().info(msg)
        return self
    
    # 模型预热
    def warmup_model(self):
        input = np.zeros((960, 960, 3), dtype=np.uint8)
        model_cut.predict(input)
        return self

    # 启动处理线程
    def start_process_thread(self):
        self.process_queue = Queue()
        self.process_thread = threading.Thread(target=self.sub_thread, daemon=True)
        self.process_thread.start()
        return self

    # 发布准备就绪
    def publish_ready(self):
        self.ready_pub.publish(Empty())
        return self

    # spin一次
    def spin_once(self):
        rclpy.spin_once(self, timeout_sec=0.1)
        return self
    
    # 推理中心区域，返回全部yolo结果list
    def infer(self, img: np.ndarray, confidence_threshold: float = 0.5) -> List[Barcode]:
        if not isinstance(img, np.ndarray):
            raise TypeError(f"输入必须是 np.ndarray，当前类型: {type(img)}")

        results = model_cut(img)
        result_list = []

        # 计算中心区域边界
        img_height, img_width = img.shape[:2]
        center_size = img_width * 4 // 5  # 四分之五
        left_bound = (img_width - center_size) // 2
        right_bound = left_bound + center_size
        top_bound = (img_height - center_size) // 2
        bottom_bound = top_bound + center_size

        boxes = results[0].boxes # 提取边界框
        if boxes is None or len(boxes) == 0:
            return result_list

        for i in range(len(boxes)):
            box = boxes.xyxy[i].cpu().numpy().tolist() # (x1, y1, x2, y2)
            if boxes.conf[i].item() < confidence_threshold:
                continue
                
            # 判断中心是否在边界内
            if (left_bound < (box[0]+box[2])/2 < right_bound and 
                top_bound < (box[1]+box[3])/2 < bottom_bound):
                    result_list.append(Barcode(confidence = boxes.conf[i].item(), # 置信度
                                                cls_id = int(boxes.cls[i].item()), # 类别ID
                                                box = box))
        return result_list

# test
if __name__ == "__main__":
    img = cv2.imread("test.jpg", flags=1)
    if img is None:
        raise FileNotFoundError("找不到图片")
    
    utils = utils("test_utils")
    results = utils.model_cut.predict(img)
    for result in results:
        print(result.id, result.name, result.confidence, type(result.square_cut_img))

        x1, y1, x2, y2 = map(int, result.box)
        label = f"{result.name} {result.confidence:.2f}"

        cv2.rectangle(img, (x1, y1), (x2, y2), (0, 255, 0), 2)
        cv2.putText(img, label, (x1, y1 - 10), cv2.FONT_HERSHEY_SIMPLEX,
                    0.5, (0, 255, 0), 1)

    cv2.imshow("YOLOv8 Detection", img)
    cv2.waitKey(0)
    cv2.destroyAllWindows()