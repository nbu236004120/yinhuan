import cv2
import numpy as np
from ultralytics import YOLO

# 自定义配置
class_names = {
    0: "空鼓",
    1: "渗水",
    2: "脱落",
    3: "裂缝"
}  # 自定义类别名称

colors = {
    0: (0, 0, 255),  # 红色
    1: (255, 0, 0),  # 蓝色
    2: (0, 255, 0),  # 绿色
    3: (0, 255, 255)  # 黄色
}  # BGR颜色格式


def calculate_polygon_area(points):
    """使用shoelace公式计算多边形面积"""
    x = points[:, 0]
    y = points[:, 1]
    return 0.5 * np.abs(np.dot(x, np.roll(y, 1)) - np.dot(y, np.roll(x, 1)))


def process_results(results):
    total_defects = 0
    total_area = 0

    for i, result in enumerate(results):
        img = result.orig_img.copy()
        defects_info = []
        current_total = 0
        current_area = 0

        if hasattr(result, 'obb'):
            # 处理旋转边界框(OBB)
            for j, obb in enumerate(result.obb):
                # 获取预测框信息
                points = obb.xyxyxyxy.reshape(4, 2).cpu().numpy()
                cls = obb.cls.item()
                area = calculate_polygon_area(points)

                # 获取颜色和名称
                color = colors.get(cls, (0, 0, 0))  # 默认黑色
                name = class_names.get(cls, "Unknown")

                # 绘制预测框（线宽5）
                cv2.polylines(img, [points.astype(np.int32)],
                              isClosed=True, color=color, thickness=5)

                # 计算中心点用于显示编号
                center = np.mean(points, axis=0).astype(int)

                # 绘制编号和类别信息
                current_total += 1
                current_area += area
                defect_id = current_total

                # 大字号文本参数
                font_scale = 3
                thickness = 6

                # 在中心位置绘制编号
                cv2.putText(img, str(defect_id),
                            tuple(center),
                            cv2.FONT_HERSHEY_DUPLEX,
                            font_scale, color, thickness)

                # 在左上角显示详细信息
                info_text = f"{defect_id}: {name} ({area:.1f}px)"
                cv2.putText(img, info_text,
                            (10, 30 + 40 * (defect_id - 1)),  # 垂直排列
                            cv2.FONT_HERSHEY_SIMPLEX,
                            0.8, color, 2)

                defects_info.append({
                    "id": defect_id,
                    "type": name,
                    "area": area
                })

            # 绘制统计信息
            summary = f"Total: {current_total} Area: {current_area:.1f}px"
            cv2.putText(img, summary, (10, img.shape[0] - 30),
                        cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)

            # 保存结果
            cv2.imwrite(f'runs/a/result_{i}.jpg', img)

            # 打印当前图片信息
            print(f"\nImage {i + 1} Results:")
            for info in defects_info:
                print(f"ID: {info['id']:02d} | Type: {info['type']:12} | Area: {info['area']:7.1f}px")
            print(f"Total Defects: {current_total}, Total Area: {current_area:.1f}px")

            total_defects += current_total
            total_area += current_area

    print("\nFinal Summary:")
    print(f"All Images Total Defects: {total_defects}")
    print(f"All Images Total Area: {total_area:.1f}px")


if __name__ == '__main__':
    # 加载模型
    model = YOLO(model=r'D:\homework\GraduationDesign\ultralytics-main\runs\obb\train19\weights\best.pt')

    # 进行预测
    results = model.predict(
        source=r'D:\homework\GraduationDesign\ultralytics-main\datasets\425',
        save=False,  # 关闭自动保存
        show=False,
        iou=0.1,
        conf=0.4,
        verbose=False
    )

    # 处理结果
    process_results(results)