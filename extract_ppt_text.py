import zipfile
import xml.etree.ElementTree as ET
import json
import os

def extract_text_from_pptx(file_path):
    """从PPTX文件中提取文本内容"""
    try:
        # PPTX文件是一个ZIP文件
        with zipfile.ZipFile(file_path, 'r') as pptx_zip:
            # 获取所有幻灯片文件
            slide_files = [f for f in pptx_zip.namelist() if f.startswith('ppt/slides/slide') and f.endswith('.xml')]

            slides_content = []

            for slide_file in sorted(slide_files):
                # 读取幻灯片XML文件
                with pptx_zip.open(slide_file) as f:
                    xml_content = f.read()

                # 解析XML
                root = ET.fromstring(xml_content)

                # 提取所有文本内容
                texts = []
                for elem in root.iter():
                    if elem.text and elem.text.strip():
                        texts.append(elem.text.strip())

                # 创建幻灯片数据
                slide_number = int(slide_file.replace('ppt/slides/slide', '').replace('.xml', ''))
                slide_data = {
                    'slide_number': slide_number,
                    'content': texts
                }

                slides_content.append(slide_data)

            # 按幻灯片编号排序
            slides_content.sort(key=lambda x: x['slide_number'])

            return {
                'total_slides': len(slides_content),
                'slides': slides_content
            }

    except Exception as e:
        print(f"读取PPTX文件时出错: {e}")
        return None

if __name__ == "__main__":
    pptx_file = r'c:\Users\lenov\Desktop\提高低压燃机余热锅炉鳍片管与集箱焊接一次合格率(1).pptx'

    print(f"正在读取PPT文件: {pptx_file}")

    content = extract_text_from_pptx(pptx_file)

    if content:
        # 保存为JSON文件
        with open('ppt_content.json', 'w', encoding='utf-8') as f:
            json.dump(content, f, ensure_ascii=False, indent=2)

        print(f"成功读取PPT文件")
        print(f"总页数: {content['total_slides']}")
        print(f"内容已保存到 ppt_content.json")

        # 打印前几页的内容预览
        for slide in content['slides'][:5]:
            print(f"\n--- 第{slide['slide_number']}页 ---")
            # 只显示前5个文本元素
            for i, text in enumerate(slide['content'][:5]):
                text_preview = text[:100] + "..." if len(text) > 100 else text
                print(f"  {i+1}. {text_preview}")
    else:
        print("无法读取PPT文件")