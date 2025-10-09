import cv2
import numpy as np
import matplotlib.pyplot as plt
import os
import glob

# --------------------
# 输入路径
# --------------------
img_dir = r"C:\Users\28236\Desktop\yinhuanshibie\yihuanshibie\runs\obb\predict"   # 图片所在文件夹
label_dir = r"C:\Users\28236\Desktop\yinhuanshibie\yihuanshibie\datasets\testset\labels"  # 标签文件夹
out_dir = r"C:\Users\28236\Desktop\yinhuanshibie\yihuanshibie\runs\obb"  # 输出结果文件夹

# --------------------
# 类别映射（自己改）
# --------------------
class_names = {
    0: "裂缝",
    1: "渗水",
    # 2: "钢筋外露",
}

# --------------------
# 创建输出目录
# --------------------
os.makedirs(out_dir, exist_ok=True)

# --------------------
# 批量处理图片
# --------------------
img_paths = glob.glob(os.path.join(img_dir, "*.jpg"))

if not img_paths:
    print("❌ 没有找到图片，请检查路径:", img_dir)

for img_path in img_paths:
    # 读取图片（支持中文路径）
    img = cv2.imdecode(np.fromfile(img_path, dtype=np.uint8), -1)
    if img is None:
        print("❌ 图片读取失败:", img_path)
        continue

    h, w = img.shape[:2]

    # 找对应标签文件
    base_name = os.path.splitext(os.path.basename(img_path))[0]
    label_path = os.path.join(label_dir, base_name + ".txt")

    if not os.path.exists(label_path):
        print("⚠️ 没有找到标签文件:", label_path)
        continue

    # 读取标签
    with open(label_path, "r", encoding="utf-8") as f:
        lines = f.readlines()

    # 绘制标注框
    for line in lines:
        parts = line.strip().split()
        cls_id = int(parts[0])
        coords = list(map(float, parts[1:]))

        pts = []
        for i in range(0, len(coords), 2):
            x = int(coords[i] * w)
            y = int(coords[i+1] * h)
            pts.append([x, y])
        pts = np.array(pts, np.int32).reshape((-1, 1, 2))

        # 🔴 画红色多边形
        cv2.polylines(img, [pts], isClosed=True, color=(0, 0, 255), thickness=20)

        # 类别文字（仍然用红色）
        label_text = class_names.get(cls_id, str(cls_id))
        x_min, y_min = np.min(pts[:,0,0]), np.min(pts[:,0,1])
        cv2.putText(img, label_text, (x_min, max(y_min-5, 0)),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)

    # 保存结果（支持中文路径）
    out_path = os.path.join(out_dir, base_name + "_labeled.jpg")
    cv2.imencode(".jpg", img)[1].tofile(out_path)
    print(f"✅ 保存完成: {out_path}")

print("🎉 所有图片处理完成！")
