# =============================================
# =============== 插件管理连接器 ===============
# =============================================

from threading import Thread

from PySide2.QtCore import QObject, Slot, Signal

from .plugins_controller import PluginsController


# 插件连接器
class PluginsConnector(QObject):
    progress = Signal(str, arguments=["message"])
    prepared = Signal(str, arguments=["errorMessage"])

    @Slot(str, result="QVariantMap")
    def installedModels(self, key):
        return PluginsController.pluginsDict["ocr"][key]["installed"]()

    @Slot(str, str, str, result=str)
    def uninstallModel(self, key, task, size):
        try:
            PluginsController.pluginsDict["ocr"][key]["uninstall"](task, size)
        except Exception as exc:
            return str(exc) or type(exc).__name__
        return ""

    @Slot(str, "QVariantMap")
    def prepareOcr(self, key, options):
        prepare = PluginsController.pluginsDict["ocr"][key]["prepare"]

        def run():
            try:
                prepare(options, self.progress.emit)
            except Exception as exc:
                self.prepared.emit(str(exc) or type(exc).__name__)
            else:
                self.prepared.emit("")

        Thread(target=run, daemon=True).start()

    # 初始化插件，返回字典：
    # {"options": ["ocr":{"key":成功加载的插件的配置}], "errors": {"key": "失败信息"} }
    @Slot(result="QVariant")
    def init(self):
        return PluginsController.init()
