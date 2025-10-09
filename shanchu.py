import os
import glob
import stat  # 新增：用于修改文件权限


def force_delete_file(file_path):
    """
    强制删除文件，尝试在权限不足时修改文件属性
    """
    try:
        # 首先尝试正常删除
        os.remove(file_path)
        return True
    except PermissionError:
        try:
            # 如果权限不足，尝试修改文件权限为可写然后删除
            os.chmod(file_path, stat.S_IWRITE)  # 设置可写权限
            os.remove(file_path)
            return True
        except Exception as e:
            print(f"强制删除失败 {file_path}: {e}")
            return False
    except Exception as e:
        print(f"删除失败 {file_path}: {e}")
        return False


def validate_and_clean_coordinates(folder_path, dry_run=True, force_delete=False):
    """
    检验文件夹下所有txt文件中坐标值是否都在[0,1]范围内，并删除不符合要求的文件和对应的jpg

    Args:
        folder_path: 包含txt和jpg文件的文件夹路径
        dry_run: 默认为True，只显示将要删除的文件而不实际删除
        force_delete: 是否启用强制删除模式
    """
    # 获取所有txt文件
    txt_files = glob.glob(os.path.join(folder_path, "*.txt"))

    if not txt_files:
        print(f"在文件夹 {folder_path} 中未找到txt文件")
        return

    invalid_files = []  # 记录需要删除的文件（不含扩展名）
    total_valid_files = 0
    total_lines_checked = 0
    total_invalid_coords = 0

    print(f"开始检验 {len(txt_files)} 个txt文件的坐标范围...")
    if force_delete:
        print("⚠️  强制删除模式已启用")
    print("=" * 60)

    # 第一阶段：检验坐标有效性
    for txt_file in txt_files:
        file_has_invalid_coord = False
        file_base_name = os.path.splitext(os.path.basename(txt_file))[0]  # 不含扩展名的文件名

        try:
            with open(txt_file, 'r', encoding='utf-8') as f:
                lines = f.readlines()

            for line_num, line in enumerate(lines, 1):
                line = line.strip()
                if not line:
                    continue

                total_lines_checked += 1

                try:
                    parts = line.split()
                    if len(parts) < 2:  # 至少需要label + 1个坐标值
                        continue

                    # 检查每个坐标值（从第二个元素开始）
                    for i, coord_str in enumerate(parts[1:], 1):
                        try:
                            coord = float(coord_str)
                            if coord < 0 or coord > 1:
                                if dry_run:
                                    print(f"❌ {os.path.basename(txt_file)} 第{line_num}行: "
                                          f"第{i}个坐标 {coord} 超出范围[0,1]")
                                file_has_invalid_coord = True
                                total_invalid_coords += 1
                        except ValueError:
                            if dry_run:
                                print(f"❌ {os.path.basename(txt_file)} 第{line_num}行: "
                                      f"第{i}个值 '{coord_str}' 不是有效数字")
                            file_has_invalid_coord = True

                except Exception as e:
                    if dry_run:
                        print(f"❌ {os.path.basename(txt_file)} 第{line_num}行: 处理错误 - {e}")
                    file_has_invalid_coord = True

            if file_has_invalid_coord:
                invalid_files.append(file_base_name)
                if dry_run:
                    print(f"❌ {os.path.basename(txt_file)}: 包含无效坐标，将被删除")
            else:
                total_valid_files += 1
                if dry_run:
                    print(f"✅ {os.path.basename(txt_file)}: 所有坐标有效")

        except Exception as e:
            if dry_run:
                print(f"处理文件 {os.path.basename(txt_file)} 时出错: {e}")
            invalid_files.append(file_base_name)  # 无法读取的文件也标记为无效
            continue

    # 第二阶段：删除无效文件
    deletion_count = 0

    if dry_run:
        print("\n" + "=" * 60)
        print("模拟删除模式结果：")
        print(f"找到 {len(invalid_files)} 个需要删除的文件对")
        print(f"有效文件数量: {total_valid_files}")
        print(f"检查总行数: {total_lines_checked}")
        print(f"无效坐标数: {total_invalid_coords}")

        if invalid_files:
            print("\n以下文件将被删除：")
            for file_base in invalid_files:
                print(f"  - {file_base}.txt 和 {file_base}.jpg")
            print("\n请确认无误后，将参数 dry_run=False 以实际执行删除操作")
        else:
            print("🎉 没有需要删除的文件")

        return

    # 实际执行删除操作
    print(f"\n开始删除 {len(invalid_files)} 个无效文件对...")

    for file_base in invalid_files:
        txt_file = os.path.join(folder_path, file_base + ".txt")
        jpg_file = os.path.join(folder_path, file_base + ".jpg")

        # 检查并删除txt文件
        if os.path.exists(txt_file):
            if force_delete:
                # 使用强制删除模式
                if force_delete_file(txt_file):
                    print(f"已强制删除: {file_base}.txt")
                    deletion_count += 1
            else:
                # 使用正常删除模式
                try:
                    os.remove(txt_file)
                    print(f"已删除: {file_base}.txt")
                    deletion_count += 1
                except Exception as e:
                    print(f"删除文件 {file_base}.txt 时出错: {e}")

        # 检查并删除jpg文件
        if os.path.exists(jpg_file):
            if force_delete:
                # 使用强制删除模式
                if force_delete_file(jpg_file):
                    print(f"已强制删除: {file_base}.jpg")
                    deletion_count += 1
            else:
                # 使用正常删除模式
                try:
                    os.remove(jpg_file)
                    print(f"已删除: {file_base}.jpg")
                    deletion_count += 1
                except Exception as e:
                    print(f"删除文件 {file_base}.jpg 时出错: {e}")

    print("\n" + "=" * 60)
    print("删除操作完成！")
    print(f"成功删除 {deletion_count} 个文件")
    print(f"保留的有效文件对: {total_valid_files}")


# 使用示例
if __name__ == "__main__":
    # 设置包含txt和jpg文件的文件夹路径
    folder_path = r"C:\Users\28236\Desktop\output\output(1)\output(1) (2)"  # 替换为你的实际路径

    # 首先运行模拟模式（查看哪些文件将被删除）
    print("=== 模拟删除模式（不会实际删除文件）===")
    validate_and_clean_coordinates(folder_path, dry_run=True, force_delete=False)

    # 确认无误后，取消下面的注释来实际执行强制删除操作
    print("\n=== 实际执行强制删除 ===")
    validate_and_clean_coordinates(folder_path, dry_run=False, force_delete=True)