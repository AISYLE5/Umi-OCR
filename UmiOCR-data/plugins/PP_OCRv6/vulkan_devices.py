"""仅在 Linux 推理环境中加载 Vulkan，驱动异常不影响界面进程。"""
import json
import os
import sys
from dataclasses import dataclass
from pathlib import Path

import vulkan as vk


KINDS = {
    vk.VK_PHYSICAL_DEVICE_TYPE_DISCRETE_GPU: "独立显卡",
    vk.VK_PHYSICAL_DEVICE_TYPE_INTEGRATED_GPU: "集成显卡",
    vk.VK_PHYSICAL_DEVICE_TYPE_VIRTUAL_GPU: "虚拟显卡",
    vk.VK_PHYSICAL_DEVICE_TYPE_CPU: "软件渲染",
}
PHYSICAL_TYPES = (vk.VK_PHYSICAL_DEVICE_TYPE_DISCRETE_GPU,
                  vk.VK_PHYSICAL_DEVICE_TYPE_INTEGRATED_GPU)


@dataclass(frozen=True)
class Adapter:
    name: str
    device_type: int
    model: str
    uuid: str
    pci: str

    @property
    def kind(self):
        return KINDS.get(self.device_type, "其他设备")

    @property
    def key(self):
        # Mesa 软件设备的 UUID 包含驱动版本，升级后仍按渲染器名称匹配。
        identity = self.name.split(" (")[0] if self.device_type == vk.VK_PHYSICAL_DEVICE_TYPE_CPU else self.uuid
        return f"gpu:webgpu:{self.model}:{identity}"


def enumerate_adapters():
    app = vk.VkApplicationInfo(apiVersion=vk.VK_MAKE_VERSION(1, 1, 0))
    instance = vk.vkCreateInstance(vk.VkInstanceCreateInfo(pApplicationInfo=app), None)
    devices = []
    try:
        for handle in vk.vkEnumeratePhysicalDevices(instance):
            if not any(q.queueFlags & vk.VK_QUEUE_COMPUTE_BIT
                       for q in vk.vkGetPhysicalDeviceQueueFamilyProperties(handle)):
                continue
            has_pci = any(e.extensionName == "VK_EXT_pci_bus_info"
                          for e in vk.vkEnumerateDeviceExtensionProperties(handle, None))
            pci = vk.VkPhysicalDevicePCIBusInfoPropertiesEXT() if has_pci else None
            ids = vk.VkPhysicalDeviceIDProperties(pNext=pci)
            info = vk.VkPhysicalDeviceProperties2(pNext=ids)
            vk.vkGetPhysicalDeviceProperties2(handle, info)
            p = info.properties
            address = (f"{pci.pciDomain:04x}_{pci.pciBus:02x}_{pci.pciDevice:02x}_{pci.pciFunction:x}"
                       if has_pci else "")
            devices.append(Adapter(
                vk.ffi.string(p.deviceName).decode("utf-8", errors="replace"),
                p.deviceType,
                f"{p.vendorID:x}:{p.deviceID:x}", bytes(ids.deviceUUID).hex(), address,
            ))
    finally:
        vk.vkDestroyInstance(instance, None)
    return devices


def options():
    devices = enumerate_adapters()
    rows = {}
    for d in devices:
        suffix = ""
        if sum(other.name == d.name for other in devices) > 1:
            suffix = " · " + (d.pci or d.uuid[:8])
        rows[d.key] = f"WebGPU · {d.kind} · {d.name}{suffix}"
    return list(rows.items())


def physical_keys(devices):
    return [d.key for kind in PHYSICAL_TYPES for d in devices if d.device_type == kind]


def select_adapter(key, *, automatic=False):
    # Dawn 的 adapterIndex 与 Vulkan 枚举顺序并不等价。先在本进程内
    # 只暴露指定设备，核对身份后再让两个 WebGPU 会话使用索引 0。
    devices = enumerate_adapters()
    matches = [d for d in devices if d.key == key]
    if len(matches) != 1:
        raise RuntimeError("所选 Vulkan 设备不存在或无法唯一识别")
    target = matches[0]
    if automatic and target.device_type not in PHYSICAL_TYPES:
        raise RuntimeError("自动选择只允许独立显卡和集成显卡")
    if len(devices) > 1:
        layers = Path(__file__).parent / "engine/vulkan-layers"
        if layers.is_dir():
            os.environ["VK_ADD_IMPLICIT_LAYER_PATH"] = str(layers)
        if sum(d.model == target.model for d in devices) == 1:
            os.environ["MESA_VK_DEVICE_SELECT"] = target.model + "!"
        elif target.pci:
            os.environ.pop("MESA_VK_DEVICE_SELECT", None)
            os.environ["DRI_PRIME"] = "pci-" + target.pci + "!"
        else:
            raise RuntimeError("同型号设备缺少 PCI 地址，无法单独选择")
        os.environ["MESA_VK_DEVICE_SELECT_FORCE_DEFAULT_DEVICE"] = "1"
        if enumerate_adapters() != [target]:
            raise RuntimeError("无法确认所选 Vulkan 设备，请检查 Mesa 设备选择层")
    return target


if __name__ == "__main__":
    print(json.dumps(physical_keys(enumerate_adapters()) if "--auto" in sys.argv else options()))
