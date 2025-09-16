from ultralytics import YOLO
import cv2
import os

# 获取模型文件的绝对路径
current_dir = os.path.dirname(os.path.abspath(__file__))
model_path = os.path.join(current_dir, "yolo_cut.pt")
model_cut = YOLO(model_path, verbose=False)

class barcode():
    cls_id = None # 类别ID
    id = None # 计数ID
    box = None # 边界框
    confidence = None # 置信度
    (x, y, z) = (None, None, None) # 中心点三维坐标
    delta = 0.05 # 中心点误差范围

    def __init__(self, cls_id=None, id=None, box=None, confidence=None):
        if confidence != None:
            self.confidence = float(confidence)
        if cls_id != None:
            self.cls_id = int(cls_id)
        if id != None:
            self.id = int(id)
        self.box = box
    
    # 获取矩形框的像素中心
    def get_center_point(self):
        x1, y1, x2, y2 = map(int, self.box[:4])
        center_x = int((x1 + x2)/2)
        center_y = int((y1 + y2)/2)
        return (center_x, center_y)

    # 获取中心点的三维坐标
    def get_3d_center_point(self):
        return (self.x, self.y, self.z)

# 裁切中心识别区域
def infer(img, confidence_threshold: float = 0.5) -> list[barcode]:
    results = model_cut(img, verbose=False)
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
        return result_list # 返回空结果

    for i in range(len(boxes)):
        box = boxes.xyxy[i].cpu().numpy().tolist() # (x1, y1, x2, y2)
        if boxes.conf[i].item() < confidence_threshold:
            continue
            
        # 判断中心是否在边界内
        if (left_bound < (box[0]+box[2])/2 < right_bound and 
            top_bound < (box[1]+box[3])/2 < bottom_bound):
                result_list.append(barcode(confidence = boxes.conf[i].item(), # 置信度
                                            cls_id = int(boxes.cls[i].item()), # 类别ID
                                            box = box))
    return result_list
        
# 绘制当前yolo矩形框+置信度
def draw_current_yolo_box(img, yolo_result: barcode, color=(0, 255, 0), thickness=2):
    if not yolo_result:
        return
    x1, y1, x2, y2 = map(int, yolo_result.box)
    cv2.rectangle(img, (x1, y1), (x2, y2), color, thickness)
    confidence = yolo_result.confidence
    name = yolo_result.cls_id if hasattr(yolo_result, 'name') else "obj"
    label = f"{name}: {confidence:.2f}"
    cv2.putText(img, label, (x1, y1 - 5), 
               cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), thickness)

# 手动测试
if __name__ == "__main__":
    img = cv2.imread("test.jpg", flags=1)
    if img is None:
        raise FileNotFoundError("找不到图片")

    results = infer(img)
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
