#!/bin/bash

light-notify() {
    light=$(brightnessctl get | awk '{print $1/192}')
    notify-send -t 2000 -h string:x-canonical-private-synchronous:brightness -h int:value:$light -i display-brightness "$light% 亮度"
}

touchpad() {
    if grep -q "<sendEventsMode>no</sendEventsMode>$" ~/.config/labwc/rc.xml; then
        sed -i "s/<sendEventsMode>no<\/sendEventsMode>/<sendEventsMode>yes<\/sendEventsMode>/" ~/.config/labwc/rc.xml
        labwc -r
        notify-send -t 2000 -h string:x-canonical-private-synchronous:touchpad "触摸板已启用"
    else
        sed -i "s/<sendEventsMode>yes<\/sendEventsMode>/<sendEventsMode>no<\/sendEventsMode>/" ~/.config/labwc/rc.xml
        labwc -r
        notify-send -t 2000 -h string:x-canonical-private-synchronous:touchpad "触摸板已关闭"
    fi
}

volume-notify() {
    volume=$(wpctl get-volume @DEFAULT_AUDIO_SINK@ | awk -F ': ' '{print $2*100}')
    if [[ $(wpctl get-volume @DEFAULT_AUDIO_SINK@) =~ "MUTED" ]] || [ $volume -eq 0 ];then
        notify-send -t 2000 -h string:x-canonical-private-synchronous:volume -h int:value:$volume -i display-volume "$volume% 静音"
    else
        notify-send -t 2000 -h string:x-canonical-private-synchronous:volume -h int:value:$volume -i display-volume "$volume% 音量"
    fi
    xfce4-panel --plugin-event=genmon-7:refresh:bool:true
}

change-swaybg() {
    sed -i "/^swaybg -i/c\\swaybg -i \"$2\" >/dev/null 2>&1 &" ~/.config/labwc/autostart
    pkill swaybg
    swaybg -i "$2"
}

showdesktop() {
    echo "<txt></txt><txtclick>wtype -M logo -k d</txtclick>"
    echo "<css>.genmon_valuebutton {min-width:2px;border-left:1px solid #bbb;margin-left:2px}</css>"
    echo "<tool>最小化所有打开的窗口并显示桌面</tool>"
}

volume() {
    volume=$(wpctl get-volume @DEFAULT_AUDIO_SINK@ | awk -F ': ' '{print $2*100}')
    if [[ $(wpctl status| grep 'USB Audio Device 模拟立体声') =~ "MUTED" ]] || [ $volume -eq 0 ];then
        echo "<icon>audio-volume-muted</icon>"
    elif [ $volume -ge 1 ] && [ $volume -le 33 ];then
        echo "<icon>audio-volume-low</icon>"
    elif [ $volume -ge 34 ] && [ $volume -le 66 ];then
        echo "<icon>audio-volume-medium</icon>"
    else
        echo "<icon>audio-volume-high</icon>"
    fi
    echo "<tool>音量：$volume%</tool>"
    echo "<iconclick>wtype -M logo -k 4</iconclick>"
    echo "<css>.genmon_image {margin-right:2px;margin-left:2px}</css>"
}

network() {
    rssi=$(iwctl station wlan0 show | grep AverageRSSI | awk '{print $2}')
    if [ $(iwctl station wlan0 show | grep -F State | awk '{print $2}') = "connected" ];then
        if [ $rssi -ge -60 ];then
            echo "<icon>network-wireless-signal-excellent</icon>"
        elif [ $rssi -lt -61 ] && [ $rssi -ge -70 ];then
            echo "<icon>network-wireless-signal-good</icon>"
        elif [ $rssi -lt -71 ] && [ $rssi -ge -80 ];then
            echo "<icon>network-wireless-signal-ok</icon>"
        else
            echo "<icon>network-wireless-signal-weak</icon>"
        fi
        echo "<tool>网络连接正常 $(iwctl station wlan0 show | grep 'Connected network' | awk -F' ' '{print $3}')</tool>"
    else
	    echo "<icon>network-wireless-offline</icon>"
	    echo "<tool>网络连接失败</tool>"
    fi
    echo "<css>.genmon_image {margin-right:2px;margin-left:2px}</css>"
    echo "<iconclick>wtype -M logo -k 2</iconclick>"
}

bluetooth() {
    status=$(bluetoothctl show | grep 'Powered:' | awk -F': ' '{print $2}')
    bluetooth_device=$(bluetoothctl devices Connected)
    if [ $status == yes ] && [ "$bluetooth_device" != "" ];then
        echo "<icon>bluetooth-active</icon>"
        echo "<tool>启动|未连接</tool>"
    elif [ $status == yes ] && [ "$bluetooth_device" = "" ];then
        echo "<icon>bluetooth</icon>"
        echo "<tool>启动|未连接</tool>"
    else
        echo "<icon>bluetooth-disabled</icon>"
        echo "<tool>蓝牙已关闭</tool>"
    fi
    echo "<css>.genmon_image {margin-right:2px;margin-left:2px}</css>"
    echo "<iconclick>wtype -M logo -k 3</iconclick>"
}

bluetooth() {
    status=$(bluetoothctl show | grep 'Powered:' | awk -F': ' '{print $2}')
    bluetooth_device=$(bluetoothctl devices Connected | awk -F' ' '{print $3}')
    if [ $status == yes ] && [ "$bluetooth_device" != "" ];then
        echo "<icon>bluetooth-active</icon>"
        echo "<tool>启动|$bluetooth_device</tool>"
    elif [ $status == yes ] && [ "$bluetooth_device" = "" ];then
        echo "<icon>bluetooth</icon>"
        echo "<tool>启动|未连接</tool>"
    else
        echo "<icon>bluetooth-disabled</icon>"
        echo "<tool>蓝牙已关闭</tool>"
    fi
    echo "<css>.genmon_image {margin-right:2px;margin-left:2px}</css>"
    echo "<iconclick>wtype -M logo -k 3</iconclick>"
}

tools() {
    echo "<icon>tools</icon>"
    echo "<tool>亮度·截图·触摸板</tool>"
    echo "<css>.genmon_image {margin-right:2px;margin-left:2px}</css>"
    echo "<iconclick>wtype -M logo -k 5</iconclick>"
}

if [ "$1" = "light-notify" ]; then
    light-notify
elif [ "$1" = "touchpad" ]; then
    touchpad
elif [ "$1" = "volume-notify" ]; then
    volume-notify
elif [ "$1" = "change-swaybg" ]; then
    change-swaybg "$1" "$2"
elif [ "$1" = "showdesktop" ]; then
    showdesktop
elif [ "$1" = "volume" ]; then
    volume
elif [ "$1" = "network" ]; then
    network
elif [ "$1" = "bluetooth" ]; then
    bluetooth
elif [ "$1" = "tools" ]; then
    tools
fi
