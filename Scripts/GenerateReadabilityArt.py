"""生成测试关卡的中文提示牌。使用引擎附带的 Droid Sans 字体排版。"""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'Content/Jam/UI/Readability/Source'
OUT.mkdir(parents=True, exist_ok=True)
FONT = r'D:\UE\UE_5.8\Engine\Content\Slate\Fonts\DroidSansFallback.ttf'
BOARDS = {
    'Welcome': ('第一关 · 公共功能试玩', '向前找到蓝色水镜，靠近后按 E 进入记忆'),
    'MirrorIn': ('01  进入记忆', '靠近蓝色水镜，按 E'),
    'Gate': ('02  操作水车拉杆', '靠近黄色方块，按 E 打开水闸'),
    'Boat': ('03  启动小船', '按 E 启动；等船停靠后，前方通路自动开放'),
    'FarBank': ('04  到达远岸', '通路开放后，向前走过这里'),
    'MirrorOut': ('05  返回现实', '到达远岸后，靠近水镜按 E'),
    'Exit': ('06  现实出口', '从水镜返回后，走到绿色出口标记完成试玩'),
}
for name, (title, subtitle) in BOARDS.items():
    image = Image.new('RGBA', (1280, 256), (12, 28, 42, 245))
    draw = ImageDraw.Draw(image)
    draw.rounded_rectangle((3, 3, 1276, 252), radius=20, outline=(77, 218, 193, 255), width=5)
    draw.text((48, 35), title, font=ImageFont.truetype(FONT, 62), fill='white')
    draw.text((48, 143), subtitle, font=ImageFont.truetype(FONT, 36), fill=(195, 228, 240))
    image.convert('RGB').save(OUT / ('T_Guide_' + name + '.png'))
print('已生成 7 张中文提示牌。')
