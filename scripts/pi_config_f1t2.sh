#!/usr/bin/env bash
# F1-T2 — Configuração fixa do Pi 5 (roda NO PI, como root). Plano v2.0, F1-T2; D16 (sistema convertido).
# Uso (do notebook):
#   scp -F configs/ssh_pi5.conf scripts/pi_config_f1t2.sh pi5:~/
#   scripts/pi.sh 'sudo -b setsid nohup bash ~/pi_config_f1t2.sh > ~/pi_config_f1t2.log 2>&1 < /dev/null'
# Ao terminar, reinicia o Pi. Idempotente: pode rodar de novo sem duplicar as mudanças.
set -uo pipefail
export DEBIAN_FRONTEND=noninteractive
DATA=2026-11-28
BOOT=/boot/firmware

echo "=== $(date '+%F %T %Z') início do F1-T2"

echo "=== apt update"
apt-get update 2>&1 | tail -3

echo "=== apt full-upgrade (uma vez; depois, congelar)"
apt-get -y -o Dpkg::Options::=--force-confdef -o Dpkg::Options::=--force-confold full-upgrade 2>&1 | tail -15
echo "full-upgrade exit=${PIPESTATUS[0]}"

echo "=== pacotes do plano"
apt-get -y install python3-venv python3-dev git tmux rsync stress-ng 2>&1 | tail -3
echo "install exit=${PIPESTATUS[0]}"
dpkg-query -W -f='${Package} ${Version}\n' stress-ng tmux rsync git python3 python3-venv python3-dev \
    raspi-firmware rpi-eeprom linux-image-rpi-2712 2>/dev/null

echo "=== EEPROM: estado e atualização única (-a; aplicada no próximo boot)"
rpi-eeprom-update 2>&1
rpi-eeprom-update -a 2>&1 | tail -5

echo "=== backups dos arquivos de boot"
cp -n "$BOOT/cmdline.txt" "$BOOT/cmdline.txt.bak-$DATA"
cp -n "$BOOT/config.txt" "$BOOT/config.txt.bak-$DATA"
ls -la "$BOOT"/*.bak-"$DATA"

echo "=== cmdline.txt: governador performance"
grep -q 'cpufreq.default_governor=performance' "$BOOT/cmdline.txt" || \
    sed -i '1 s/$/ cpufreq.default_governor=performance/' "$BOOT/cmdline.txt"
cat "$BOOT/cmdline.txt"; echo

echo "=== config.txt: Wi-Fi e Bluetooth desligados (variantes -pi5)"
grep -q '^dtoverlay=disable-wifi-pi5' "$BOOT/config.txt" || \
    printf '\n# TCC II (F1-T2, %s): Ethernet; Wi-Fi e Bluetooth desligados\n[all]\ndtoverlay=disable-wifi-pi5\ndtoverlay=disable-bt-pi5\n' "$DATA" >> "$BOOT/config.txt"
tail -4 "$BOOT/config.txt"

echo "=== sshd: só chave (10- vem antes do 50-cloud-init.conf; vale o primeiro valor)"
printf 'PasswordAuthentication no\n' > /etc/ssh/sshd_config.d/10-chave.conf
chmod 644 /etc/ssh/sshd_config.d/10-chave.conf
sshd -t && echo "sshd -t ok"
sshd -T 2>/dev/null | grep -iE '^(passwordauthentication|kbdinteractiveauthentication|pubkeyauthentication) '

echo "=== modo console"
systemctl set-default multi-user.target

echo "=== serviços e timers que não servem às medições (RNF5; plano §0, regra 7)"
for u in wayvnc.service wayvnc-control.service cups.service cups-browsed.service bluetooth.service \
         rpcbind.service rpcbind.socket nfs-blkmap.service udisks2.service accounts-daemon.service \
         wpa_supplicant.service rpi-eeprom-update.service \
         apt-daily.timer apt-daily-upgrade.timer man-db.timer fstrim.timer e2scrub_all.timer dpkg-db-backup.timer; do
    systemctl disable --now "$u" >/dev/null 2>&1
    printf '  %-28s %s\n' "$u" "$(systemctl is-enabled "$u" 2>/dev/null || echo ausente)"
done

echo "=== $(date '+%F %T %Z') fim do F1-T2; reiniciando"
sync
systemctl reboot
