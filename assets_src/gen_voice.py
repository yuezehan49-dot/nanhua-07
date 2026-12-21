"""Generate the diegetic radio recordings on macOS, separately from the 17 effects."""
import subprocess
import tempfile
from pathlib import Path

DEST = Path(__file__).resolve().parents[1] / "game/assets/voice"
DEST.mkdir(exist_ok=True)
lines = [
    ("broadcast", "Eddy", "榕城广播电台。一九九一年十一月十五日。市闽剧团临时停演。班主梁守诚改排压轴戏，沉香井。旦角陈念安，据报已离家。"),
    ("tape", "Grandpa", "小默，你要是听见了，说明四零三的灯亮了。念安没走省城，她就在井下！去灵堂借三柱阴火，先北后南，左长右短。扶正牌位，拿走铜匙。"),
    ("sos", "Reed", "小周！配电箱，不是跳闸！底下有东西顺着水管上来了。千万别看，别看她！")
]
with tempfile.TemporaryDirectory() as tmp:
    for name, voice, text in lines:
        src = str(Path(tmp) / (name+".aiff"))
        subprocess.run(["say", "-v", voice+" (中文（中国大陆）)", "-r", "168", "-o", src, text], check=True)
        subprocess.run(["afconvert","-f","WAVE","-d","LEI16",src,str(DEST/(name+".wav"))],check=True)
