# -*- coding: utf-8 -*-
"""
PANDA自律监督工人 - 腾讯云函数SCF版
每30分钟由定时触发器调用，匹配当前北京时间发送企业微信提醒
"""
import json
import urllib.request
from datetime import datetime, timezone, timedelta

# ============ 配置区 ============
WEBHOOK_URL = "https://qyapi.weixin.qq.com/cgi-bin/webhook/send?key=e26d0a09-4170-4099-b2ff-5144a3abbc4d"
CST = timezone(timedelta(hours=8))
TOLERANCE_MIN = 5  # 时间匹配容差（分钟）

# 提醒配置：(时, 分, 星期范围, 消息)
# 星期: 0=周一 1=周二 2=周三 3=周四 4=周五 5=周六 6=周日
REMINDERS = [
    # ---- 工作日 ----
    ( 8,  0, [0,1,2,3,4], "🌅 新的一天！洗漱+拉伸唤醒身体，8:30准时背单词"),
    ( 8, 30, [0,1,2,3,4], "📚 该背单词了！30个新词+复习昨日，艾宾浩斯节奏走起"),
    ( 9, 25, [0,1,2,3,4], "📈 A股即将开盘！看看盘前资讯和竞价情况，记录异动标的"),
    ( 9, 45, [0,1,2,3,4], "🎧 听力时间到！精听20min逐句听写+泛听55min播客/TED"),
    (11,  0, [0,1,2,3,4], "🗣️ 口语时间！影子跟读/复述听力内容/话题即兴说2min"),
    (13, 10, [0,1,2,3,4], "🤖 Agent AI课程时间！看视频+记笔记，专注输入1小时20分"),
    (14, 30, [0,1,2,3,4], "📈 A股尾盘关注！14:50留意收盘，别错过关键走势"),
    (15, 10, [0,1,2,3,4], "💪 该健身了！今天训练日，哑铃壶铃已经在等你了，别偷懒！"),
    (17, 50, [0,1,2,3,4], "✍️ 英语写作时间！雅思小作文/大作文/英文日记，输出倒逼输入"),
    (18, 20, [0,1,2,3,4], "🍳 该准备晚饭了！备菜+烹饪，19点和妻子一起吃饭"),
    (20, 30, [0,1,2,3,4], "🧹 收拾时间！洗碗+倒垃圾+厨房整理，10分钟搞定"),
    (21,  0, [0,1,2,3,4], "📈 盘后复盘时间！整理今天A股信息，记录分析，更新关注池"),
    (22,  0, [0,1,2,3,4], "📖 放下手机，读会儿书吧！书籍或长文，目标20页以上"),
    (22, 40, [0,1,2,3,4], "🤖 Vibe coding时间！动手实践Agent AI课后练习，学以致用"),
    (23, 30, [0,1,2,3,4], "🌙 该收束了！远离屏幕，收拾放松，准备入睡。明天继续加油！"),
    # ---- 周六 ----
    ( 8, 30, [5], "📚 周末单词时间！新词+周复习，覆盖本周所有新词"),
    ( 9, 30, [5], "🎧🗣️ 周末加长版听力+口语！延长精听+影子跟读+话题深度讨论"),
    (11,  0, [5], "✍️ 雅思大作文时间！完整写一篇（40min写+20min修改）"),
    (13,  0, [5], "🤖 AI深度学习时间！Agent AI课程连看/专题研究"),
    (15, 10, [5], "💪 周六健身日！下肢训练：壶铃深蹲+箭步蹲+RDL+壶铃摇摆"),
    (21,  0, [5], "📖 周末沉浸阅读！英文原版优先，享受阅读时光"),
    (22, 30, [5], "🤖 周末Vibe coding！集中深度实践，做一个小项目"),
    # ---- 周日 ----
    ( 9,  0, [6], "📚 周日轻量单词复习，不背新词专注巩固。下午要外出约会哦！"),
    (10,  0, [6], "📖 周日深度阅读时间！中英文均可，静下心来"),
    (13,  0, [6], "📋 周复盘时间！快速回顾本周执行率，调整下周。14点出门约会！"),
    (21,  0, [6], "🤖 周日AI自由探索！尝试新工具、看AI资讯、写学习笔记"),
]


def send_text(content):
    """发送文本消息到企业微信"""
    data = json.dumps({
        "msgtype": "text",
        "text": {"content": content}
    }).encode("utf-8")
    req = urllib.request.Request(
        WEBHOOK_URL,
        data=data,
        headers={"Content-Type": "application/json"}
    )
    try:
        with urllib.request.urlopen(req, timeout=10) as resp:
            result = json.loads(resp.read().decode("utf-8"))
            if result.get("errcode") == 0:
                print(f"[OK] {content[:40]}...")
                return True
            else:
                print(f"[ERR] {result}")
                return False
    except Exception as e:
        print(f"[FAIL] {e}")
        return False


def main_handler(event, context):
    """腾讯云函数入口"""
    now = datetime.now(CST)
    current_h = now.hour
    current_m = now.minute
    current_wd = now.weekday()

    weekday_names = ['一', '二', '三', '四', '五', '六', '日']
    print(f"当前北京时间: {now.strftime('%Y-%m-%d %H:%M')} 星期{weekday_names[current_wd]}")

    sent_count = 0
    for hour, minute, weekdays, msg in REMINDERS:
        if current_wd not in weekdays:
            continue
        diff = abs((current_h * 60 + current_m) - (hour * 60 + minute))
        if diff <= TOLERANCE_MIN:
            print(f"[MATCH] {hour}:{minute:02d} -> 发送提醒")
            send_text(msg)
            sent_count += 1

    if sent_count == 0:
        print(f"[SKIP] 当前时间无提醒")

    return {
        "statusCode": 200,
        "body": json.dumps({
            "time": now.strftime('%Y-%m-%d %H:%M'),
            "weekday": current_wd,
            "sent": sent_count
        })
    }


# 本地测试用
if __name__ == "__main__":
    main_handler({}, {})
