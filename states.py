import cv2,pytesseract,random
import numpy as np
import logging
import time

log = logging.getLogger("gmp.state")

class State:
    def __init__(self,sensors_list,rules_list,frame):
        self.sensors_list=sensors_list
        self.rules_list=rules_list
        self.frame=frame
        self.rule_name=''
        self.musicname=''
        self.rule_sort()

    def rule_sort(self):
        self.rules_list.sort(key=lambda r: r['level'], reverse=True)
        # for i in range(len(self.rules_list)-1):
        #     for j in range(len(self.rules_list)-i):
        #         if self.rules_list[j]['level']<self.rules_list[j+1]['level']:
        #             self.rules_list[j],self.rules_list[j+1]=self.rules_list[j+1],self.rules_list[j]

    def state(self):
        pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"
        for rule in self.rules_list:
            for sensor in self.sensors_list:
                if rule['name']==sensor['name']:
                    try:
                        frame = self.frame[sensor['DPI'][1]:sensor['DPI'][3], sensor['DPI'][0]:sensor['DPI'][2]]
                        img = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                    except:
                        break
                    if sensor['type']=='char':
                        t0 = time.perf_counter()
                        text = pytesseract.image_to_string(img, lang="chi_sim+eng", config="--psm 7")
                        cost = (time.perf_counter() - t0) * 1000
                        log.debug("OCR sensor=%s box=%s expect=%r 原文=%r 耗时=%.0fms",sensor['name'], sensor['DPI'], sensor.get('expect'), text, cost,)
                        if self.check(sensor,rule,text):
                            print("运算符合")
                            if self.rule_name != rule['name']:
                                self.rule_name = rule['name']
                                music_name = random.choice(rule['music_list'])
                                if self.musicname != music_name:
                                    self.musicname = music_name
                                    log.info("命中 rule=%s level=%s -> 音乐=%s", rule['name'], rule['level'], self.musicname)
                                    return self.musicname
                                else:
                                    return None
                            else:
                                return None
                        else:
                            log.warning("未命中 sensor=%s 原文=%r", sensor['name'], text)
                            break
                    elif sensor['type'] == 'ch':
                        t0 = time.perf_counter()
                        text= pytesseract.image_to_string(img, lang="chi_sim+eng", config="--psm 7")
                        cost = (time.perf_counter() - t0) * 1000
                        log.debug("OCR sensor=%s box=%s expect=%r 原文=%r 耗时=%.0fms",sensor['name'], sensor['DPI'], sensor.get('expect'), text, cost)
                        if self.check(sensor,rule,text):
                            print("运算符合")
                            if self.rule_name != rule['name']:
                                self.rule_name = rule['name']
                                music_name = random.choice(rule['music_list'])
                                if self.musicname != music_name:
                                    self.musicname = music_name
                                    log.info("命中 rule=%s level=%s -> 音乐=%s", rule['name'], rule['level'], self.musicname)
                                    return self.musicname
                                else:
                                    return None
                            else:
                                return None
                        else:
                            log.warning("未命中 sensor=%s 原文=%r", sensor['name'], text)
                            break
                    elif sensor['type'] == 'int':
                        t0 = time.perf_counter()
                        text=pytesseract.image_to_string(img, lang="eng", config="--psm 7")
                        cost = (time.perf_counter() - t0) * 1000
                        log.debug("OCR sensor=%s box=%s expect=%r 原文=%r 耗时=%.0fms",sensor['name'], sensor['DPI'], sensor.get('expect'), text, cost)
                        if self.check(sensor,rule,text):
                            print("运算符合")
                            if self.rule_name != rule['name']:
                                self.rule_name = rule['name']
                                music_name = random.choice(rule['music_list'])
                                if self.musicname != music_name:
                                    self.musicname = music_name
                                    log.info("命中 rule=%s level=%s -> 音乐=%s", rule['name'], rule['level'], self.musicname)
                                    return self.musicname
                                else:
                                    return None
                            else:
                                return None
                        else:
                            log.warning("未命中 sensor=%s 原文=%r", sensor['name'], text)
                            break
                    else:
                        break
                    break
        return None

    def check(self,sensor,rule,text)->bool:
        text = ''.join(text.split())
        print("识别出文字："+text)
        ops=\
        {
            '=':lambda a,b:a==b,
            '>':lambda a,b:a>b,
            '<':lambda a,b:a<b,
            '>=':lambda a,b:a>=b,
            '<=':lambda a,b:a<=b,
            'in':lambda a,b:a in b,
        }
        if sensor['type']=='int':
            try:
                text = int(text)
            except ValueError:
                return False
            return ops[rule['when']](text,sensor['num'])
        elif sensor['type']=='char':
            return ops[rule['when']](text,sensor['expect'])
        elif sensor['type']=='ch':
            return ops[rule['when']](text,sensor['option'])
        else:
            return False