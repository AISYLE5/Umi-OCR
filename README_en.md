<p align="left">
    <a href="README.md">
        中文
    </a>
    <span> • </span>
    <span>
        <b>English</b>
    </span>
    <span> • </span>
    <a href="README_ja.md">
        日本語
    </a>
</p>

<p align="center">
  <a href="https://github.com/AISYLE5/Umi-OCR">
    <img width="200" height="128" src="https://tupian.li/images/2022/10/27/icon---256.png" alt="Umi-OCR">
  </a>
</p>

<h1 align="center">Umi-OCR · PP-OCRv6 Text Recognition Tool</h1>

<p align="center">
  <a href="https://github.com/AISYLE5/Umi-OCR/releases">
    <img src="https://img.shields.io/badge/PP--OCRv6-Windows_%7C_Linux-blue?style=flat-square" alt="PP-OCRv6 Windows / Linux">
  </a>
  <a href="LICENSE">
    <img src="https://img.shields.io/github/license/AISYLE5/Umi-OCR?style=flat-square" alt="LICENSE">
  </a>

  <a href="https://hosted.weblate.org/engage/umi-ocr/">
    <img src="https://hosted.weblate.org/widget/umi-ocr/svg-badge.svg" alt="Translation status">
  </a>
</p>

<div align="center">
  <h3>
    <a href="#table-of-contents">
      Usage
    </a>
    <span> • </span>
    <a href="#download-releases">
      Download
    </a>
    <span> • </span>
    <a href="CHANGE_LOG.md">
      Changelog
    </a>
    <span> • </span>
    <a href="docs/models.md">
      Models & GPU (Chinese)
    </a>
    <span> • </span>
    <a href="https://github.com/AISYLE5/Umi-OCR/issues">Report an issue</a>
  </h3>
</div>
<br>

<div align="center">
  <strong>Free, open-source, batch offline OCR software</strong><br>
  <sub>Windows x64 · CPU / DirectML GPU　|　Linux x86_64 · CPU / WebGPU</sub>
</div>

This project is based on [Umi-OCR v2.1.5](https://github.com/hiroi-sora/Umi-OCR) and runs PP-OCRv6 locally with ONNX Runtime. **The current version is v3.1.0.**

- Screenshot, batch image and scanned document recognition share one set of recognition settings, and can also be invoked from the command line and HTTP API.
- Text detection and text recognition each come in three tiers — Tiny, Small and Medium — which can be combined freely. Once the models are installed, they work offline.
- CPU is used by default, with optional GPU acceleration. Screenshot notifications show the device used and the elapsed time.

<p align="center"><img src="https://tupian.li/images/2023/11/19/65599097ab5f4.png" alt="1-标题-1.png" style="width: 80%;"></p>

![1-标题-2.png](https://tupian.li/images/2023/11/19/6559909fdeeba.png)

## Table of Contents

- [Download Releases](#download-releases) · [Windows](docs/Windows.md) · [Linux](docs/Linux.md)
- [Getting Started](#getting-started)
- [Installing, uninstalling and configuring models and GPU](docs/models.md)
- [Screenshot OCR](#screenshot-ocr)
  - [Layout analysis](#text-post-processing) - recognizes different layouts and outputs text in the correct order
- [Batch OCR](#batch-ocr)
  - [Ignore Regions](#ignore-regions) - exclude text at screenshot watermarks
- [QR Codes](#qr-codes) supports scanning codes or generating QR code images
- [Document OCR](#document-ocr) extracts text from scanned PDFs, or converts them into searchable dual-layer PDFs
- [Global Settings](#global-settings)
- [Command-line Usage](docs/README_CLI.md)
- [HTTP API](docs/http/README.md)
- [Build the Project (Windows / Linux)](#build-the-project)

## Download Releases

| Platform | v3.1.0 portable package | Installation and usage |
| --- | --- | --- |
| Windows x64 | [Download ZIP](https://github.com/AISYLE5/Umi-OCR/releases/download/v3.1.0/Umi-OCR_v3.1.0_win_x64.zip) | [Windows guide](docs/Windows.md) |
| Linux x86_64 | [Download tar.gz](https://github.com/AISYLE5/Umi-OCR/releases/download/v3.1.0/Umi-OCR_v3.1.0_linux_x64.tar.gz) | [Linux guide](docs/Linux.md) |

Both portable packages include the runtime environment and OCR engine; models are downloaded on demand. GitHub's Source code archives contain source code only. Developers should refer to [Build the Project](#build-the-project).

## Getting Started

1. Extract the portable package completely into a new writable directory. On Windows, run `Umi-OCR.exe`; on Linux, run `./Umi-OCR.sh` in the root directory.
2. On first launch, choose a PP-OCRv6 detection model and a recognition model in the setup window, then click "Download and Enable". You can also choose "Not Now" and install them later under "Global Settings → Text Recognition".
3. Open "Screenshot OCR" to recognize text. On Wayland, select a region in the system screenshot interface and confirm.
4. CPU is used by default. For GPU acceleration, configure [Windows DirectML](docs/Windows.md#directml-推理) or [Linux WebGPU](docs/Linux.md#webgpu-推理) under "Global Settings → Text Recognition → Inference Device".

For details, see [Model sizes](docs/models.md#选择模型) and [Device fallback notes](docs/models.md#推理设备).

## Interface Language

Umi-OCR supports multiple interface languages. When you open the software for the first time, it automatically switches the language according to your computer's system settings.

To switch the language manually, refer to the figure below: `Global Settings` → `Language`.

<p align="center"><img src="https://tupian.li/images/2023/11/19/65599c3f9e600.png" alt="1-标题-1.png" style="width: 80%;"></p>

## Tabs

Umi-OCR v2 is made up of a series of flexible and handy **tabs**. You can open the tabs you need according to your preferences.

At the top-left of the tab bar you can toggle **always on top**. At the top-right you can **lock tabs** to prevent accidentally closing them during daily use.

### Screenshot OCR

<p align="center"><img src="https://tupian.li/images/2023/11/19/65599097aba8e.png" alt="2-截图-1.png" style="width: 80%;"></p>

**Screenshot OCR**: once this page is open, you can bring up a screenshot with a hotkey and recognize the text in the image.
- In the image preview pane on the left, you can select and copy text with the mouse directly.
- In the recognition history pane on the right, you can edit text and select multiple records to copy.
- You can also copy an image from elsewhere and paste it into Umi-OCR for recognition.
- Upstream discussion: [Formula recognition](https://github.com/hiroi-sora/Umi-OCR/issues/254)

#### Text Post-Processing

<p align="center"><img src="https://tupian.li/images/2023/11/19/6559909f3e378.png" alt="2-截图-2.png" style="width: 80%;"></p>

**OCR Text Post-Processing - Layout Analysis**: organizes the layout and order of OCR results so that the text is easier to read and use. Preset schemes:
- `Multi-column - Natural paragraph wrapping`: suitable for most situations; automatically detects multi-column layouts and wraps lines by natural-paragraph rules.
- `Multi-column - Always wrap`: puts every phrase on a new line.
- `Multi-column - No wrapping`: forces all phrases into a single line.
- `Single-column - Natural paragraph wrapping` / `Always wrap` / `No wrapping`: similar to the above, but does not distinguish multi-column layouts.
- `Single-column - Retain indentation`: suitable for screenshots of code; keeps leading indentation and spaces within lines.
- `No processing`: the raw output of the OCR engine, which by default puts every phrase on a new line.

All of the presets above automatically handle horizontal and vertical (right-to-left) layouts. (Vertical text also requires support from the OCR engine itself.)

---

### Batch OCR

<p align="center"><img src="https://tupian.li/images/2023/11/19/655990a2511e0.png" alt="3-批量-1.png" style="width: 80%;"></p>

**Batch OCR**: This page is used to batch-import local images for recognition.
- Supported formats: `jpg, jpe, jpeg, jfif, png, webp, bmp, tif, tiff`.
- Supported formats for saving results: `txt, jsonl, md, csv(Excel)`.
- Like Screenshot OCR, it supports `Text Post-Processing` to organize the layout and order of OCR text.
- There is no limit on the number of images; you can import hundreds of images into a single task.
- Supports automatically shutting down or putting the computer to standby after the task is complete.
- To recognize very long or large images with huge pixel dimensions, adjust: **Page Settings → Text Recognition → Limit Image Side Length → [raise the value]**.
- It has a special feature: `Ignore Regions`.

#### Ignore Regions

<p align="center"><img src="https://tupian.li/images/2023/11/19/6559911d28be7.png" alt="3-批量-2.png" style="width: 80%;"></p>

**OCR Text Post-Processing - Ignore Regions**: a special feature in Batch OCR for excluding unwanted text in images.
- You can open the Ignore Regions editor from the settings column on the right side of the Batch OCR page.
- As in the example above, there are multiple watermarks / logos at the top and bottom-right of the image. If such images are recognized in batches, the watermarks will interfere with the recognition results.
- Hold down the right mouse button and draw multiple rectangles. Text inside these areas will be ignored during the task.
- Try to draw the rectangles somewhat larger, completely enclosing every position where the watermark may appear.
- Note that only a whole text block (not an individual character) that lies inside an ignore region is ignored. In the figure below, the dark rectangle with a yellow border is an ignore region. Only `key_mouse` will be ignored; the two text blocks `pubsub_connector.py` and `pubsub_service.py` are kept.
<p align="center"><img src="https://tupian.li/images/2024/05/30/66587bf03ae15.png" alt="忽略区域范围示例.png" style="width: 80%;"></p>

---

### Document OCR

<p align="center"><img src="https://github.com/hiroi-sora/Umi-OCR/assets/56373419/fc2266ee-b9b7-4079-8b10-6610e6da6cf5" alt="" style="width: 80%;"></p>

**Document OCR**:
- Supported formats: `pdf, xps, epub, mobi, fb2, cbz`.
- Runs OCR on scanned documents, or extracts the existing text. Can output as a **searchable dual-layer PDF**.
- Supports setting **Ignore Regions**, which can be used to exclude text in headers and footers.
- Can set the computer to **automatically shut down / sleep** after the task is complete.

---

### QR Codes

<p align="center"><img src="https://tupian.li/images/2023/11/19/655991268d6b1.png" alt="4-二维码-1.png" style="width: 80%;"></p>

**Scan Codes**:
- Capture a screenshot, paste, or drag in a local image to read the QR codes and barcodes in it.
- Supports multiple codes in one image.
- Supports 19 protocols, as follows:

`Aztec`,`Codabar`,`Code128`,`Code39`,`Code93`,`DataBar`,`DataBarExpanded`,`DataMatrix`,`EAN13`,`EAN8`,`ITF`,`LinearCodes`,`MatrixCodes`,`MaxiCode`,`MicroQRCode`,`PDF417`,`QRCode`,`UPCA`,`UPCE`

<p align="center"><img src="https://tupian.li/images/2023/11/19/6559911cda737.png" alt="4-二维码-2.png" style="width: 80%;"></p>

**Generate Codes**:
- Enter text to generate a QR code image.
- Supports 19 protocols and parameters such as the **error correction level**.

---

### Global Settings

<p align="center"><img src="https://tupian.li/images/2023/11/19/655991252e780.png" alt="5-全局设置-1.png" style="width: 80%;"></p>

**Global Settings**: Here you can adjust the global parameters of the software. Common features include:
- Add a shortcut or set auto-start on boot with one click.
- Change the interface **language**. Umi supports Traditional Chinese, English, Japanese and other languages.
- Switch the interface **theme**. Umi includes multiple light / dark themes.
- Adjust the **text size** and **font** of the interface.
- Manage PP-OCRv6 models and inference devices under "Text Recognition". The interface rendering settings below only affect how the interface is displayed.
- **Renderer**: The software interface supports GPU-accelerated rendering by default. If you experience screen flickering or UI misalignment on your machine, adjust `Interface and Appearance` → `Renderer`, try switching to a different rendering scheme, or disable hardware acceleration.

## API Usage

- [Command-line manual](docs/README_CLI.md)
- [HTTP API manual](docs/http/README.md)

---

## About the Project Structure

### Repositories:

- [This fork repository](https://github.com/AISYLE5/Umi-OCR)
- [Upstream repository](https://github.com/hiroi-sora/Umi-OCR)
- [Plugin repository](https://github.com/hiroi-sora/Umi-OCR_plugins)
- [Windows runtime library](https://github.com/hiroi-sora/Umi-OCR_runtime_windows)
- [Linux runtime library](https://github.com/hiroi-sora/Umi-OCR_runtime_linux)

### Project Structure:

The `**` suffix indicates content included in this repository.

```
Umi-OCR
├─ Umi-OCR.exe（Windows）
├─ dev-tools/linux/Umi-OCR.sh **（Linux source entry; after packaging, located in the portable package root）
└─ UmiOCR-data
   ├─ main.py **
   ├─ about.json **
   ├─ qt_res **
   │  └─ Project Qt resources, including icons and QML sources
   ├─ py_src **
   │  └─ Project Python sources
   ├─ plugins
   │  └─ PP_OCRv6 **（engine runtime and model files are obtained separately）
   └─ i18n **
      └─ Translation files
```

Both Windows and Linux use ONNX Runtime to recognize text locally.

Windows runtime framework:

- [PyStand](https://github.com/skywind3000/PyStand) customized version

## Build the Project

- **Windows x64** — [Build from source](docs/Windows.md#从源码构建). Use `-AllModels` to preinstall all six models at build time; if omitted, they are installed on demand from the settings page on first use.
- **Linux x86_64** — [Run from source](docs/Linux.md#从源码运行). Portable builds do not include models; they are installed on demand on first launch.

---

## Software Localization:

This project uses the Weblate platform for collaborative localization of the UI. We welcome any translators to participate. You can visit [Weblate: Umi-OCR](https://hosted.weblate.org/engage/umi-ocr/) to proofread and supplement existing languages online, or add new languages.

We thank the following translators for contributing to the localization of Umi-OCR:

| Translator                                                                           | Contributed Languages     |
| ------------------------------------------------------------------------------------ | ------------------------- |
| [bob](https://hosted.weblate.org/user/q021)                                          | English, 繁體中文, 日本語 |
| [Qingzheng Gao](https://github.com/QZGao)                                            | English, 繁體中文         |
| [Weng, Chia-Ling](https://hosted.weblate.org/user/ChiaLingWeng)                      | English, 繁體中文         |
| [linzow](https://hosted.weblate.org/user/linzow)                                     | English, 繁體中文         |
| [Marcos i](https://hosted.weblate.org/user/ultramarkorj9)                            | English, Português        |
| [Eric Guo](https://hosted.weblate.org/user/qwedc001)                                 | English                   |
| [steven0081](https://hosted.weblate.org/user/steven0081)                             | English                   |
| [Brandon Cagle](https://hosted.weblate.org/user/random4t4x14)                        | English                   |
| [plum7x](https://hosted.weblate.org/user/plum7x)                                     | 繁體中文                  |
| [hugoalh](https://hosted.weblate.org/user/hugoalh)                                   | 繁體中文                  |
| [Anarkiisto](https://hosted.weblate.org/user/Anarkiisto)                             | 繁體中文                  |
| [ドコモ光](https://hosted.weblate.org/user/umren190402)                              | 日本語                    |
| [杨鹏](https://hosted.weblate.org/user/ypf)                                          | Português                 |
| [Вячеслав Анатольевич Малышев](https://hosted.weblate.org/user/1969)                 | Русский                   |
| [Muhammadyusuf Kurbonov](https://hosted.weblate.org/user/muhammadyusuf.kurbonov2002) | Русский                   |
| [தமிழ்நேரம்](https://hosted.weblate.org/user/TamilNeram/)                                | தமிழ்                       |

If any information is incorrect or someone is missing, please reply in [this discussion](https://github.com/hiroi-sora/Umi-OCR/discussions/449).

---

## [Changelog](CHANGE_LOG.md)

## Development Roadmap

The list below covers historical work and plans of the upstream project. For the release scope of this fork, see the [Changelog](CHANGE_LOG.md).

<details>
<summary>Completed work</summary>

- Tab framework.
- OCR API controller.
- OCR task controller.
- Theme manager with support for switching between light / dark themes.
- Implemented **Batch OCR**.
- Implemented **Screenshot OCR**.
- Hotkey mechanism.
- System tray menu.
- Text block post-processing (layout optimization).
- Engine memory cleanup.
- PP-OCRv6 model management, Windows DirectML and Linux WebGPU acceleration.
- Multilingual software interface.
- Command-line mode.
- Windows 7 compatibility.
- Excel (csv) output format.
- `Esc` interrupts the screenshot operation.
- External theme files.
- Font switching.
- Loading animation.
- Ignore Regions.
- QR code recognition.
- Image preview window on the Batch OCR page.
- PDF recognition.
- Open images with the local image viewer. [#335](https://github.com/hiroi-sora/Umi-OCR/issues/335)
- Repeat the previous screenshot. [#357](https://github.com/hiroi-sora/Umi-OCR/issues/357)
- Bug fix: compatibility issues of Document OCR on Windows 7.
- Added QR code recognition / generation to the HTTP and command-line interfaces. (#423)
- Documentation for the QR code API.
- Linux platform port.
- HTTP Document OCR API.

</details>

<!-- ##### Work in progress -->

##### Long-term plans

<details>
<summary>Expand</summary>

These are envisioned features. Their interfaces were reserved early in development, and they will be implemented gradually over the long term.

However, due to practical constraints during development, feature designs may change, and features may be added or cancelled.

- [ ] Refactor the underlying plugin mechanism.
- [ ] Online OCR API plugin.
- [ ] Standalone math formula recognition plugin.
- [ ] "Math Formula" tab that provides standalone math formula recognition / LaTeX rendering.
- [ ] Update check mechanism.
- [ ] Text post-processing modules beyond layout analysis (such as keeping numbers, half-width / full-width character conversion, and text correction).
- [ ] Add event-triggered modes to key API functions.

- Image translation
- Offline translation.
- Fixed-region recognition.
- Recognize table images and output them as Excel.
- History system.
- Compatibility with platforms such as MacOS / Ubuntu.

</details>
