import os
import glob
from PIL import Image


def normalize_coordinates_to_original(folder_path):
    """
    将文件夹中所有txt文件的坐标归一化并直接写回原始文件

    Args:
        folder_path: 包含图片和txt文件的文件夹路径
    """
    # 支持的图片格式
    image_extensions = ['*.jpg', '*.jpeg', '*.png', '*.bmp', '*.tiff']

    # 获取所有txt文件
    txt_files = glob.glob(os.path.join(folder_path, "*.txt"))

    if not txt_files:
        print(f"在文件夹 {folder_path} 中未找到txt文件")
        return

    processed_count = 0

    for txt_file in txt_files:
        # 获取文件名（不含扩展名）
        file_base = os.path.splitext(txt_file)[0]

        # 查找对应的图片文件
        image_file = None
        for ext in image_extensions:
            potential_files = glob.glob(file_base + ext)
            if potential_files:
                image_file = potential_files[0]
                break

        if not image_file:
            print(f"警告：未找到与 {txt_file} 对应的图片文件，跳过")
            continue

        try:
            # 读取图片尺寸
            with Image.open(image_file) as img:
                width, height = img.size

            # 读取原始坐标数据
            original_lines = []
            with open(txt_file, 'r', encoding='utf-8') as f:
                original_lines = f.readlines()

            normalized_lines = []

            for line_num, line in enumerate(original_lines, 1):
                line = line.strip()
                if not line:
                    normalized_lines.append("")  # 保留空行
                    continue

                try:
                    # 分割数据
                    parts = line.split()
                    if len(parts) != 9:  # label + 8个坐标值
                        print(f"警告：{txt_file} 第{line_num}行格式不正确，保留原内容")
                        normalized_lines.append(line)  # 保留格式不正确的行
                        continue

                    label = parts[0]
                    coordinates = list(map(float, parts[1:]))

                    # 归一化坐标
                    normalized_coords = []
                    for i in range(0, 8, 2):
                        x = coordinates[i] / width  # x坐标归一化
                        y = coordinates[i + 1] / height  # y坐标归一化
                        normalized_coords.extend([x, y])

                    # 构建归一化后的行
                    normalized_line = f"{label} " + " ".join(f"{coord:.6f}" for coord in normalized_coords)
                    normalized_lines.append(normalized_line)

                except ValueError as e:
                    print(f"错误：{txt_file} 第{line_num}行数据格式错误: {e}，保留原内容")
                    normalized_lines.append(line)  # 保留格式错误的行
                    continue

            # 将归一化后的内容写回原始文件
            with open(txt_file, 'w', encoding='utf-8') as f:
                f.write('\n'.join(normalized_lines))

            # 显示处理结果
            print(f"\n文件: {os.path.basename(txt_file)}")
            print(f"图片尺寸: {width} x {height}")
            print("已成功将归一化坐标写回原文件")
            print("归一化前后对比:")
            for i, (orig_line, norm_line) in enumerate(zip(original_lines, normalized_lines)):
                if orig_line.strip():  # 只显示非空行
                    print(f"行{i + 1}: {orig_line.strip()} -> {norm_line}")

            processed_count += 1

        except Exception as e:
            print(f"处理文件 {txt_file} 时出错: {e}")
            continue

    print(f"\n处理完成！共处理了 {processed_count} 个文件")


# 使用示例
if __name__ == "__main__":
    # 设置包含图片和txt文件的文件夹路径
    folder_path = r"C:\Users\28236\Desktop\output\output(1)\output(1) (2)"  # 替换为你的实际路径

    # 执行归一化并写回原文件
    normalize_coordinates_to_original(folder_path)