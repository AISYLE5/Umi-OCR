# =============================================
# =============== 图片处理连接器 ===============
# =============================================

import os
import sys

from .image_provider import copyImage, saveImage, openImage, PixmapProvider
from .screenshot_controller import ScreenshotController

from PySide2.QtCore import QObject, Slot, Signal, QUrl
from PySide2.QtGui import QPixmap


class ImageConnector(QObject):
    portalResult = Signal(str, str)
    screenshotReady = Signal(str, str)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.portalResult.connect(self._loadScreenshot)

    @Slot(result=bool)
    def usePortal(self):
        return sys.platform == "linux" and bool(os.getenv("WAYLAND_DISPLAY"))

    @Slot(float)
    def portalScreenshot(self, wait):
        import asyncio
        from threading import Thread

        def run():
            try:
                from ..platform.linux.screenshot import capture
                import time
                time.sleep(max(0, wait))
                uri = asyncio.run(capture())
            except Exception as exc:
                self.portalResult.emit("", str(exc))
                return
            self.portalResult.emit(uri, "")

        Thread(target=run, daemon=True).start()

    @Slot(str, str)
    def _loadScreenshot(self, uri, error):
        image_id = ""
        if uri:
            pixmap = QPixmap(QUrl(uri).toLocalFile())
            if pixmap.isNull():
                error = "Cannot load screenshot"
            else:
                image_id = PixmapProvider.addPixmap(pixmap)
        self.screenshotReady.emit(image_id, error)

    # 对所有屏幕截图。传入延时时间。返回截图列表
    @Slot(float, result="QVariant")
    def getScreenshot(self, wait):
        return ScreenshotController.getScreenshot(wait)

    # 对一张图片做裁切。传入原图imgID和裁切参数，返回裁切后的imgID或[Error]
    @Slot(str, int, int, int, int, result=str)
    def getClipImgID(self, imgID, x, y, w, h):
        return ScreenshotController.getClipImgID(imgID, x, y, w, h)

    # 获取当前剪贴板的内容，返回 {"type":"", "": ""}
    @Slot(result="QVariant")
    def getPaste(self):
        return ScreenshotController.getPaste()

    # 将图片写入剪贴板
    @Slot(str, result=str)
    def copyImage(self, path):
        return copyImage(path)

    # 用系统默认应用打开图片
    @Slot(str, result=str)
    def openImage(self, path):
        return openImage(path)

    # 将图片保存到本地
    @Slot(str, str, result=str)
    def saveImage(self, fromPath, toPath):
        return saveImage(fromPath, toPath)
