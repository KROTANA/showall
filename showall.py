import subprocess
import socket
from concurrent.futures import ThreadPoolExecutor
import requests

print('🎯 УНИВЕРСАЛЬНЫЙ СКАНЕР СЕТИ')
print('=' * 60)


def get_network_info():
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(('8.8.8.8', 80))
        our_ip = s.getsockname()[0]
        s.close()
        network = '.'.join(our_ip.split('.')[:3])
        return network, our_ip
    except:
        return '192.168.0', 'unknown'


network, my_ip = get_network_info()
print(f'📡 Наша сеть: {network}.x | Мой IP: {my_ip}')

found_devices = []


def scan_device(ip):
    try:
        ping_result = subprocess.run(
            ['ping', '-c', '1', '-W', '1', ip],
            capture_output=True, text=True, timeout=2
        )

        if ping_result.returncode == 0:
            open_ports = []
            common_ports = [21, 22, 23, 53, 80, 443, 135, 139, 445, 3389, 5900, 8080]

            for port in common_ports:
                try:
                    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                    sock.settimeout(1)
                    if sock.connect_ex((ip, port)) == 0:
                        open_ports.append(port)
                    sock.close()
                except:
                    pass

            device_type = '❓ Неизвестное устройство'
            device_os = '❓ Неизвестная ОС'

            if 22 in open_ports:
                device_os = '🐧 Linux/Роутер'
            elif 135 in open_ports or 445 in open_ports:
                device_os = '🪟 Windows'
            elif 3389 in open_ports:
                device_os = '🖥️  Windows (RDP)'

            if 53 in open_ports and (80 in open_ports or 443 in open_ports):
                device_type = '📡 Роутер'
            elif 80 in open_ports or 443 in open_ports:
                device_type = '🌐 Веб-устройство'
            elif len(open_ports) == 0:
                device_type = '📱 Телефон/IoT устройство'
            elif 135 in open_ports:
                device_type = '💻 Компьютер'

            web_info = ''
            for port in [80, 443, 8080]:
                try:
                    protocol = 'https' if port == 443 else 'http'
                    response = requests.get(f'{protocol}://{ip}:{port}', timeout=2)
                    if response.status_code == 200:
                        # Пытаемся определить по заголовкам
                        if 'Server' in response.headers:
                            web_info = f' | Сервер: {response.headers["Server"]}'
                        break
                except:
                    pass

            # 5. Выводим информацию
            print(f'🎯 Устройство: {ip}')
            print(f'   📋 Тип: {device_type} | ОС: {device_os}')
            print(f'   🔓 Открытые порты: {open_ports}{web_info}')
            print(f'   {"🟢" if ip == my_ip else "🔵"} {"(Это я!)" if ip == my_ip else ""}')
            print()

            return {
                'ip': ip,
                'type': device_type,
                'os': device_os,
                'ports': open_ports,
                'is_me': ip == my_ip
            }

    except Exception as e:
        pass

    return None


print('\n🔍 Начинаем сканирование сети...')
print('⏳ Это может занять 1-2 минуты...\n')


ips_to_scan = [f'{network}.{i}' for i in range(1, 255)]

with ThreadPoolExecutor(max_workers=100) as executor:
    results = executor.map(scan_device, ips_to_scan)


devices_found = [result for result in results if result is not None]

print('=' * 60)
print('📊 ИТОГОВЫЙ ОТЧЕТ:')
print(f'✅ Найдено устройств: {len(devices_found)}')
if devices_found:
    print('\n📋 Список устройств:')
    for device in devices_found:
        marker = '🟢 ' if device['is_me'] else '   '
        print(f'{marker}{device["ip"]} - {device["type"]}')

    # Статистика
    routers = [d for d in devices_found if 'Роутер' in d['type']]
    computers = [d for d in devices_found if 'Компьютер' in d['type']]
    phones = [d for d in devices_found if 'Телефон' in d['type']]
    web_devices = [d for d in devices_found if 'Веб' in d['type']]

    print(f'\n📈 Статистика:')
    print(f'   📡 Роутеры: {len(routers)}')
    print(f'   💻 Компьютеры: {len(computers)}')
    print(f'   📱 Телефоны/IoT: {len(phones)}')
    print(f'   🌐 Веб-устройства: {len(web_devices)}')

print('\n✨ Сканирование завершено!')