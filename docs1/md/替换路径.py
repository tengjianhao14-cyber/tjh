import os
import re
import glob


def replace_image_paths(file_path):
    # 读取文件内容
    with open(file_path, 'r', encoding='utf-8') as f:
        content = f.read()

    # 正则表达式替换图片路径
    # 匹配格式：![](images/文件名.jpg)
    # 替换为：http://192.168.1.245:5000/images?img=文件名.jpg
    new_content = re.sub(
        r'!\[\]\(images/(.+?\.jpg)\)',
        r'(image) http://192.168.1.245:5000//RagService/image?img=\1 (image)',
        content
    )

    # 保存修改后的文件
    with open(file_path, 'w', encoding='utf-8') as f:
        f.write(new_content)
    print(f"已处理: {file_path}")


# 批量处理当前目录下所有.md文件
if __name__ == '__main__':
    md_files = glob.glob('*.md')  # 获取所有md文件
    for file in md_files:
        replace_image_paths(file)

    print(f"批量处理完成! 共处理 {len(md_files)} 个文件")
