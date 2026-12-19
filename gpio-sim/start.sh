#!/bin/bash

set -e

cd "$(dirname "$0")"

echo "Запуск эмулятора GPIO..."

sudo modprobe configfs

if ! mountpoint -q /sys/kernel/config; then
    sudo mount -t configfs none /sys/kernel/config
fi

if ! grep -q '^smartdesk_gpio ' /proc/modules; then
    sudo insmod ./smartdesk_gpio.ko
fi

DEVICE="/sys/kernel/config/gpio-sim/smartdesk"
BANK="$DEVICE/gpio-bank0"

sudo mkdir -p "$DEVICE"

if [ "$(sudo cat "$DEVICE/live")" != "1" ]; then
    sudo mkdir -p "$BANK"
    echo 28 | sudo tee "$BANK/num_lines" > /dev/null

    sudo mkdir -p "$BANK/line17"
    echo "BUTTON" | sudo tee "$BANK/line17/name" > /dev/null

    echo 1 | sudo tee "$DEVICE/live" > /dev/null
fi

DEV_NAME=$(sudo cat "$DEVICE/dev_name")
CHIP=$(sudo cat "$BANK/chip_name")

# Настройка прав доступа к GPIO
GROUP=$(id -gn)
PULL="/sys/devices/platform/$DEV_NAME/$CHIP/sim_gpio17/pull"

sudo chgrp "$GROUP" "/dev/$CHIP"
sudo chmod g+rw "/dev/$CHIP"

sudo chgrp "$GROUP" "$PULL"
sudo chmod g+rw "$PULL"

echo pull-up | sudo tee \
    "/sys/devices/platform/$DEV_NAME/$CHIP/sim_gpio17/pull" \
    > /dev/null

echo "GPIO успешно запущен!"
echo "Контроллер: $CHIP"
echo "Кнопка: GPIO 17"

sudo gpiodetect
