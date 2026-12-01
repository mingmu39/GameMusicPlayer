#该文件用于识别屏幕分辨率并截图
import dxcam,ctypes,time,log,os,sys
import cv2

if getattr(sys, "frozen", False):          # PyInstaller 打包后
    BASE_DIR = os.path.dirname(os.path.abspath(sys.executable))
else:
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))
PHOTOS_DIR = os.path.join(BASE_DIR, "photos")

def get_screen_size():
    # 1) 先声明进程 DPI 感知，否则拿到的可能是缩放后的逻辑分辨率
    try:
        # Windows 8.1+：PROCESS_PER_MONITOR_DPI_AWARE = 2
        ctypes.windll.shcore.SetProcessDpiAwareness(2)
    except Exception:
        # 老系统兜底
        ctypes.windll.user32.SetProcessDPIAware()
    # 2) 取主显示器的物理宽高
    user32 = ctypes.windll.user32
    # SM_CXSCREEN = 0, SM_CYSCREEN = 1
    width  = user32.GetSystemMetrics(0)
    height = user32.GetSystemMetrics(1)
    return width, height

def main():
    os.makedirs(PHOTOS_DIR, exist_ok=True)
    i = len(os.listdir(PHOTOS_DIR))
    out_path = os.path.join(PHOTOS_DIR, f"shot_{i:04d}.png")
    cam = dxcam.create(output_color='BGR')
    dpi=get_screen_size()
    frame = None
    for _ in range(10):
        frame = cam.grab(region=(0, 0, dpi[0], dpi[1]))
        if frame is not None:
            break
        time.sleep(0.01)

    if frame is None:
        log.warning("抓取失败，frame 为空")
        return None
    cv2.imwrite(out_path, frame)
    #cv2.imwrite("shot.png", frame)
    # print(frame.shape)
    return frame

if __name__ == "__main__":
    # with mouse.Listener(on_click=on_click) as listener:
    #     listener.join()
    main()