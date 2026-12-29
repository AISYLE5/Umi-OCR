"""Wayland 下由桌面门户负责授权和选区。"""

import asyncio
import os
from uuid import uuid4

from dbus_next import Variant
from dbus_next.aio import MessageBus


async def capture():
    bus = await MessageBus().connect()
    try:
        service = "org.freedesktop.portal.Desktop"
        path = "/org/freedesktop/portal/desktop"
        # GNOME 门户还暴露 power-saver-enabled 等属性，dbus-next 无法
        # 解析带连字符的成员名。只声明截图所需的方法，避免解析无关接口。
        desktop = bus.get_proxy_object(service, path, """
            <node><interface name="org.freedesktop.portal.Screenshot">
                <method name="Screenshot">
                    <arg type="s" direction="in"/>
                    <arg type="a{sv}" direction="in"/>
                    <arg type="o" direction="out"/>
                </method>
            </interface></node>""")
        portal = desktop.get_interface("org.freedesktop.portal.Screenshot")
        token = "umi" + uuid4().hex
        sender = bus.unique_name[1:].replace(".", "_")
        request_path = f"{path}/request/{sender}/{token}"
        # 先监听 Response，避免错过快速返回的结果。
        request = bus.get_proxy_object(service, request_path, """
            <node><interface name="org.freedesktop.portal.Request">
                <signal name="Response"><arg type="u"/><arg type="a{sv}"/></signal>
            </interface></node>""").get_interface("org.freedesktop.portal.Request")
        result = asyncio.get_running_loop().create_future()

        def respond(code, data):
            if result.done():
                return
            # GNOME 的交互截图按 Esc 后会返回 2 和空结果，而非标准取消码 1。
            gnome = "GNOME" in os.getenv("XDG_CURRENT_DESKTOP", "").upper().split(":")
            if code == 0:
                if "uri" not in data:
                    result.set_exception(RuntimeError("Missing screenshot URI"))
                    return
                result.set_result(data["uri"].value)
            elif code == 1 or (code == 2 and gnome and not data):
                result.set_result("")
            else:
                result.set_exception(RuntimeError(f"Screenshot portal failed ({code})"))

        request.on_response(respond)
        handle = await portal.call_screenshot("", {
            "handle_token": Variant("s", token),
            "interactive": Variant("b", True),
        })
        if handle != request_path:
            raise RuntimeError("Unsupported screenshot portal handle")
        try:
            return await asyncio.wait_for(result, timeout=180)
        except asyncio.TimeoutError:
            raise RuntimeError("Screenshot portal timed out") from None
    finally:
        bus.disconnect()
