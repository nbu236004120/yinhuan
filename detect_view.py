import cv2
import numpy as np
import os


def draw_obb_boxes(image_dir, label_dir, output_dir, thickness=2):
    """
    根据YOLO-OBB标注文件在图片上绘制有向边界框

    参数：
    image_dir: 图片文件夹路径
    label_dir: 标注文件夹路径
    output_dir: 输出结果文件夹路径
    thickness: 框线粗细
    """
    # 创建输出目录
    os.makedirs(output_dir, exist_ok=True)

    # 遍历图片目录
    for img_name in os.listdir(image_dir):
        # 过滤非图片文件
        if not img_name.lower().endswith(('.jpg', '.jpeg', '.png')):
            continue

        # 构造对应标注文件路径
        base_name = os.path.splitext(img_name)[0]
        label_path = os.path.join(label_dir, base_name + '.txt')

        # 跳过没有标注文件的图片
        if not os.path.exists(label_path):
            continue

        # 读取图片
        img_path = os.path.join(image_dir, img_name)
        img = cv2.imread(img_path)
        if img is None:
            continue

        # 获取图片尺寸
        img_h, img_w = img.shape[:2]

        # 读取标注文件
        with open(label_path, 'r') as f:
            lines = f.readlines()

        # 处理每个标注
        for line in lines:
            parts = line.strip().split()
            if len(parts) != 9:  # 检查格式有效性
                continue

            try:
                # 解析坐标并转换为浮点数
                coords = list(map(float, parts[1:]))
            except ValueError:
                continue

            # 将归一化坐标转换为实际坐标
            points = []
            for i in range(0, 8, 2):
                x = int(coords[i] * img_w)
                y = int(coords[i + 1] * img_h)
                points.append([x, y])

            # 转换为numpy数组并调整形状
            pts = np.array(points, dtype=np.int32).reshape((-1, 1, 2))

            # 绘制红色多边形（BGR格式）
            cv2.polylines(img, [pts], isClosed=True,
                          color=(0, 0, 255), thickness=thickness)

        # 保存结果
        output_path = os.path.join(output_dir, img_name)
        cv2.imwrite(output_path, img)


# 使用示例
if __name__ == "__main__":
    draw_obb_boxes(
        image_dir='D:/homework/GraduationDesign/ultralytics-main/runs/obb/predict14',
        #image_dir='D:/homework/GraduationDesign/ultralytics-main/datasets/testset/images',
        label_dir='D:/homework/GraduationDesign/ultralytics-main/datasets/testset/labels',
        output_dir=r'D:\homework\GraduationDesign\ultralytics-main\tryResults',
        thickness=5
    )