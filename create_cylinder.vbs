Dim swApp, Part, boolstatus, longstatus, myFeature

Set swApp = CreateObject("SldWorks.Application")
swApp.Visible = True

' Create new part using a template
Dim templatePath
templatePath = "C:\ProgramData\SOLIDWORKS\SOLIDWORKS 2022\templates\gb_part.prtdot"

Set Part = swApp.NewDocument(templatePath, 0, 0, 0)
If Part Is Nothing Then
    MsgBox "Failed to create part from template"
    WScript.Quit
End If

' Select Front Plane
boolstatus = Part.Extension.SelectByID2("Front Plane", "PLANE", 0, 0, 0, False, 0, Nothing, 0)
If Not boolstatus Then
    MsgBox "Failed to select Front Plane"
End If

' Start sketch
Part.SketchManager.InsertSketch True

' Draw circle: center (0,0,0), point on circle (50,0,0) => radius 50
Part.SketchManager.CreateCircle 0, 0, 0, 50, 0, 0

' Exit sketch
Part.SketchManager.InsertSketch True

' Clear and re-select the circle
Part.ClearSelection2 True
boolstatus = Part.Extension.SelectByID2("Arc1", "SKETCHSEGMENT", 0, 0, 0, True, 0, Nothing, 0)

' Extrude 100mm
Set myFeature = Part.FeatureManager.FeatureExtrusion2(True, False, False, 0, 0, 100, 0, 0, False, False, False, 0, 0, False, False, False, 0, 0, False, False, False, False, False, 0, 0, False)

If myFeature Is Nothing Then
    MsgBox "Extrusion failed"
Else
    Part.ViewZoomtofit2
    MsgBox "Done! Cylinder R=50 H=100"
End If
