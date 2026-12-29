// ==========================================
// =============== OCR接口管理 ===============
// ==========================================

// qml的 api key 与 python api.ocr 中的字典要一致

import QtQuick 2.15
import PluginsConnector 1.0

Item {
    readonly property string modelPrefix: "ocr.PP_OCRv6."
    property var installed: ({det: [], rec: []})
    property var pending: null
    property bool gpuSelected: false

    function refreshModels() {
        installed = downloader.installedModels("PP_OCRv6")
        const controls = qmlapp.globalConfigs.compDict
        for (const key of ["model", "recognizer"]) {
            const control = controls[modelPrefix + key]
            if (control) control.updateUI()
        }
    }

    function modelAction(task, opt) {
        const field = task === "det" ? "model" : "recognizer"
        const size = opt[0]
        if (installed[task].indexOf(size) < 0) {
            if (pending)
                return pending[field] === size ? {label: qsTr("下载中")} : null
            return {label: qsTr("下载"), colorKey: "yesColor",
                    run: () => chooseModel(field, size, true)}
        }
        if (canUninstall(task, size))
            return {label: qsTr("卸载"), colorKey: "noColor", run: () => uninstallModel(task, opt)}
        return null
    }

    function canUninstall(task, size) {
        if (pending || installed[task].indexOf(size) < 0) return false
        const field = task === "det" ? "model" : "recognizer"
        return size !== qmlapp.globalConfigs.getValue(modelPrefix + field)
    }

    function uninstallModel(task, opt) {
        const size = opt[0]
        if (!canUninstall(task, size)) return
        const kind = task === "det" ? qsTr("检测模型") : qsTr("识别模型")
        const message = qsTr("永久删除 %1 %2文件？文件不会进入回收站，再次使用时需重新下载。").arg(opt[1]).arg(kind)
        qmlapp.popup.dialog(qsTr("卸载模型"), message, confirmed => {
            if (!confirmed || !canUninstall(task, size)) return
            const error = downloader.uninstallModel("PP_OCRv6", task, size)
            refreshModels()
            if (error) qmlapp.popup.message(qsTr("卸载失败"), error, "error")
        }, "warning", {yesText: qsTr("永久删除")})
    }

    function chooseModel(field, size, installRequested=false) {
        if (pending) {
            refreshModels()
            return
        }
        const cfg = qmlapp.globalConfigs
        const choice = {model: cfg.getValue(modelPrefix + "model"),
                        recognizer: cfg.getValue(modelPrefix + "recognizer")}
        choice[field] = size
        if (!installRequested) {
            // 先恢复原选择，确认安装并校验成功后再保存新配置。
            refreshModels()
            const missing = []
            let total = 0
            for (const task of ["det", "rec"]) {
                const size = task === "det" ? choice.model : choice.recognizer
                if (!size || installed[task].includes(size)) continue
                const opt = globalOptions.PP_OCRv6.model.optionsList.find(item => item[0] === size)
                const kind = task === "det" ? qsTr("检测模型") : qsTr("识别模型")
                total += opt[2][task]
                missing.push(qsTr("%1 %2（%3）").arg(opt[1]).arg(kind).arg(formatSize(opt[2][task])))
            }
            if (missing.length) {
                const message = qsTr("是否下载并安装以下模型？\n%1").arg(missing.join("\n"))
                qmlapp.popup.dialog(qsTr("安装模型"), message, confirmed => {
                    if (confirmed) prepareChoice(choice)
                }, "", {yesText: qsTr("%1 下载").arg(formatSize(total)), noText: qsTr("取消")})
                return
            }
        }
        prepareChoice(choice)
    }

    function formatSize(bytes) {
        return (bytes / 1048576).toFixed(1) + " MiB"
    }

    function prepareChoice(choice) {
        if (pending) return
        pending = choice
        refreshModels()
        downloader.prepareOcr("PP_OCRv6", choice)
    }

    ModelSetup {
        id: setup
        sizeText: formatSize
        onSelected: prepareChoice({model: detection, recognizer: recognition})
    }

    PluginsConnector {
        id: downloader
        onProgress: qmlapp.popup.simple("PP-OCRv6", message)
        onPrepared: {
            const choice = pending
            pending = null
            if (errorMessage)
                qmlapp.popup.message(qsTr("模型下载失败"), errorMessage, "error")
            else
                applyConfigs(true, choice)
            refreshModels()
        }
    }

    // 配置在python那边编写
    // 缓存全局配置，如引擎路径、账号密钥等
    property var globalOptions: {
        "title": qsTr("文字识别"),
        "type": "group",

        "btns": {
            "title": qsTr("操作"),
            "btnsList": [
                {"text":qsTr("强制终止任务"), "onClicked": stopAllMissions, "textColorKey":"noColor"},
                // {"text":qsTr("测试API"), "onClicked":()=>{}},
                {"text":qsTr("应用修改"), "onClicked": applyConfigs, "textColorKey":"yesColor"},
            ],
        },
        "api": {
            "title": qsTr("当前接口"),
            "optionsList": [],
        },
    }

    // ========================= 【外部接口】 =========================

    // 应用更改，showSuccess=false时不显示成功提示
    function applyConfigs(showSuccess=true, choice=null, threads=undefined) {

        // 成功应用修改之后的刷新函数
        function successUpdate() {
            // 刷新qml各个页面的独立配置
            for (let key in deployDict) {
                const p = deployDict[key].page
                if(!p.configDict) { // 页面已经不存在了，则从记录字典中删除
                    delete deployDict[key]
                    continue
                }
                const k = deployDict[key].configKey
                p.configDict[k] = localOptions[apiKey] // 刷新页面设置
                p.reload() // 刷新页面UI
            }
        }

        // 验证
        if(Object.keys(localOptions).length === 0){
            const s = qsTr("没有可用的 OCR 插件。")
            qmlapp.popup.message("", s, "error")
            return
        }

        // 获取当前全局 apiKey ，验证在本字典中的存在性
        const nowKey = qmlapp.globalConfigs.getValue("ocr.api")
        if(!localOptions.hasOwnProperty(nowKey)) {
            const s = qsTr("OCR API 列表中不存在%1").arg(nowKey)
            qmlapp.popup.message("", s, "error")
            return
        }
        // 验证 py 是否有执行中的任务
        const pyStatus = qmlapp.msnConnector.callPy("ocr", "getStatus", [])
        const msnLen = Object.keys(pyStatus.missionListsLength).length
        if(msnLen > 0) { // 当前执行中的任务队列数量 > 0
            let n = 0
            for(let k in pyStatus.missionListsLength)
                n += pyStatus.missionListsLength[k]
            const s = qsTr("当前已有%1组任务队列、共%2个任务正在执行。您可【强制终止任务】后修改API。").arg(msnLen).arg(n)
            qmlapp.popup.message(qsTr("无法修改 文字识别接口设置"), s, "warning")
            return
        }
        // 从全局配置中，提取出目前apiKey对应的配置项
        const allDict = qmlapp.globalConfigs.getValueDict()
        const ocrk = "ocr."+nowKey
        const info = {} // 汇聚为配置信息
        for(let k in allDict) { // 从全局配置中，提取以该api开头的键/值
            if(k.startsWith(ocrk)) {
                info[k] = allDict[k]
            }
        }
        if (choice) {
            for (const key of Object.keys(choice))
                info[modelPrefix + key] = choice[key]
        }
        if (threads !== undefined)
            info[modelPrefix + "numThread"] = threads
        // 将配置信息发送给py，然后验证操作是否成功
        const msg = qmlapp.msnConnector.callPy("ocr", "setApi", [nowKey, info])

        // 成功，写入记录
        if(msg.startsWith("[Success]")) {
            if (choice) {
                for (const key of Object.keys(choice))
                    qmlapp.globalConfigs.setValue(modelPrefix + key, choice[key], true, true)
            }
            apiKey = nowKey
            gpuSelected = nowKey === "PP_OCRv6" && String(info[modelPrefix + "device"]).startsWith("gpu:")
            successUpdate()
            if(showSuccess) { // 显示弹窗
                qmlapp.popup.simple(qsTr("文字识别接口应用成功"), qsTr("当前API为【%1】").arg(nowKey))
            }
            return true
        }
        else {
            qmlapp.popup.message(qsTr("文字识别接口应用失败"), msg, "error")
        }
    }

    // 终止所有任务
    function stopAllMissions() {
        const pyStatus = qmlapp.msnConnector.callPy("ocr", "getStatus", [])
        const msnLen = Object.keys(pyStatus.missionListsLength).length
        if(msnLen == 0) { // 无任务
            qmlapp.popup.simple(qsTr("当前没有运行中的任务"), "")
            return
        }

        let n = 0
        for(let k in pyStatus.missionListsLength)
            n += pyStatus.missionListsLength[k]
        const s = qsTr("当前已有%1组任务队列、共%2个任务正在执行。\n要强制终止全部任务吗？").arg(msnLen).arg(n)

        const argd = {yesText: qsTr("强制终止任务")}
        const callback = (flag)=>{ if(flag) qmlapp.msnConnector.callPy("ocr", "stopAllMissions", []) }
        qmlapp.popup.dialog("", s, callback, "warning", argd)
    }

    // 部署进一个Configs的配置项里，可动态改变配置页。
    // 传入configs页引用和所在字典键（只能在最外层）
    function deploy(page, configKey) {
        // 记录已部署页面
        const pageId = page.toString()
        deployDict[pageId] = { 
            "page": page,
            "configKey": configKey,
        }
        // 返回初始配置字典
        if(apiKey === ""){
            return { // apiKey未初始化，先返回空的占位
                "title": "",
                "type": "group",
            }
        }
        else{ // apiKey已初始化，返回对应配置
            return localOptions[apiKey]
        }
    }

    // 初始化1：传入python ocr信息，整理信息，返回全局配置字典
    function init1(options) {
        localOptions = {}
        if (options.hasOwnProperty("PP_OCRv6")) {
            installed = downloader.installedModels("PP_OCRv6")
            const group = options.PP_OCRv6.global_options
            // Qt 传来的映射按键名排序，按设置页的显示顺序重建配置组。
            options.PP_OCRv6.global_options = {
                title: group.title, type: group.type,
                device: group.device, model: group.model,
                recognizer: group.recognizer, numThread: group.numThread
            }
            group.model.refreshOptions = refreshModels
            group.recognizer.refreshOptions = refreshModels
            group.model.pendingValue = () => pending && pending.model
            group.recognizer.pendingValue = () => pending && pending.recognizer
            // 仅预装 Small 的版本可直接使用它。缺失或损坏的文件不显示为已选。
            for (const task of ["det", "rec"]) {
                const field = task === "det" ? group.model : group.recognizer
                field.optionSize = opt => formatSize(opt[2][task])
                field.default = installed[task].includes("small") ? "small" : ""
                field.placeholder = installed[task].length ? qsTr("请选择模型") : qsTr("未下载，请选择模型")
                field.migrateValue = value => {
                    if (task === "rec" && value === "same")
                        value = qmlapp.globalConfigs.getValue(modelPrefix + "model")
                    return installed[task].includes(value) ? value : ""
                }
            }
            group.model.optionAction = opt => modelAction("det", opt)
            group.recognizer.optionAction = opt => modelAction("rec", opt)
            group.model.selectOption = size => chooseModel("model", size)
            group.recognizer.selectOption = size => chooseModel("recognizer", size)
            group.numThread.visibleWhen = () => !gpuSelected
            if (UmiAbout.app.system === "linux")
                group.device.wideOptions = true
            // 已保存的显卡暂时不可用时保留选择，防止枚举校验重置为 CPU。
            group.device.missingOption = value => String(value).startsWith("gpu:")
                ? [value, qsTr("GPU · 所选显卡不可用")] : null
            group.device.selectOption = device => {
                const cfg = qmlapp.globalConfigs
                const key = modelPrefix + "device"
                if (device !== cfg.getValue(key))
                    applyConfigs(true, {device: device})
                if (cfg.compDict[key]) cfg.compDict[key].updateUI()
            }
            if (Object.keys(options).length === 1) {
                globalOptions.btns.btnsList.pop()
                group.numThread.commitOnEditingFinished = true
                group.numThread.onChanged = (value, old) => {
                    if (old === undefined) return
                    // 输入中间态不保存。引擎拒绝更新时由 Configs 恢复原值。
                    if (value === null || !applyConfigs(false, null, value)) return true
                }
            }
        }
        for (var key in options) {
            const gOpt = options[key].global_options
            const lOpt = options[key].local_options
            if(gOpt) { // 有全局配置
                globalOptions.api.optionsList.push([key, gOpt.title])
                globalOptions[key] = gOpt
            }
            else { // 无全局配置
                globalOptions.api.optionsList.push([key, key])
                globalOptions[key] = {"title":key, "type":"group"}
            }
            if(lOpt) // 有局部配置
                localOptions[key] = lOpt
            else // 无局部配置
                localOptions[key] = {"title":key, "type":"group"}
        }
        qmlapp.globalConfigs.configDict.ocr = globalOptions // 写入全局预配置
    }
    // 初始化2：应用更改
    function init2() {
        applyConfigs(false)
        if (apiKey === "PP_OCRv6") {
            const cfg = qmlapp.globalConfigs
            const det = cfg.getValue(modelPrefix + "model")
            const rec = cfg.getValue(modelPrefix + "recognizer")
            if (!det || !rec)
                Qt.callLater(() => setup.showModels(globalOptions.PP_OCRv6.model.optionsList, installed, det, rec))
        }
        console.log("OcrManager 初始化OCR管理器完毕！")
    }

    // ========================= 【内部】 =========================
    property string apiKey: "" // 当前选定的apiKey
    property var deployDict: {} // 存放 部署了配置的页面
    property var localOptions: {} // 缓存局部配置
    property var pyOptions: undefined // 由py定义的配置参数的原始内容

    Component.onCompleted: {
        deployDict = {}
    }
}
