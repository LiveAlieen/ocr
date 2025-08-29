import easyocr
import numpy as np
from PIL import Image
import io
import os

class PythonOCR:
    """纯Python实现的OCR识别类，使用EasyOCR"""
    
    def __init__(self, languages=['ch_sim', 'en'], gpu=False):
        """
        初始化纯Python OCR
        
        Args:
            languages: 识别语言列表，默认为中文简体和英文
            gpu: 是否使用GPU加速，默认为False
        """
        self.languages = languages
        self.gpu = gpu
        self.reader = None
        self._initialize_reader()
    
    def _initialize_reader(self):
        """初始化EasyOCR读取器"""
        try:
            print("正在加载EasyOCR模型，首次使用可能需要下载模型，请耐心等待...")
            print("如果下载速度慢，可以尝试使用VPN或切换到在线OCR模式")
            self.reader = easyocr.Reader(self.languages, gpu=self.gpu)
            print("EasyOCR模型加载完成")
        except Exception as e:
            print(f"加载EasyOCR模型失败: {e}")
            print("可能的原因:")
            print("1. 网络连接问题，无法下载模型")
            print("2. 模型下载被中断")
            print("3. 磁盘空间不足")
            print("\n解决方案:")
            print("1. 检查网络连接")
            print("2. 尝试使用VPN")
            print("3. 切换到在线OCR模式")
            self.reader = None
    
    def image_to_text(self, image, detail=0):
        """
        使用EasyOCR识别图像中的文字
        
        Args:
            image: PIL Image对象或图像文件路径
            detail: 返回详细信息级别，0为只返回文本，1为返回详细信息
            
        Returns:
            识别出的文本字符串或详细信息列表
        """
        if not self.reader:
            print("EasyOCR读取器未初始化")
            return ""
        
        try:
            # 如果是PIL Image对象，转换为numpy数组
            if isinstance(image, Image.Image):
                # 转换PIL Image为numpy数组
                image_np = np.array(image)
            elif isinstance(image, str):
                # 如果是文件路径，直接使用
                if not os.path.exists(image):
                    print(f"图像文件不存在: {image}")
                    return ""
                image_np = image
            else:
                print("不支持的图像格式")
                return ""
            
            # 使用EasyOCR进行文字识别
            results = self.reader.readtext(image_np, detail=detail)
            
            if detail == 0:
                # 如果只需要文本，将所有识别到的文本合并
                if isinstance(results, list):
                    return ' '.join(results)
                else:
                    return results
            else:
                # 返回详细信息
                return results
                
        except Exception as e:
            print(f"OCR识别过程中发生错误: {e}")
            return ""
    
    def is_available(self):
        """
        检查EasyOCR是否可用
        
        Returns:
            bool: OCR是否可用
        """
        return self.reader is not None
    
    def get_supported_languages(self):
        """
        获取支持的语言列表
        
        Returns:
            list: 支持的语言代码列表
        """
        # EasyOCR支持的主要语言
        supported_languages = {
            'ch_sim': '简体中文',
            'ch_tra': '繁体中文',
            'en': '英文',
            'ja': '日文',
            'ko': '韩文',
            'fr': '法文',
            'de': '德文',
            'es': '西班牙文',
            'ru': '俄文',
            'ar': '阿拉伯文',
            'th': '泰文',
            'vi': '越南文',
            'pt': '葡萄牙文',
            'it': '意大利文',
            'nl': '荷兰文',
            'sv': '瑞典文',
            'da': '丹麦文',
            'no': '挪威文',
            'fi': '芬兰文',
            'pl': '波兰文',
            'cs': '捷克文',
            'hu': '匈牙利文',
            'tr': '土耳其文',
            'el': '希腊文',
            'bg': '保加利亚文',
            'hr': '克罗地亚文',
            'sk': '斯洛伐克文',
            'sl': '斯洛文尼亚文',
            'lt': '立陶宛文',
            'lv': '拉脱维亚文',
            'et': '爱沙尼亚文',
            'ro': '罗马尼亚文',
            'mt': '马耳他文',
            'is': '冰岛文',
            'ga': '爱尔兰文',
            'cy': '威尔士文',
            'eu': '巴斯克文',
            'ca': '加泰罗尼亚文',
            'gl': '加利西亚文',
            'eu': '巴斯克文',
            'mk': '马其顿文',
            'sq': '阿尔巴尼亚文',
            'sr': '塞尔维亚文',
            'bs': '波斯尼亚文',
            'me': '黑山文',
            'hr': '克罗地亚文',
            'bg': '保加利亚文',
            'uk': '乌克兰文',
            'be': '白俄罗斯文',
            'kk': '哈萨克文',
            'az': '阿塞拜疆文',
            'hy': '亚美尼亚文',
            'ka': '格鲁吉亚文',
            'he': '希伯来文',
            'ur': '乌尔都文',
            'fa': '波斯文',
            'hi': '印地文',
            'bn': '孟加拉文',
            'ta': '泰米尔文',
            'te': '泰卢固文',
            'ml': '马拉雅拉姆文',
            'kn': '卡纳达文',
            'gu': '古吉拉特文',
            'mr': '马拉地文',
            'ne': '尼泊尔文',
            'si': '僧伽罗文',
            'my': '缅甸文',
            'km': '高棉文',
            'lo': '老挝文',
            'ka': '格鲁吉亚文',
            'am': '阿姆哈拉文',
            'sw': '斯瓦希里文',
            'zu': '祖鲁文',
            'af': '南非荷兰文',
            'ms': '马来文',
            'id': '印尼文',
            'jv': '爪哇文',
            'su': '巽他文',
            'mg': '马达加斯加文',
            'yo': '约鲁巴文',
            'ha': '豪萨文',
            'ig': '伊博文',
            'rw': '卢旺达文',
            'rn': '隆迪文',
            'sn': '绍纳文',
            'om': '奥罗莫文',
            'ti': '提格雷尼亚文',
            'so': '索马里文',
            'tg': '塔吉克文',
            'tk': '土库曼文',
            'uz': '乌兹别克文',
            'kk': '哈萨克文',
            'ky': '吉尔吉斯文',
            'mn': '蒙古文',
            'bo': '藏文',
            'dz': '不丹文'
        }
        return supported_languages