#!/usr/bin/env python3
# coding=utf-8

import os,configparser,math,sys
from collections import defaultdict
from itertools import chain

logouts = [
    {
        "Name": "锁屏",
        "Exec": "swaylock -i ~/图片/lock.svg -c 0F4C81",
        "Icon": "system-lock-screen"
    },
#  {
#    "Name": "挂起",
#    "Exec": "systemctl suspend",
#    "Icon": "system-suspend"
#  },
#  {
#    "Name": "休眼",
#    "Exec": "systemctl hibernate",
#    "Icon": "system-suspend-hibernate"
#  },
    {
        "Name": "重载",
        "Exec": "labwc -r",
        "Icon": "reload"
    },
    {
        "Name": "退出",
        "Exec": "labwc -e",
        "Icon": "system-log-out"
    },
    {
        "Name": "重启",
        "Exec": "systemctl reboot",
        "Icon": "system-reboot"
    },
    {
        "Name": "关机",
        "Exec": "systemctl poweroff -i",
        "Icon": "system-shutdown"
    }
]

# labwc item
def items(label, icon, exec):
    print('<item label="' + label + '" icon="' + icon + '">')
    print('<action name="Execute" command="' + exec + '" />')
    print('</item>')

# labwc menu
def menus(app_dicts, cat, icon, cat_zh):
    print('<menu id="apps" label="' + cat_zh + '" icon="' + icon + '">')
    for app in app_dicts[cat]:
        items(app[0], app[2], app[1])
    print('</menu>')

# 所有程序
def apps():
    exclude = [
      'Foot Server',
      'Foot Client',
      'Avahi SSH 服务器的浏览器',
      'Avahi VNC 服务器的浏览器',
      'Avahi Zeroconf 浏览器',
      'Qt V4L2 test Utility',
      'Qt V4L2 video capture utility'
    ]

    file_path = '/usr/share/applications/'
    file_names = os.listdir(file_path)

    app_lists = []

    for name in file_names:
        config = configparser.RawConfigParser()
        config.read(file_path + name, encoding='utf-8')
        if not config.has_section('Desktop Entry'):
            continue
        if config.get('Desktop Entry','Type') != "Application" or config.get('Desktop Entry','NoDisplay', fallback='false') != 'false' or 'LABWC' not in config.get('Desktop Entry','OnlyShowIn', fallback='LABWC').split(';'):
            continue
        if config.has_option('Desktop Entry','Name[zh_CN]'):
            Name = config.get('Desktop Entry','Name[zh_CN]')
        elif config.has_option('Desktop Entry','Name[zh]'):
            Name = config.get('Desktop Entry','Name[zh]')
        elif config.has_option('Desktop Entry','Name'):
            Name = config.get('Desktop Entry','Name')
        else:
            continue
        if config.has_option('Desktop Entry','Exec'):
            Exec = config.get('Desktop Entry','Exec').split('%')[0]
        else:
            continue
        if config.has_option('Desktop Entry','Icon'):
            Icon = config.get('Desktop Entry','Icon')
        else:
            continue
        if config.has_option('Desktop Entry','Categories'):
            Categories = config.get('Desktop Entry','Categories')
        else:
            continue
        if Name not in exclude:
            app_lists.append([Name,Exec,Icon,Categories])
    return sorted(app_lists)

# 程序菜单
def applications():
    CATEGORIES = [
        ('Settings', ['Settings','Screensaver'], 'preferences-desktop', '设置'), 
        ('Accessories', ['Accessibility','Core','Legacy','Utility'], 'applications-accessories', '附件'), 
        ('Development', ['Development'], 'applications-development', '开发'), 
        ('Education', ['Education'], 'applications-education', '教育'), 
        ('Games', ['Game'], 'applications-games', '游戏'), 
        ('Graphics', ['Graphics'], 'applications-graphics', '图形'), 
        ('Multimedia', ['Audio','Video','AudioVideo'], 'applications-multimedia', '多媒体'), 
        ('Network', ['Network'], 'applications-internet', '网络'), 
        ('Office', ['Office'], 'applications-office', '办公'), 
        ('Science', ['Science'], 'applications-science', '科学'), 
        ('System', ['Emulator','System'], 'applications-system', '系统'), 
        ('Other', ['Other'], 'applications-other', '其它')
    ]

    abouts = [
        "系统：" + os.popen("uname -s").read().strip(),
        "用户名：" + os.popen("whoami").read().strip(),
        "Shell：" + os.popen("echo $SHELL").read().strip(),
        "运行时间：" + os.popen("uptime -p |awk -F' ' '{print $2,$3,$4,$5}' |sed -e 's/ hours, /时/g' -e 's/ minutes/分/g' -e 's/ hour, /时/g' -e 's/ minute/分/g'").read().strip(),
        "包数量：" + os.popen("pacman -Q | wc -l").read().strip(),
        "分辨率：" + os.popen("wlr-randr |awk '/Modes:/{getline; print}' |awk -F' ' '{print $1}'").read().strip(),
        "磁盘：" + os.popen("cat /proc/partitions |grep -w 'sda' | awk -F' ' '{print $3}' |awk '{printf \"%.1f\",$1/1024/1024}'").read().strip() + "GB",
        "设备名称：" + os.popen("hostnamectl|grep 'Static hostname'|awk -F': ' '{print $2}'").read().strip(),
        "操作系统名称：" + os.popen("hostnamectl|grep 'Operating System'|awk -F': ' '{print $2}'").read().strip(),
        "操作系统类型：" + os.popen("uname -m |sed -e 's/_/__/g'").read().strip(),
        "发型版：" + os.popen("cat /etc/os-release |grep ID |grep -v BUILD_ID |awk -F'=' '{print $2}'").read().strip(),
        "发型版版本：" + os.popen("cat /etc/os-release |grep BUILD_ID |awk -F'=' '{print $2}'").read().strip(),
        "内核版本：" + os.popen("uname -r").read().strip(),
        "处理器：" + os.popen("cat /proc/cpuinfo |grep 'model name' |head -n 1 |awk -F ': ' '{print $2}'").read().strip() + " " + os.popen("cat /proc/cpuinfo |grep 'physical id'|uniq |wc -l").read().strip() + "C "  + os.popen("grep 'core id' /proc/cpuinfo | sort -u |wc -l").read().strip() + "核 "  + os.popen("grep 'processor' /proc/cpuinfo |wc -l").read().strip() + "线程",
        "内存：" + os.popen("cat /proc/meminfo |grep 'MemTotal' |cut -f2 -d:|awk -F' ' '{print int($1)}' |awk '{printf \"%.1f\",$1/1024/1024}'").read().strip() + "GB",
        "GPU：" + os.popen("lspci |grep -i vga |awk -F ': ' '{print $2}'").read().strip(),
        "主板：" + os.popen("cat /sys/devices/virtual/dmi/id/board_vendor").read().strip() + " " + os.popen("cat /sys/devices/virtual/dmi/id/board_name").read().strip(),
        "网卡：" + os.popen("lspci |grep -i 'Network controller' |awk -F'Co., Ltd. ' '{print $2}'").read().strip(),
        "声卡：" + os.popen("lspci |grep -i audio |awk -F': ' '{print $2}'").read().strip(),
    ]

    app_lists = apps()
    app_lists.sort()
    app_dicts = defaultdict(list)

    for app in app_lists:
        for cat in CATEGORIES:
            intersection = set(cat[1]) & set(app[3].split(";"))
            others = set(list(chain.from_iterable([cat[1] for cat in CATEGORIES if cat[2] != ['Other']]))) & set(app[3].split(";"))
            if intersection:
                for key in intersection:
                    if key in cat[1] and app[:-1] not in app_dicts[cat[0]]:
                        app_dicts[cat[0]].append(app[:-1])
            elif 'WPS' in app[0] and app[:-1] not in app_dicts['Office']:
                app_dicts['Office'].append(app[:-1])
            elif 'WPS' not in app[0] and not others and app[:-1] not in app_dicts['Other']:
                app_dicts['Other'].append(app[:-1])

    print('<openbox_pipe_menu>')
    items("运行程序...", "system-search", "xfce4-appfinder")
    print('<separator />')
    items("终端模拟器", "org.xfce.terminalemulator", "lab-sensible-terminal")
    items("文件管理器", "org.xfce.filemanager", "exo-open --launch FileManager")
    items("网络浏览器", "org.xfce.webbrowser", "exo-open --launch WebBrowser")
    print('<separator />')
    for cat in CATEGORIES:
        if cat[0] in app_dicts:
            menus(app_dicts, cat[0], cat[2], cat[3])
    print('<separator />')
    print('<menu id="about" label="关于Arch" icon="gnome-about-logo">')
    print('<separator label="关于Arch" />')
    for about in abouts:
        items(about, "tags", "")
    print('</menu>')
    print('<menu id="logout" label="注销" icon="system-log-out">')
    for app in logouts:
        items(app["Name"], app["Icon"], app["Exec"])
    print('</menu>')
    print('</openbox_pipe_menu>')

def network():
    print('<openbox_pipe_menu>')
    # 网络
    new_knowpass = []
    knowpass = os.popen("iwctl known-networks list").read()
    for know in knowpass.replace('[0m','').split('\n')[4:]:
        if know.split() != []:
            new_knowpass.append(know.split()[0])
    new_ssids = []
    ssid_icons = ['network-wireless-signal-weak','network-wireless-signal-ok','network-wireless-signal-good','network-wireless-signal-excellent']
    ssids = os.popen("iwctl station wlan0 get-networks").read().strip()
    choice_ssid = []
    if ssids == "No station on device: 'wlan0'":
        choice_ssid = ['*',"网络断开","network-wireless-offline"]
    else:
        for ssid in ssids.replace('[0m','').split('\n')[4:]:
            new_ssid = ssid.split()
            if len(new_ssid) > 3:
                choice_ssid = ['*',new_ssid[1],ssid_icons[int(len(new_ssid[3].split('\x1b[1;90m')[0]) - 1)]]
            elif new_ssid != []:
                new_ssid = ['',new_ssid[0],ssid_icons[int(len(new_ssid[2].split('\x1b[1;90m')[0]) - 1)]]
                new_ssids.append(new_ssid)
    print('<separator label="WIFI列表" />')
    if choice_ssid != []:
        items(choice_ssid[1] + " ✅", choice_ssid[2], "iwctl station wlan0 disconnect")
    for ssid in new_ssids:
        if ssid[1] in new_knowpass:
            items(ssid[1], ssid[2], "iwctl station wlan0 connect " + ssid[1])
        else:
            items(ssid[1], ssid[2], "/home/poo/.config/labwc/wifi-pswd.py " + ssid[1])
    print('<item label="更新列表" icon="update-manager">')
    print('<action name="Execute" command="iwctl station wlan0 scan" />')
    print('</item>')
    print('<separator label="清除密码" />')
    for ssid in new_knowpass:
        items(ssid, "edit-clear", "iwctl known-networks " + ssid + " forget")
    print('</openbox_pipe_menu>')

def bluetooth():
    print('<openbox_pipe_menu>')
    # 蓝牙
    status = os.popen("bluetoothctl show | grep 'Powered:'").read().split(":")[1].strip()
    bluetooth_device = os.popen("bluetoothctl devices Connected").read().strip()
    if status == "no":
        items("启动蓝牙", "bluetooth", "bluetoothctl power on")
    else:
        items("关闭蓝牙", "bluetooth-disabled", "bluetoothctl power off")
    print('<separator />')
    if status == "yes" and bluetooth_device != '':
        items("连接到" + bluetooth_device.split(" ")[2], "bluetooth-active", "")
    elif status == "yes" and bluetooth_device == '':
        items("蓝牙未连接", "bluetooth", "")
    else:
        items("蓝牙已关闭", "bluetooth-disabled", "")
    if bluetooth_device != '':
        items("断开设备", "gtk-disconnect", "bluetoothctl disconnect " + bluetooth_device.split(" ")[1])
    items("蓝牙工具", "blueman", "foot -e bluetoothctl")
    paired_devices = os.popen("bluetoothctl devices Bonded").read().strip()
    if paired_devices and status == "yes":
        print('<separator label="已配对设备" />')
        for device in paired_devices.split("\n"):
            items(device.split(" ")[2], "blueman-device", "bluetoothctl connect " + device.split(" ")[1])
    print('</openbox_pipe_menu>')

def volume():
    print('<openbox_pipe_menu>')
    # 声音
    volume = os.popen("wpctl get-volume @DEFAULT_AUDIO_SINK@ | awk -F ': ' '{print $2*100}'").read().strip()
    if "MUTED" in os.popen("wpctl get-volume @DEFAULT_AUDIO_SINK@").read().strip() or volume == 0:
        volume_icon = "audio-volume-muted"
    elif int(volume) >= 1 and int(volume) < 33:
        volume_icon = "audio-volume-low"
    elif int(volume) >= 34 and int(volume) < 66:
        volume_icon = "audio-volume-medium"
    else:
        volume_icon = "audio-volume-high"
    sinks = os.popen("wpctl list audio sinks").read().split('\n')
    if sinks != ['']:
        sinks = [sink.split('\t') for sink in sinks[:-1]]
    items("声音增加5%", "gtk-add", "sh -c 'wpctl set-volume @DEFAULT_AUDIO_SINK@ 0.05+;~/.config/labwc/settings.sh volume-notify'")
    items("声音减少5%", "gtk-remove", "sh -c 'wpctl set-volume @DEFAULT_AUDIO_SINK@ 0.05-;~/.config/labwc/settings.sh volume-notify'")
    items("声音静音", "audio-volume-muted", "sh -c 'wpctl set-mute @DEFAULT_AUDIO_SINK@ toggle;~/.config/labwc/settings.sh volume-notify'")
    print('<separator label="音量" />')
    items(volume + "% 声音", volume_icon, "")
    print('<separator label="扬声器选择" />')
    for sink in sinks:
        sink[1] = os.popen("wpctl inspect " + sink[0] + " |grep node.description").read().split("=")[1].replace('"','').replace(" 模拟立体声","")
        if sink[3] == ' ':
            items(sink[1], '', "wpctl set-default " + sink[0])
        else:
            items(sink[1], 'audio-card', "")
    print('<separator label="声卡开关" />')
    devices = os.popen("wpctl list audio devices").read().split('\n')
    if devices != ['']:
        devices = [device.split('\t') for device in devices[:-1]]
    for device in devices:
        card = os.popen("wpctl inspect " + device[0] + " | grep device.description").read().split("=")[1].replace('"','')
        if os.popen('grep "' + device[1] + '=off$" /home/poo/.local/state/wireplumber/default-profile').read() == '':
            items(card, 'audio-card', "/home/poo/.config/labwc/menu.py audiocardoffon " + device[1])
        else:
            items(card, 'gtk-close', "/home/poo/.config/labwc/menu.py audiocardoffon " + device[1])
    print('</openbox_pipe_menu>')

def tools():
    print('<openbox_pipe_menu>')
    # 亮度
    light = os.popen("(brightnessctl get | awk '{print $1/192}')").read().strip()
    items(light + "% 亮度", "display-brightness-symbolic", "")

    # 截图
    items("截图工具", "accessories-screenshot", "sh -c 'grim -g &quot;$(slurp)&quot; -s 1.25 - | wl-copy'")

    # 触摸板
    if os.system("grep -q '<sendEventsMode>no<\\/sendEventsMode>$' ~/.config/labwc/rc.xml") == 0:
        items("触摸板关闭", "touchpad-disabled-symbolic", "~/.config/labwc/settings.sh touchpad")
    else:
        items("触摸板打开", "input-touchpad-symbolic", "~/.config/labwc/settings.sh touchpad")
    print('</openbox_pipe_menu>')

def audiocardoffon(card):
    path = "/home/poo/.local/state/wireplumber/default-profile"
    if os.path.exists(path):
        if os.popen('grep "' + card + '=off$" ' + path).read() == '':
            with open(path, "a+") as f:
                if os.popen('grep "\[default-profile\]$" ' + path).read() == '':
                    f.write("[default-profile]\n" + card + "=off\n")
                else:
                    f.write(card + "=off\n")

        else:
            os.system('sed -i "/^' + card + '=off/d" ' + path)
        os.system("systemctl --user restart wireplumber")

if sys.argv[1] == "applications":
    applications()
elif sys.argv[1] == "network":
    network()
elif sys.argv[1] == "bluetooth":
    bluetooth()
elif sys.argv[1] == "volume":
    volume()
elif sys.argv[1] == "tools":
    tools()
elif sys.argv[1] == "audiocardoffon":
    audiocardoffon(sys.argv[2])