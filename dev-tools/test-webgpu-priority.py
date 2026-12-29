"""在 Linux OCR 运行环境中模拟混合显卡和驱动故障。"""

import sys
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "UmiOCR-data/plugins"))
from PP_OCRv6 import Api, vulkan_devices as vkdev


class PriorityTest(unittest.TestCase):
    def test_order(self):
        # Vulkan 的类型值依次为 CPU、集成、虚拟、独立、其他、独立。
        devices = [vkdev.Adapter(str(i), kind, str(i), str(i), "")
                   for i, kind in enumerate((4, 1, 3, 2, 0, 2))]
        self.assertEqual(vkdev.physical_keys(devices), [devices[i].key for i in (3, 5, 1)])
        for i in (0, 2, 4):
            with patch.object(vkdev, "enumerate_adapters", return_value=[devices[i]]):
                with self.assertRaises(RuntimeError):
                    vkdev.select_adapter(devices[i].key, automatic=True)
                self.assertEqual(vkdev.select_adapter(devices[i].key), devices[i])

    @patch("PP_OCRv6.prepare", return_value={})
    @patch("PP_OCRv6.probe_webgpu", return_value=["discrete", "integrated"])
    def test_retry(self, probe, prepare):
        api = Api({"device": "gpu:webgpu"})
        for init_codes, infer_codes, order in (
            ([100], [100], ["discrete"]),
            ([901, 100], [100], ["discrete", "integrated"]),
            ([100, 100, 100], [902, 902, 100], ["discrete", "integrated", "cpu"]),
            ([901, 901, 100], [100], ["discrete", "integrated", "cpu"]),
        ):
            with patch.object(api, "_launch", side_effect=[{"code": c} for c in init_codes]) as launch, \
                 patch.object(api, "_exchange", side_effect=[{"code": c} for c in infer_codes]) as infer:
                self.assertEqual(api.start({}), "")
                self.assertEqual(api.runBytes(b"image")["code"], 100)
                self.assertEqual([c.args[0].get("adapter", "cpu") for c in launch.call_args_list], order)
                self.assertEqual(len(set(c.args for c in infer.call_args_list)), 1)
                self.assertEqual(api.options["device"], "gpu:webgpu")


if __name__ == "__main__":
    unittest.main()
