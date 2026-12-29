import QtQuick 2.15
import QtQuick.Controls 2.15

ComboBox {
    id: picker
    property string placeholder: ""
    property var details: []
    readonly property var detail: details[currentIndex]
    leftPadding: size_.spacing
    rightPadding: size_.spacing * 2 + size_.smallLine
    topPadding: 0
    bottomPadding: 0

    contentItem: Text_ {
        text: picker.currentIndex < 0 ? picker.placeholder : picker.displayText
        font.pixelSize: picker.detail && picker.width < size_.line * 13 ? size_.smallText : size_.text
        verticalAlignment: Text.AlignVCenter
        color: picker.currentIndex < 0 ? theme.subTextColor : theme.textColor
        elide: Text.ElideRight
    }
    indicator: Icon_ {
        anchors.verticalCenter: parent.verticalCenter
        anchors.right: parent.right
        anchors.rightMargin: size_.spacing
        height: size_.smallLine
        width: height
        icon: "down"
    }
    background: Rectangle {
        color: theme.bgColor
        border.width: 2
        border.color: picker.visualFocus || picker.down ? theme.specialTextColor : theme.coverColor2
        radius: size_.btnRadius
        MouseAreaBackgroud { cursorShape: Qt.PointingHandCursor }
    }
    delegate: ItemDelegate {
        width: picker.popup.availableWidth
        height: size_.line * 2
        highlighted: picker.highlightedIndex === index
        id: row
        padding: size_.spacing
        readonly property var info: picker.details[index]
        contentItem: Row {
            Text_ {
                width: parent.width - lengthLabel.width - statusLabel.width
                text: modelData
                font.bold: picker.currentIndex === index
                font.pixelSize: row.width < size_.line * 20 ? size_.smallText : size_.text
                anchors.verticalCenter: parent.verticalCenter
                elide: Text.ElideRight
            }
            Text_ {
                id: lengthLabel
                width: row.info ? size_.line * 4 : 0
                text: row.info ? row.info.size : ""
                anchors.verticalCenter: parent.verticalCenter
                horizontalAlignment: Text.AlignRight
                font.pixelSize: size_.smallText
                color: theme.subTextColor
            }
            Text_ {
                id: statusLabel
                width: row.info ? size_.line * 3 : 0
                text: row.info ? row.info.status : ""
                anchors.verticalCenter: parent.verticalCenter
                horizontalAlignment: Text.AlignRight
                font.pixelSize: size_.smallText
                color: theme.subTextColor
            }
        }
        background: Rectangle {
            color: theme.bgColor
            Rectangle {
                anchors.fill: parent
                color: theme.coverColor1
                visible: row.highlighted
            }
        }
    }
}
