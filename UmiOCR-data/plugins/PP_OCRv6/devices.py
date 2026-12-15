"""DirectML 的 device_id 与 DXGI EnumAdapters 的索引一致。"""
import ctypes as ct
from uuid import UUID


class AdapterDesc(ct.Structure):
    _fields_ = [
        ("name", ct.c_wchar * 128),
        ("vendor", ct.c_uint32), ("device", ct.c_uint32),
        ("subsystem", ct.c_uint32), ("revision", ct.c_uint32),
        ("video_memory", ct.c_size_t), ("system_memory", ct.c_size_t),
        ("shared_memory", ct.c_size_t), ("luid", ct.c_int64),
    ]


def call(obj, index, *args):
    table = ct.cast(obj, ct.POINTER(ct.POINTER(ct.c_void_p))).contents
    method = ct.WINFUNCTYPE(ct.c_long, ct.c_void_p, *map(type, args))
    return method(table[index])(obj, *args)


def gpu_options():
    # IDXGIFactory::EnumAdapters(7), IDXGIAdapter::GetDesc(8), IUnknown::Release(2)
    factory = ct.c_void_p()
    iid = UUID("7b7166ec-21c7-44ae-b21a-c9ae321ae369").bytes_le
    try:
        dxgi = ct.WinDLL("dxgi.dll")
        if dxgi.CreateDXGIFactory(iid, ct.byref(factory)) != 0:
            return {}
    except (AttributeError, OSError):
        return {}
    devices = {}
    try:
        adapter = ct.c_void_p()
        index = 0
        while call(factory, 7, ct.c_uint(index), ct.pointer(adapter)) == 0:
            try:
                desc = AdapterDesc()
                if call(adapter, 8, ct.pointer(desc)) == 0 and desc.vendor != 0x1414:
                    # 虚拟显示器可能重复报告同一块显卡。
                    key = f"gpu:{desc.vendor}:{desc.device}:{desc.subsystem}"
                    devices.setdefault(key, (index, desc.name))
                index += 1
            finally:
                call(adapter, 2)
    finally:
        call(factory, 2)
    return devices
