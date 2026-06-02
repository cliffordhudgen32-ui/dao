# PowerShell脚本来读取PPT文件内容
$pptxFile = 'c:\Users\lenov\Desktop\提高低压燃机余热锅炉鳍片管与集箱焊接一次合格率(1).pptx'

# 启动PowerPoint
$pptx = New-Object -ComObject PowerPoint.Application
$pptx.Visible = $false

try {
    # 打开PPT文件
    $presentation = $pptx.Presentations.Open($pptxFile)

    # 创建一个数组来存储所有幻灯片内容
    $allSlides = @()

    # 遍历每一页幻灯片
    for ($i = 1; $i -le $presentation.Slides.Count; $i++) {
        $slide = $presentation.Slides($i)

        # 创建幻灯片数据对象
        $slideData = @{
            slide_number = $i
            layout = $slide.Layout.Name
            content = @()
        }

        # 遍历幻灯片中的每个形状
        for ($j = 1; $j -le $slide.Shapes.Count; $j++) {
            $shape = $slide.Shapes($j)

            # 检查形状是否有文本框
            if ($shape.HasTextFrame) {
                $textFrame = $shape.TextFrame
                if ($textFrame.HasText) {
                    $text = $textFrame.TextRange.Text

                    # 只添加非空文本
                    if ($text.Trim() -ne "") {
                        $shapeData = @{
                            type = $shape.Type.ToString()
                            text = $text
                            position = @{
                                left = $shape.Left
                                top = $shape.Top
                                width = $shape.Width
                                height = $shape.Height
                            }
                        }

                        $slideData.content += $shapeData
                    }
                }
            }
        }

        $allSlides += $slideData
    }

    # 创建结果对象
    $result = @{
        total_slides = $presentation.Slides.Count
        slide_width = $presentation.PageSetup.SlideWidth
        slide_height = $presentation.PageSetup.SlideHeight
        slides = $allSlides
    }

    # 关闭PPT
    $presentation.Close()
    $pptx.Quit()

    # 将结果转换为JSON并输出
    $result | ConvertTo-Json -Depth 10

} catch {
    # 如果出错，关闭PowerPoint
    $pptx.Quit()
    Write-Error "读取PPT文件时出错: $_"
}