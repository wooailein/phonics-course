# -*- coding: utf-8 -*-
"""生成主屏图标（180/192/512）与 manifest，并同步到两个部署目录。

图标用 Chrome headless 对 _icon.html 截图，尺寸精确、无外部依赖。
"""
import io, os, subprocess, shutil, json

HERE = os.path.dirname(os.path.abspath(__file__))
# 支持用环境变量或 PATH 里的 chrome/chromium 覆盖；Windows 默认路径只作最后兜底
CHROME = os.environ.get('CHROME_PATH') or shutil.which('chrome') or shutil.which('chromium') \
    or r'C:\Program Files\Google\Chrome\Application\chrome.exe'
TARGETS = [HERE, os.path.abspath(os.path.join(HERE, '..', 'phonics'))]
SIZES = [180, 192, 512]

src_html = 'file:///' + os.path.join(HERE, '_icon.html').replace('\\', '/')

for n in SIZES:
    out = os.path.join(HERE, '_shots', 'icon-%d.png' % n)
    subprocess.run([CHROME, '--headless=new', '--disable-gpu', '--hide-scrollbars',
                    '--force-device-scale-factor=1',
                    '--window-size=%d,%d' % (n, n),
                    '--screenshot=' + out, src_html],
                   capture_output=True)
    assert os.path.exists(out) and os.path.getsize(out) > 2000, '图标生成失败 %d' % n
    print('icon-%d.png  %d bytes' % (n, os.path.getsize(out)))

MANIFEST = {
    "name": "拼读解码局 · 自然拼读启蒙课",
    "short_name": "拼读地图",
    "description": "给孩子的自然拼读地图：22 节可玩课程、打卡和成长树。",
    "start_url": "./index.html",
    "scope": "./",
    "display": "standalone",
    "orientation": "landscape",
    "background_color": "#0C1626",
    "theme_color": "#0C1626",
    "icons": [
        {"src": "icon-192.png", "sizes": "192x192", "type": "image/png", "purpose": "any"},
        {"src": "icon-512.png", "sizes": "512x512", "type": "image/png", "purpose": "any"},
    ],
}

for d in TARGETS:
    assert os.path.isdir(d), '目录不存在：' + d
    for n in SIZES:
        shutil.copy2(os.path.join(HERE, '_shots', 'icon-%d.png' % n),
                     os.path.join(d, 'icon-%d.png' % n))
    io.open(os.path.join(d, 'manifest.webmanifest'), 'w', encoding='utf-8').write(
        json.dumps(MANIFEST, ensure_ascii=False, indent=2))
    print('synced ->', d)

print('\nok')
