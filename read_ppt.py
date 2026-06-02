from pptx import Presentation
from pptx.util import Inches, Pt
import json

def read_pptx(file_path):
    """读取PPT文件内容"""
    prs = Presentation(file_path)

    slides_content = []

    for i, slide in enumerate(prs.slides):
        slide_data = {
            'slide_number': i + 1,
            'layout': slide.slide_layout.name if slide.slide_layout else 'Unknown',
            'content': []
        }

        for shape in slide.shapes:
            if hasattr(shape, "text") and shape.text.strip():
                shape_data = {
                    'type': shape.shape_type,
                    'text': shape.text,
                    'position': {
                        'left': shape.left,
                        'top': shape.top,
                        'width': shape.width,
                        'height': shape.height
                    }
                }

                # 如果是文本框，获取字体信息
                if shape.has_text_frame:
                    for paragraph in shape.text_frame.paragraphs:
                        for run in paragraph.runs:
                            if run.font.size:
                                shape_data['font_size'] = run.font.size
                            if run.font.bold:
                                shape_data['font_bold'] = run.font.bold
                            if run.font.color and run.font.color.rgb:
                                shape_data['font_color'] = str(run.font.color.rgb)

                slide_data['content'].append(shape_data)

        slides_content.append(slide_data)

    return {
        'total_slides': len(prs.slides),
        'slide_width': prs.slide_width,
        'slide_height': prs.slide_height,
        'slides': slides_content
    }

if __name__ == "__main__":
    pptx_file = r'c:\Users\lenov\Desktop\提高低压燃机余热锅炉鳍片管与集箱焊接一次合格率(1).pptx'

    try:
        content = read_pptx(pptx_file)

        # 保存为JSON文件
        with open('ppt_content.json', 'w', encoding='utf-8') as f:
            json.dump(content, f, ensure_ascii=False, indent=2)

        print(f"成功读取PPT文件")
        print(f"总页数: {content['total_slides']}")
        print(f"幻灯片尺寸: {content['slide_width']} x {content['slide_height']}")
        print(f"内容已保存到 ppt_content.json")

        # 打印前几页的内容预览
        for slide in content['slides'][:3]:
            print(f"\n--- 第{slide['slide_number']}页 ---")
            print(f"布局: {slide['layout']}")
            for item in slide['content'][:3]:  # 只显示前3个元素
                text_preview = item['text'][:100] + "..." if len(item['text']) > 100 else item['text']
                print(f"  - {text_preview}")

    except Exception as e:
        print(f"读取PPT文件时出错: {e}")