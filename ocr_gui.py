import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import pyautogui
import pytesseract
from PIL import Image, ImageTk, ImageDraw
import time
import keyboard
import os
import shutil
import threading
import json
import win32gui
import win32con
import win32api
from online_ocr import OnlineOCR
from python_ocr import PythonOCR

# 设置Tesseract路径（根据你的安装路径修改）
# pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'

class AreaSelector:
    """屏幕区域选择器"""
    def __init__(self, parent, callback):
        self.parent = parent
        self.callback = callback
        self.start_x = None
        self.start_y = None
        self.current_rect = None
        self.selection_window = None
        
    def start_selection(self):
        """开始选择区域"""
        # 获取屏幕尺寸
        screen_width = self.parent.winfo_screenwidth()
        screen_height = self.parent.winfo_screenheight()
        
        # 创建全屏透明窗口
        self.selection_window = tk.Toplevel(self.parent)
        self.selection_window.attributes('-fullscreen', True)
        self.selection_window.attributes('-alpha', 0.3)
        self.selection_window.attributes('-topmost', True)
        self.selection_window.configure(bg='black')
        
        # 绑定鼠标事件
        self.selection_window.bind('<Button-1>', self.on_mouse_down)
        self.selection_window.bind('<B1-Motion>', self.on_mouse_drag)
        self.selection_window.bind('<ButtonRelease-1>', self.on_mouse_up)
        
        # 创建画布
        self.canvas = tk.Canvas(self.selection_window, bg='black', highlightthickness=0)
        self.canvas.pack(fill=tk.BOTH, expand=True)
        
        # 显示提示文字
        self.canvas.create_text(
            screen_width//2, 50,
            text="按住鼠标左键拖动选择区域，松开完成选择",
            fill='white',
            font=('Arial', 16)
        )
        
    def on_mouse_down(self, event):
        """鼠标按下事件"""
        self.start_x = event.x
        self.start_y = event.y
        
    def on_mouse_drag(self, event):
        """鼠标拖动事件"""
        if self.start_x and self.start_y:
            # 删除之前的矩形
            if self.current_rect:
                self.canvas.delete(self.current_rect)
            
            # 绘制新矩形
            self.current_rect = self.canvas.create_rectangle(
                self.start_x, self.start_y, event.x, event.y,
                outline='red', width=2
            )
            
    def on_mouse_up(self, event):
        """鼠标松开事件"""
        if self.start_x and self.start_y:
            # 计算区域坐标
            x1 = min(self.start_x, event.x)
            y1 = min(self.start_y, event.y)
            x2 = max(self.start_x, event.x)
            y2 = max(self.start_y, event.y)
            
            # 关闭选择窗口
            self.selection_window.destroy()
            
            # 返回选中的区域
            area = (x1, y1, x2, y2)
            self.callback(area)

class OCRGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("OCR屏幕识别文件剪切工具")
        self.root.geometry("800x600")
        
        # 配置变量
        self.area1 = None
        self.area2 = None
        self.source_folder = tk.StringVar()
        self.target_folder = tk.StringVar()
        self.delay = tk.IntVar(value=3)
        self.hotkey = tk.StringVar(value="ctrl+alt+o")
        self.ocr_method = tk.StringVar(value="online")  # 默认使用在线OCR
        self.online_ocr = OnlineOCR()
        self.python_ocr = PythonOCR()
        
        # 状态变量
        self.is_listening = False
        self.listener_thread = None
        
        # 创建界面
        self.create_widgets()
        
        # 加载配置
        self.load_config()
        
    def create_widgets(self):
        """创建界面组件"""
        # 主框架
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # 配置权重
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)
        
        # 区域选择部分
        area_frame = ttk.LabelFrame(main_frame, text="OCR识别区域设置", padding="10")
        area_frame.grid(row=0, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=5)
        
        # 第一个区域
        ttk.Label(area_frame, text="区域1（ocr1）:").grid(row=0, column=0, sticky=tk.W, pady=5)
        self.area1_label = ttk.Label(area_frame, text="未设置", foreground="red")
        self.area1_label.grid(row=0, column=1, sticky=tk.W, pady=5)
        ttk.Button(area_frame, text="选择区域", command=lambda: self.select_area(1)).grid(row=0, column=2, padx=5)
        
        # 第二个区域
        ttk.Label(area_frame, text="区域2（ocr2）:").grid(row=1, column=0, sticky=tk.W, pady=5)
        self.area2_label = ttk.Label(area_frame, text="未设置", foreground="red")
        self.area2_label.grid(row=1, column=1, sticky=tk.W, pady=5)
        ttk.Button(area_frame, text="选择区域", command=lambda: self.select_area(2)).grid(row=1, column=2, padx=5)
        
        # 文件夹设置部分
        folder_frame = ttk.LabelFrame(main_frame, text="文件夹设置", padding="10")
        folder_frame.grid(row=1, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=5)
        
        # 源文件夹
        ttk.Label(folder_frame, text="源文件夹:").grid(row=0, column=0, sticky=tk.W, pady=5)
        ttk.Entry(folder_frame, textvariable=self.source_folder, width=50).grid(row=0, column=1, sticky=(tk.W, tk.E), pady=5)
        ttk.Button(folder_frame, text="浏览", command=self.browse_source).grid(row=0, column=2, padx=5)
        
        # 目标文件夹
        ttk.Label(folder_frame, text="目标文件夹:").grid(row=1, column=0, sticky=tk.W, pady=5)
        ttk.Entry(folder_frame, textvariable=self.target_folder, width=50).grid(row=1, column=1, sticky=(tk.W, tk.E), pady=5)
        ttk.Button(folder_frame, text="浏览", command=self.browse_target).grid(row=1, column=2, padx=5)
        
        # 其他设置部分
        settings_frame = ttk.LabelFrame(main_frame, text="其他设置", padding="10")
        settings_frame.grid(row=2, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=5)
        
        # OCR方式选择
        ttk.Label(settings_frame, text="OCR方式:").grid(row=0, column=0, sticky=tk.W, pady=5)
        ocr_frame = ttk.Frame(settings_frame)
        ocr_frame.grid(row=0, column=1, sticky=tk.W, pady=5)
        ttk.Radiobutton(ocr_frame, text="在线OCR(推荐)", variable=self.ocr_method, value="online").pack(side=tk.LEFT, padx=5)
        ttk.Radiobutton(ocr_frame, text="纯Python OCR", variable=self.ocr_method, value="python").pack(side=tk.LEFT, padx=5)
        
        # 延迟时间
        ttk.Label(settings_frame, text="延迟时间(秒):").grid(row=1, column=0, sticky=tk.W, pady=5)
        ttk.Spinbox(settings_frame, from_=1, to=10, textvariable=self.delay, width=10).grid(row=1, column=1, sticky=tk.W, pady=5)
        
        # 快捷键
        ttk.Label(settings_frame, text="快捷键:").grid(row=2, column=0, sticky=tk.W, pady=5)
        ttk.Entry(settings_frame, textvariable=self.hotkey, width=20).grid(row=2, column=1, sticky=tk.W, pady=5)
        
        # 按钮部分
        button_frame = ttk.Frame(main_frame)
        button_frame.grid(row=3, column=0, columnspan=2, pady=10)
        
        self.start_button = ttk.Button(button_frame, text="开始监听", command=self.toggle_listening)
        self.start_button.grid(row=0, column=0, padx=5)
        
        ttk.Button(button_frame, text="测试执行", command=self.test_execute).grid(row=0, column=1, padx=5)
        ttk.Button(button_frame, text="保存配置", command=self.save_config).grid(row=0, column=2, padx=5)
        
        # 状态显示部分
        status_frame = ttk.LabelFrame(main_frame, text="状态信息", padding="10")
        status_frame.grid(row=4, column=0, columnspan=2, sticky=(tk.W, tk.E, tk.N, tk.S), pady=5)
        
        # 状态文本框
        self.status_text = tk.Text(status_frame, height=10, width=70)
        self.status_text.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # 滚动条
        scrollbar = ttk.Scrollbar(status_frame, orient=tk.VERTICAL, command=self.status_text.yview)
        scrollbar.grid(row=0, column=1, sticky=(tk.N, tk.S))
        self.status_text.configure(yscrollcommand=scrollbar.set)
        
        # 配置权重
        main_frame.rowconfigure(4, weight=1)
        status_frame.columnconfigure(0, weight=1)
        status_frame.rowconfigure(0, weight=1)
        
    def select_area(self, area_num):
        """选择屏幕区域"""
        self.log_status(f"请选择区域{area_num}...")
        
        def callback(area):
            if area_num == 1:
                self.area1 = area
                self.area1_label.config(text=f"({area[0]}, {area[1]}) - ({area[2]}, {area[3]})", foreground="green")
            else:
                self.area2 = area
                self.area2_label.config(text=f"({area[0]}, {area[1]}) - ({area[2]}, {area[3]})", foreground="green")
            
            self.log_status(f"区域{area_num}设置完成: {area}")
        
        selector = AreaSelector(self.root, callback)
        selector.start_selection()
        
    def browse_source(self):
        """浏览源文件夹"""
        folder = filedialog.askdirectory(title="选择源文件夹")
        if folder:
            self.source_folder.set(folder)
            self.log_status(f"源文件夹设置为: {folder}")
            
    def browse_target(self):
        """浏览目标文件夹"""
        folder = filedialog.askdirectory(title="选择目标文件夹")
        if folder:
            self.target_folder.set(folder)
            self.log_status(f"目标文件夹设置为: {folder}")
            
    def log_status(self, message):
        """记录状态信息"""
        timestamp = time.strftime("%H:%M:%S")
        self.status_text.insert(tk.END, f"[{timestamp}] {message}\n")
        self.status_text.see(tk.END)
        
    def capture_screen_area(self, area):
        """截取屏幕指定区域"""
        screenshot = pyautogui.screenshot()
        return screenshot.crop(area)
    
    def ocr_image(self, image):
        """对图像进行OCR识别"""
        if self.ocr_method.get() == "online":
            # 使用在线OCR
            self.log_status("使用在线OCR进行识别...")
            text = self.online_ocr.image_to_text(image, language='eng')
            if not text:
                self.log_status("在线OCR识别失败，尝试使用纯Python OCR...")
                # 如果在线OCR失败，尝试使用纯Python OCR
                text = self.python_ocr.image_to_text(image, detail=0)
                if text:
                    self.log_status("使用纯Python OCR识别成功")
                else:
                    self.log_status("纯Python OCR也失败")
                    return ""
            else:
                self.log_status("在线OCR识别成功")
        elif self.ocr_method.get() == "python":
            # 使用纯Python OCR
            self.log_status("使用纯Python OCR进行识别...")
            text = self.python_ocr.image_to_text(image, detail=0)
            if text:
                self.log_status("纯Python OCR识别成功")
            else:
                self.log_status("纯Python OCR失败")
                return ""
        
        return text.strip()
    
    def execute_task(self):
        """执行OCR识别和文件操作任务"""
        try:
            self.log_status(f"开始执行任务，延迟 {self.delay.get()} 秒...")
            time.sleep(self.delay.get())
            
            # 检查设置
            if not self.area1 or not self.area2:
                self.log_status("错误：请先设置OCR识别区域")
                return
                
            if not self.source_folder.get() or not self.target_folder.get():
                self.log_status("错误：请先设置源文件夹和目标文件夹")
                return
            
            # OCR识别第一个区域
            self.log_status("正在识别第一个区域...")
            img1 = self.capture_screen_area(self.area1)
            ocr1 = self.ocr_image(img1)
            self.log_status(f"识别到的ocr1: {ocr1}")
            
            # OCR识别第二个区域
            self.log_status("正在识别第二个区域...")
            img2 = self.capture_screen_area(self.area2)
            ocr2 = self.ocr_image(img2)
            self.log_status(f"识别到的ocr2: {ocr2}")
            
            # 检查OCR识别结果
            if not ocr1 or not ocr2:
                self.log_status("错误：OCR识别失败，请检查识别区域或更换OCR方式")
                return
            
            # 在源文件夹中查找文件夹
            source_folder_path = self.source_folder.get()
            if not os.path.exists(source_folder_path):
                self.log_status(f"错误：源文件夹不存在: {source_folder_path}")
                return
            
            # 获取源文件夹中的所有子文件夹
            subfolders = [f for f in os.listdir(source_folder_path) 
                         if os.path.isdir(os.path.join(source_folder_path, f))]
            
            if len(subfolders) == 0:
                self.log_status("错误：源文件夹中没有子文件夹")
                return
            elif len(subfolders) > 1:
                self.log_status(f"错误：源文件夹中有多个子文件夹: {subfolders}")
                return
            else:
                # 只有一个文件夹，进行剪切操作
                source_folder_name = subfolders[0]
                source_path = os.path.join(source_folder_path, source_folder_name)
                self.log_status(f"找到唯一文件夹: {source_folder_name}")
            
            # 创建目标文件夹结构：目标文件夹/ocr1
            ocr1_path = os.path.join(self.target_folder.get(), ocr1)
            if not os.path.exists(ocr1_path):
                os.makedirs(ocr1_path)
                self.log_status(f"创建文件夹: {ocr1_path}")
            
            # 剪切文件夹到目标位置并重命名为ocr2
            final_path = os.path.join(ocr1_path, ocr2)
            shutil.move(source_path, final_path)
            self.log_status(f"剪切文件夹从 {source_path} 到 {final_path}")
            self.log_status("任务执行完成！")
                
        except Exception as e:
            self.log_status(f"执行任务时出错: {e}")
    
    def test_execute(self):
        """测试执行任务"""
        thread = threading.Thread(target=self.execute_task)
        thread.daemon = True
        thread.start()
        
    def hotkey_listener(self):
        """监听快捷键"""
        self.log_status(f"开始监听快捷键: {self.hotkey.get()}")
        
        while self.is_listening:
            try:
                if keyboard.is_pressed(self.hotkey.get()):
                    self.log_status("快捷键触发，准备执行任务...")
                    self.execute_task()
                    time.sleep(1)  # 防止重复触发
                
                time.sleep(0.1)
                
            except Exception as e:
                self.log_status(f"监听快捷键时出错: {e}")
                break
    
    def toggle_listening(self):
        """切换监听状态"""
        if self.is_listening:
            self.is_listening = False
            self.start_button.config(text="开始监听")
            self.log_status("停止监听快捷键")
        else:
            # 检查设置
            if not self.area1 or not self.area2:
                messagebox.showerror("错误", "请先设置OCR识别区域")
                return
                
            if not self.source_folder.get() or not self.target_folder.get():
                messagebox.showerror("错误", "请先设置源文件夹和目标文件夹")
                return
            
            self.is_listening = True
            self.start_button.config(text="停止监听")
            
            # 启动监听线程
            self.listener_thread = threading.Thread(target=self.hotkey_listener)
            self.listener_thread.daemon = True
            self.listener_thread.start()
    
    def save_config(self):
        """保存配置"""
        config = {
            'area1': self.area1,
            'area2': self.area2,
            'source_folder': self.source_folder.get(),
            'target_folder': self.target_folder.get(),
            'delay': self.delay.get(),
            'hotkey': self.hotkey.get(),
            'ocr_method': self.ocr_method.get()
        }
        
        try:
            with open('ocr_config.json', 'w', encoding='utf-8') as f:
                json.dump(config, f, ensure_ascii=False, indent=2)
            self.log_status("配置保存成功")
            messagebox.showinfo("成功", "配置保存成功")
        except Exception as e:
            self.log_status(f"保存配置失败: {e}")
            messagebox.showerror("错误", f"保存配置失败: {e}")
    
    def load_config(self):
        """加载配置"""
        try:
            if os.path.exists('ocr_config.json'):
                with open('ocr_config.json', 'r', encoding='utf-8') as f:
                    config = json.load(f)
                
                self.area1 = tuple(config['area1']) if config['area1'] else None
                self.area2 = tuple(config['area2']) if config['area2'] else None
                self.source_folder.set(config.get('source_folder', ''))
                self.target_folder.set(config.get('target_folder', ''))
                self.delay.set(config.get('delay', 3))
                self.hotkey.set(config.get('hotkey', 'ctrl+alt+o'))
                self.ocr_method.set(config.get('ocr_method', 'online'))
                
                # 更新界面显示
                if self.area1:
                    self.area1_label.config(text=f"({self.area1[0]}, {self.area1[1]}) - ({self.area1[2]}, {self.area1[3]})", foreground="green")
                if self.area2:
                    self.area2_label.config(text=f"({self.area2[0]}, {self.area2[1]}) - ({self.area2[2]}, {self.area2[3]})", foreground="green")
                
                self.log_status("配置加载成功")
        except Exception as e:
            self.log_status(f"加载配置失败: {e}")

if __name__ == "__main__":
    root = tk.Tk()
    app = OCRGUI(root)
    root.mainloop()