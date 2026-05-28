import arcpy

class ToolName:
    def __init__(self):
        self.label = "ToolName"
        self.description = "This tool makes ...."
        self.aprx = arcpy.mp.ArcGISProject("CURRENT")
        self.input_1 = arcpy.GetParameterAsText(0)
        self.input_2 = arcpy.GetParameterAsText(1)

    def func(self):
        pass

    def main(self):
        try:
            self.func()
            arcpy.AddMessage('Text.')
        except Exception as e:
            arcpy.AddError(e)
            return

if __name__ == "__main__":
    project = ToolName()
    project.main()