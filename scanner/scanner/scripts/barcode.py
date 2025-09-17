import math
import cv2
import os
import json
from datetime import datetime
from typing import List

# 二维码数据类
class Barcode():
    # yolo信息
    cls_id = None # 类别ID
    box = None # 边界框
    confidence = None # 置信度

    # 扫描管理
    id = None # 计数ID
    global_x, global_y, global_z = None, None, None # 中心点三维坐标
    decoded_content = None # 解码内容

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

    # 获取全局坐标
    def get_3d_global_coordinates(self):
        return (self.global_x, self.global_y, self.global_z)
    
    # 设置全局坐标
    def set_3d_global_coordinates(self, x, y, z):
        self.global_x, self.global_y, self.global_z = float(x), float(y), float(z)
        return self

    # 辅助方法：转换为字典（用于存储）
    def to_dict(self):
        return {
            'cls_id': self.cls_id,
            'box': self.box.tolist() if hasattr(self.box, 'tolist') else self.box,
            'confidence': self.confidence,
            'id': self.id,
            'global_x': self.global_x,
            'global_y': self.global_y,
            'global_z': self.global_z,
            'decoded_content': self.decoded_content
        }
    
    # 辅助方法：从字典创建对象（用于加载）
    @classmethod
    def from_dict(cls, data):
        barcode_obj = cls(
            cls_id=data.get('cls_id'),
            id=data.get('id'),
            box=data.get('box'),
            confidence=data.get('confidence')
        )
        
        if all(coord is not None for coord in [data.get('global_x'), data.get('global_y'), data.get('global_z')]):
            barcode_obj.set_3d_global_coordinates(
                data['global_x'], 
                data['global_y'], 
                data['global_z']
            )
        
        barcode_obj.decoded_content = data.get('decoded_content')
        
        return barcode_obj

# 扫码管理类
class BarcodeManager:
    """
    功能：
    1. 存储扫描过的二维码
    2. 计算是否为重复
    3. 添加新检测到的二维码
    """
    def __init__(self, distance_threshold: float = 0.05, save_file: str = "scanned_barcodes.json"):
        self.scanned_barcodes: List[Barcode] = []  # 存储结果
        self.distance_threshold = distance_threshold  # 判重距离阈值
        self.save_file = save_file
        self.id = 1 # 唯一ID计数器
        self.load_from_file() # 自动加载已保存的数据
    
    def is_duplicate(self, new_barcode: Barcode) -> bool:
        if not new_barcode.global_x or not new_barcode.global_y or not new_barcode.global_z:
            return False  # 坐标不完整，无法判断
        
        for new_barcode in self.scanned_barcodes:
            # 检查全局坐标距离
            distance = self.calculate_3d_distance(new_barcode, new_barcode)
            
            # 如果空间距离小于阈值，认为是重复
            if distance < self.distance_threshold:
                return True
                
            # 如果有解码内容且相同，也认为是重复
            if (new_barcode.decoded_content and new_barcode.decoded_content and 
                new_barcode.decoded_content == new_barcode.decoded_content):
                return True
        
        return False
    
    def add_new_barcode(self, new_barcode: Barcode) -> bool:
        # 检重
        if self.is_duplicate(new_barcode):
            return False
        
        # 分配唯一ID
        new_barcode.id = self.id
        self.id += 1
        
        self.scanned_barcodes.append(new_barcode) # 添加到内存列表
        self.save_to_file() # 保存到本地文件
        
        return True
    
    # 计算两个二维码的空间距离
    def calculate_3d_distance(self, barcode1: Barcode, barcode2: Barcode) -> float:
        if not all([barcode1.global_x, barcode1.global_y, barcode1.global_z,
                   barcode2.global_x, barcode2.global_y, barcode2.global_z]):
            return float('inf')
        
        dx = barcode1.global_x - barcode2.global_x
        dy = barcode1.global_y - barcode2.global_y
        dz = barcode1.global_z - barcode2.global_z
        
        return math.sqrt(dx*dx + dy*dy + dz*dz)

    # 保存扫描记录到文件
    def save_to_file(self):
        try:
            data = {
                'barcodes': [bc.to_dict() for bc in self.scanned_barcodes],
                'id': self.id,
                'last_updated': datetime.now().isoformat()
            }
            with open(self.save_file, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
        except Exception as e:
            print(f"保存扫描记录失败: {e}")
    
    def load_from_file(self):
        """从文件加载扫描记录"""
        try:
            if os.path.exists(self.save_file):
                with open(self.save_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    
                self.scanned_barcodes = [Barcode.from_dict(bc_data) 
                                       for bc_data in data.get('barcodes', [])]
                self.id = data.get('id', 1)
                
                print(f"已加载 {len(self.scanned_barcodes)} 个扫描记录")
        except Exception as e:
            print(f"加载扫描记录失败: {e}")
            self.scanned_barcodes = []
    
    # 辅助查询方法
    def get_scanned_count(self) -> int:
        """获取已扫描的二维码数量"""
        return len(self.scanned_barcodes)
    
    def get_all_barcodes(self) -> List[Barcode]:
        """获取所有扫描过的二维码"""
        return self.scanned_barcodes.copy()
