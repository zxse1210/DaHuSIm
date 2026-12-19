#!/bin/bash

set -e

cd "$(dirname "$0")"

echo "Установка зависимостей..."

sudo apt update
sudo apt install -y build-essential \
    linux-headers-$(uname -r) \
    linux-source-6.12 \
    gpiod patch

echo "Извлечение исходников Linux..."

tar -xJf /usr/src/linux-source-6.12.tar.xz \
    --strip-components=3 \
    linux-source-6.12/drivers/gpio/gpio-sim.c \
    linux-source-6.12/kernel/irq/irq_sim.c

echo "Применение патча..."

patch -p1 < irq_sim.patch

echo "Сборка модуля ядра..."

make -C /lib/modules/$(uname -r)/build M="$PWD" modules

echo "Сборка завершена!"
