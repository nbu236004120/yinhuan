import os
import random
import shutil


def move_matched_files_from_single_folder(source_folder, dest_folder, num=75):
    """
    从同一个源文件夹随机移动指定数量的同名jpg和txt文件对到目标文件夹
    :param source_folder: 存放jpg和txt文件的源文件夹
    :param dest_folder: 目标文件夹
    :param num: 需要移动的文件对数量
    """
    # 创建目标文件夹
    os.makedirs(dest_folder, exist_ok=True)

    # 获取源文件夹中所有文件列表
    all_files = os.listdir(source_folder)

    # 分别筛选出jpg和txt文件（不包含路径，只含文件名）
    jpg_files = {os.path.splitext(f)[0] for f in all_files if f.lower().endswith('.jpg')}
    txt_files = {os.path.splitext(f)[0] for f in all_files if f.lower().endswith('.txt')}

    # 获取共同的文件名（不含扩展名）
    common_files = list(jpg_files & txt_files)

    # 检查可用文件对数量
    if not common_files:
        raise ValueError("在源文件夹中没有找到同名的jpg和txt文件对。")
    if len(common_files) < num:
        print(f"警告：仅有 {len(common_files)} 对文件可用，将移动全部文件")
        num = len(common_files)

    # 随机选择文件
    selected = random.sample(common_files, num)

    # 移动文件
    for base_name in selected:
        # 构建完整文件路径
        jpg_path = os.path.join(source_folder, base_name + ".jpg")
        txt_path = os.path.join(source_folder, base_name + ".txt")

        # 执行移动操作
        try:
            shutil.move(jpg_path, os.path.join(dest_folder, os.path.basename(jpg_path)))
            shutil.move(txt_path, os.path.join(dest_folder, os.path.basename(txt_path)))
            print(f"成功移动: {base_name}")
        except Exception as e:
            print(f"移动文件 {base_name} 时出错: {str(e)}")
    print(f"\n操作完成！成功移动 {num} 对文件到 {dest_folder}")


# 使用示例
if __name__ == "__main__":
    SOURCE_FOLDER = r"C:\Users\28236\Desktop\output\output(1)\output(1) (2)"  # 替换为你的实际路径（jpg和txt都在这里）
    DESTINATION_FOLDER = r"C:\Users\28236\Desktop\yinhuanshibie\yihuanshibie\newdata"  # 替换为你的实际目标路径

    move_matched_files_from_single_folder(SOURCE_FOLDER, DESTINATION_FOLDER, num=57)