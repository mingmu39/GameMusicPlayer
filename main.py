import os
import random
from time import sleep
import sys
import shutil
import pathlib
import pytesseract,cv2,json
from pynput import mouse
import shot,audio,states
from log import setup_logging, install_excepthook

log = setup_logging()
install_excepthook(log)

log.info("=== 启动 ===")

if getattr(sys, "frozen", False):
    BASE_DIR = pathlib.Path(sys.executable).resolve().parent
else:
    BASE_DIR = pathlib.Path(__file__).resolve().parent
os.chdir(BASE_DIR)

def find_tesseract():
    """优先用随包分发的 tesseract，其次系统安装。"""
    local = BASE_DIR / "tesseract" / "tesseract.exe"
    if local.is_file():
        return local
    exe = shutil.which("tesseract")
    if exe:
        return pathlib.Path(exe)
    for p in (r"C:\Program Files\Tesseract-OCR\tesseract.exe",
              r"C:\Program Files (x86)\Tesseract-OCR\tesseract.exe"):
        if pathlib.Path(p).is_file():
            return pathlib.Path(p)
    return None


_tcmd = find_tesseract()
if _tcmd is None:
    print("未找到 Tesseract。请把 tesseract 文件夹放在程序旁边，或先安装 Tesseract-OCR。")
    input("按回车退出")
    raise SystemExit(1)

pytesseract.pytesseract.tesseract_cmd = str(_tcmd)
os.environ["TESSDATA_PREFIX"] = str(_tcmd.parent / "tessdata")
os.environ.setdefault("OMP_THREAD_LIMIT", "1")   # 单线程：小图识别更快，也更省 CPU

bgm=audio.Bgm()
sensorsList=list()
ruleList=list()
mx=int()
my=int()
flag=0
def sensors_readwrite(mod):
    global sensorsList
    filename='sensors.json'
    if mod == 'r':#读文件
        if not os.path.exists(filename) or os.path.getsize(filename) == 0:
            sensorsList = []
            print("文件为空")
        else:
            file = open(filename, "r", encoding="utf-8")
            sensorsList = json.load(file)
            for i in sensorsList:
                #print(i)
                log.debug("读取截图区域配置: %s", i)
            file.close()
            return None
    elif mod == 'a':
        if not os.path.exists(filename) or os.path.getsize(filename) == 0:
            sensorsList = []
        else:
            file1 = open(filename, "r", encoding="utf-8")
            sensorsList = json.load(file1)
            file1.close()

        DPI=list()
        print("请点击要截图位置的左上角")
        with mouse.Listener(on_click=on_click) as listener:
            listener.join()
        DPI.append(mx)
        DPI.append(my)
        print("请点击要截图位置的右下角")
        with mouse.Listener(on_click=on_click) as listener:
            listener.join()
        DPI.append(mx)
        DPI.append(my)
        dic = {
            'name': input("请输入该对象的名称:"),
            'DPI': DPI,
            'type':input("请输入想要识别的类型：（int:数字,ch:匹配列表,char:字符串）:"),}
        if dic['type']=='int':
            while True:
                try:
                    dic['num'] = int(input("请输入目标数字:"))
                    break
                except ValueError:
                    print("不是数字，请重新输入")
        elif dic['type']=='ch':
            a=list()
            print('请输入要匹配的文字列表（回车下一个，q输入完成）:')
            for i in range(100):
                f=input()
                if f!='q':
                    a.append(f)
                else:
                    break
            dic['option']=a
        elif dic['type']=='char':
            dic['expect']=input("请输入要匹配的文字")
        else:
            print("类型错误，请重新增加区域")
            return None
        sensorsList.append(dic)
        file = open(filename, "w", encoding="utf-8")
        json.dump(sensorsList, file, ensure_ascii=False, indent=4)
        file.close()
        return None
    elif mod == 'd':
        name=input("请输入要删除的对象的name:")
        if not os.path.exists(filename) or os.path.getsize(filename) == 0:
            sensorsList = []
        else:
            file = open(filename, "r", encoding="utf-8")
            sensorsList = json.load(file)
            for i in sensorsList:
                if i['name'] == name:
                    sensorsList.remove(i)
            file.close()
        file = open(filename, "w", encoding="utf-8")
        json.dump(sensorsList, file, ensure_ascii=False, indent=4)
        file.close()
    return None

def rule_readwrite(mod):#mod=r:读取，mod=a:写入,mod=d:删除
    filename='rule.json'
    global ruleList
    if mod == 'r':
        if not os.path.exists(filename) or os.path.getsize(filename) == 0:
            ruleList = []
            print("文件为空")
            return None
        else:
            with open(filename, "r", encoding="utf-8") as file:
                ruleList = json.load(file)
                for i in ruleList:
                    # print(i)
                    log.debug("读取规则配置: %s", i)
                return None
    elif mod == 'a':
        if not os.path.exists(filename) or os.path.getsize(filename) == 0:
            ruleList = []
            print("rule文件为空")
        else:
            a = open(filename, "r", encoding="utf-8")
            ruleList = json.load(a)
            a.close()
        if not os.path.exists("sensors.json") or os.path.getsize("sensors.json") == 0:
            dl = []
            print("sensors文件为空")
        else:
            a = open("sensors.json", "r", encoding="utf-8")
            dl = json.load(a)
            a.close()
        name = ''
        level = ''
        when = ''
        music_name_list = list()
        while True:
            name = input("请输入该规则生效的配置条目的名称:")
            flag = 0
            this_i = {}
            for i in dl:
                if i['name'] == name:
                    flag = 1
                    this_i = i
                    break
            if flag == 1:
                break
            else:
                print("未匹配到该条目，请重新输入\n")
        while True:
            level = input("请输入该规则的优先级（0~10000）:")
            try:
                level = int(level)
                break
            except ValueError:
                print("请输入数字")
        typ = this_i["type"]
        while True:
            print(typ)
            if typ == "int":
                when = input("请输入比较符(=,>,<,>=,<=):")
                if when not in ('=', '>', '<', '>=', '<='):
                    print("不合规范")
                else:
                    break
            elif typ == "ch":
                when = "="
                break
            elif typ == "char":
                when = "="
                break
            else:
                print("截图区域的“类型”项配置错误，请重新配置")
                return None
        while True:
            music_name = input("请输入音乐名(q输入完毕):")
            if music_name == 'q':
                break
            else:
                music_name_list.append(music_name)
        dic = {
            'name': name,
            'level': level,
            'music_list': music_name_list,
            'when': when
        }
        ruleList.append(dic)
        with open(filename, "w", encoding="utf-8") as file:
            json.dump(ruleList, file, ensure_ascii=False, indent=4)
        return None
    elif mod == 'd':
        a = open(filename, "r", encoding="utf-8")
        ruleList = json.load(a)
        a.close()
        name = input("请输入要删除的规则名称")
        for i in ruleList:
            if i['name'] == name:
                ruleList.remove(i)
        with open(filename, "w", encoding="utf-8") as file:
            json.dump(ruleList, file, ensure_ascii=False, indent=4)
        return None
    else:
        return None

def on_click(x, y, button, pressed):
    if pressed:                      # 只处理"按下"那一刻，忽略松开
        print(f"点击坐标: ({x}, {y})")
        global mx
        global my
        mx = int(x)
        my = int(y)
        return False
    return None

def music(name):
    # files = [f for f in os.listdir('music') if f.lower().endswith((".ogg"))]
    # file = files[random.randint(0, len(files))]
    if name!=None:
        print(name)
        bgm.play(name)

_state = None
def main():
    global _state
    frame = shot.main()
    try:
        if _state is None:
             _state = states.State(sensorsList, ruleList, frame)
        else:
            _state.frame = frame          # 只更新画面
            music(_state.state())
    except Exception:
        log.exception("处理一帧失败")

if __name__ =='__main__':
    audio.preconvert_all()  # ← 首次运行会转码，之后秒过
    try:
        while True:
            flag2=input("请输入操作（a：截图区域设置，b：规则设置,r:运行,q:退出）:")
            if flag2 == 'r':
                sensors_readwrite('r')
                rule_readwrite('r')
                while True:
                    main()
                    sleep(0.5)
            elif flag2 == 'q':
                break
            elif flag2 == 'a':
                flag1 = input("请输入操作（a:增加一个截图区域，d:删除一个截图区域,f:查询目前的截图区域）:")
                if flag1 == 'a':
                    sensors_readwrite('r')
                    sensors_readwrite('a')
                elif flag1 == 'd':
                    sensors_readwrite('d')
                elif flag1 == 'f':
                    sensors_readwrite('r')
                else:
                    print("非法操作，请重新输入")
                    continue
            elif flag2 == 'b':
                flag1=input("请输入操作(a:增加一条规则，d:删除一条规则，f:查询当前规则):")
                if flag1 == 'a':
                    rule_readwrite('a')
                elif flag1 == 'd':
                    rule_readwrite('d')
                elif flag1 == 'f':
                    rule_readwrite('r')
                else:
                    print("非法操作，请重新输入")
                    continue
            else:
                print("非法操作，请重新输入")
                continue

    except KeyboardInterrupt:
        pass
    finally:
        bgm.close()
