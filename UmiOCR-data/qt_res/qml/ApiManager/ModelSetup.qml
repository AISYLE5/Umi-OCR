import QtQuick 2.15
import QtQuick.Controls 2.15
import QtQuick.Layouts 1.15
import "../Configs"
import "../Widgets"

Dialog {
    id: setup
    parent: Overlay.overlay
    anchors.centerIn: parent
    width: Math.min(parent.width - 2 * size_.spacing, 31 * size_.line)
    padding: 0
    header: null
    background: Rectangle {
        color: theme.bgColor
        radius: size_.panelRadius
    }
    modal: true
    Overlay.modal: Rectangle { color: "#80000000" }
    focus: true
    closePolicy: Popup.CloseOnEscape
    title: qsTr("选择 PP-OCRv6 模型")
    signal selected(string detection, string recognition)

    Settings_ {
        id: preferences
        category: "PP_OCRv6"
        property bool setupSkipped: false
    }
    onRejected: preferences.setupSkipped = true

    readonly property bool compact: width < 24 * size_.line || parent.height < 17 * size_.line
    property var sizes: []
    property var installed
    property var sizeText
    property var lengths: []
    function missingBytes(task, index) {
        if (index < 0 || !lengths[index] || installed[task].includes(sizes[index])) return 0
        return lengths[index][task]
    }
    readonly property int downloadBytes: missingBytes("det", detPicker.currentIndex)
                                         + missingBytes("rec", recPicker.currentIndex)
    function showModels(options, available, det, rec) {
        if (preferences.setupSkipped) return
        sizes = options.map(opt => opt[0])
        installed = available
        lengths = options.map(opt => opt[2])
        function populate(picker, task, value) {
            picker.model = options.map(opt => opt[1])
            picker.details = options.map(opt => ({
                size: sizeText(opt[2][task]),
                status: available[task].includes(opt[0]) ? qsTr("已安装") : qsTr("未下载")
            }))
            picker.currentIndex = sizes.indexOf(value)
        }
        populate(detPicker, "det", det)
        populate(recPicker, "rec", rec)
        open()
    }

    contentItem: ColumnLayout {
        spacing: 0
        RowLayout {
            Layout.alignment: Qt.AlignHCenter
            Layout.topMargin: size_.line
            spacing: size_.spacing
            Icon_ {
                icon: "screenshot"
                color: theme.specialTextColor
                Layout.preferredHeight: size_.line * 1.6
                Layout.preferredWidth: size_.line * 1.6
            }
            Text_ {
                text: setup.title
                font.pixelSize: size_.largeText
                font.bold: true
            }
        }

        GridLayout {
            Layout.fillWidth: true
            Layout.margins: size_.line
            columns: 2
            rowSpacing: size_.spacing * 2
            columnSpacing: size_.line
            Column {
                Text_ { text: qsTr("检测模型") }
                Text_ {
                    visible: !setup.compact || detPicker.currentIndex >= 0
                    text: setup.compact && detPicker.detail ? detPicker.detail.size : qsTr("定位文字区域")
                    color: theme.subTextColor
                    font.pixelSize: size_.smallText
                }
            }
            ComboBox_ {
                id: detPicker
                popup.width: Math.max(detPicker.width, Math.min(setup.width - size_.line, size_.line * 21))
                popup.x: detPicker.width - detPicker.popup.width
                displayText: setup.compact || !detail ? currentText : currentText + " · " + detail.size + " · " + detail.status
                Layout.fillWidth: true
                Layout.minimumWidth: 0
                Layout.preferredHeight: size_.line * 2
                placeholder: qsTr("请选择检测模型")
            }
            Column {
                Text_ { text: qsTr("识别模型") }
                Text_ {
                    visible: !setup.compact || recPicker.currentIndex >= 0
                    text: setup.compact && recPicker.detail ? recPicker.detail.size : qsTr("读取区域内的文字")
                    color: theme.subTextColor
                    font.pixelSize: size_.smallText
                }
            }
            ComboBox_ {
                id: recPicker
                popup.width: Math.max(recPicker.width, Math.min(setup.width - size_.line, size_.line * 21))
                popup.x: recPicker.width - recPicker.popup.width
                displayText: setup.compact || !detail ? currentText : currentText + " · " + detail.size + " · " + detail.status
                Layout.fillWidth: true
                Layout.minimumWidth: 0
                Layout.preferredHeight: size_.line * 2
                placeholder: qsTr("请选择识别模型")
            }
        }
        Text_ {
            visible: !setup.compact
            Layout.fillWidth: true
            Layout.leftMargin: size_.line
            Layout.rightMargin: size_.line
            Layout.bottomMargin: size_.line
            horizontalAlignment: Text.AlignHCenter
            wrapMode: Text.Wrap
            text: qsTr("也可稍后在「全局设置 → 文字识别」中安装")
            color: theme.subTextColor
            font.pixelSize: size_.smallText
        }
        Rectangle {
            Layout.fillWidth: true
            Layout.preferredHeight: size_.line * 2 + size_.spacing * 3
            radius: size_.panelRadius
            color: theme.coverColor1
            RowLayout {
                anchors.fill: parent
                anchors.margins: size_.spacing * 1.5
                spacing: size_.spacing
                Button_ {
                    Layout.fillWidth: true
                    Layout.preferredWidth: 1
                    Layout.fillHeight: true
                    text_: qsTr("稍后再说")
                    bgColor_: theme.bgColor
                    textColor_: theme.subTextColor
                    onClicked: setup.reject()
                }
                Button_ {
                    Layout.fillWidth: true
                    Layout.preferredWidth: 1
                    Layout.fillHeight: true
                    enabled: detPicker.currentIndex >= 0 && recPicker.currentIndex >= 0
                    bgColor_: enabled ? theme.specialBgColor : theme.coverColor1
                    textColor_: enabled ? theme.specialTextColor : theme.subTextColor
                    textSize: setup.compact ? size_.smallText : size_.text
                    text_: !enabled ? qsTr("下载并启用") : !downloadBytes ? qsTr("启用")
                           : setup.compact ? qsTr("%1 下载").arg(sizeText(downloadBytes))
                           : qsTr("%1  下载并启用").arg(sizeText(downloadBytes))
                    onClicked: {
                        setup.selected(sizes[detPicker.currentIndex], sizes[recPicker.currentIndex])
                        setup.accept()
                    }
                }
            }
        }
    }
}
